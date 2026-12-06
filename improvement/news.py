"""Earlier headlines, target-specific body context and conservative availability."""
import html
import re
from urllib.parse import urlsplit
import numpy as np
import pandas as pd
import pandas_market_calendars as mcal
from scipy import sparse
from .common import ROOT,CACHE,OUT,event,write_json,digest
from .later_news import patterns


def text(value):
    if value is None or pd.isna(value): return ''
    return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',str(value)))).strip()


def canonical_url(value):
    try:
        p=urlsplit(str(value));return (p.netloc+p.path).lower().rstrip('/')
    except ValueError: return ''


def context(body,pattern):
    body=text(body)
    match=pattern.search(body)
    if not match: return ''
    # Keep local company context, rather than the first sentences about a competitor.
    start=max(0,match.start()-160);end=min(len(body),match.end()+650)
    return body[start:end]


def prepare():
    features=pd.read_parquet(CACHE/'price_features.parquet',columns=['ticker','prediction_date'])
    features.prediction_date=features.prediction_date.dt.strftime('%Y-%m-%d')
    sessions=pd.Index(sorted(features.prediction_date.unique()))
    schedule=mcal.get_calendar('NYSE').schedule(start_date='2009-01-01',end_date='2026-12-31')
    calendar=pd.Index(schedule.index.strftime('%Y-%m-%d'))
    closes=pd.Series(schedule.market_close.to_numpy(),index=calendar)
    patterns_by_ticker=patterns()
    aliases={'FB':'META','GOOG':'GOOGL','BRK.B':'BRK-B','BRKB':'BRK-B','UTX':'RTX','RTN':'RTX'}
    external=pd.read_parquet(CACHE/'external_company_news.parquet').rename(columns={'symbol':'ticker'})
    external=external.loc[~(external.ticker.eq('RTN')&external.publication.lt('2020-04-03'))].copy()
    external.ticker=external.ticker.replace(aliases);external['source']='fnspid_external'
    old=pd.read_parquet(ROOT/'data_local/news_backfill/headlines.parquet').rename(columns={'date':'publication','stock':'ticker'})
    old=old.loc[old.ticker.isin(set(patterns_by_ticker)|set(aliases))].copy()
    old=old.loc[~(old.ticker.eq('RTN')&old.publication.lt('2020-04-03'))]
    old.ticker=old.ticker.replace(aliases);old['source']='ashraq_headlines';old['body']=''
    links=pd.read_csv(ROOT/'data/qualitative_dataset/nasdaq_article_company_links_2020_2023.csv',dtype=str)
    links=links.loc[links.match_status.eq('accepted'),['article_id','ticker']].drop_duplicates()
    catalog=pd.read_csv(ROOT/'data/qualitative_dataset/nasdaq_unique_articles_2020_2023.csv',
        usecols=['article_id','Date','eligible_trading_date','Article_title','Url','Publisher','Article'],dtype=str,keep_default_na=False)
    current=links.merge(catalog,on='article_id',validate='many_to_one').rename(columns={'Date':'publication','Article_title':'headline','Url':'url','Publisher':'publisher','Article':'body'})
    current['source']='prepared_fnspid_benzinga'
    pieces=[external,old,current]
    if (CACHE/'later_news.parquet').exists(): pieces.append(pd.read_parquet(CACHE/'later_news.parquet'))
    records=pd.concat(pieces,ignore_index=True)
    records=records.loc[records.ticker.isin(patterns_by_ticker)].copy()
    records['headline']=records.headline.map(text);records['body']=records.body.map(text)
    records=records.loc[records.headline.str.len().ge(8)].copy()
    event('news','Loaded source records; assigning conservative availability',records=len(records))
    stamp=pd.to_datetime(records.publication,utc=True,errors='coerce',format='mixed')
    valid=stamp.notna().to_numpy()
    utc_day=stamp.dt.strftime('%Y-%m-%d').fillna('9999-12-31').to_numpy()
    local_day=stamp.dt.tz_convert('America/New_York').dt.strftime('%Y-%m-%d').fillna('9999-12-31').to_numpy()
    idx=calendar.searchsorted(local_day)
    safe=np.clip(idx,0,len(calendar)-1)
    same=(idx<len(calendar))&(calendar.to_numpy()[safe]==local_day)
    publication_naive=stamp.dt.tz_localize(None).to_numpy(dtype='datetime64[ns]')
    close_naive=schedule.market_close.dt.tz_localize(None).to_numpy(dtype='datetime64[ns]')
    idx=idx+(same&(publication_naive>close_naive[safe]))
    conservative=(records.source.eq('ashraq_headlines')|((stamp.dt.hour==0)&(stamp.dt.minute==0)&(stamp.dt.second==0))).to_numpy()
    idx[conservative]=calendar.searchsorted(utc_day[conservative],side='right')
    eligible=np.full(len(records),'',dtype=object)
    ok=valid&(idx<len(calendar));eligible[ok]=calendar.to_numpy()[idx[ok]]
    provided=records.eligible_trading_date.fillna('').str.fullmatch(r'\d{4}-\d{2}-\d{2}').to_numpy()
    eligible[provided]=records.eligible_trading_date.to_numpy()[provided]
    invalid=int((~valid&~provided).sum())
    records['eligible']=eligible
    records=records.loc[records.eligible.between('2010-01-01','2025-12-31')].copy()
    records['url_key']=records.url.map(canonical_url)
    records['normal_title']=records.headline.str.casefold()
    before=len(records)
    # Latest eligibility wins for duplicate URLs, so later copied text cannot be backdated.
    records['identity']=records.url_key.where(records.url_key.ne(''),records.normal_title)
    records=records.sort_values('eligible').drop_duplicates(['ticker','identity'],keep='last')
    records=records.drop_duplicates(['ticker','eligible','normal_title'],keep='last')
    direct=[];focused=[];quality=[]
    for row in records[['ticker','headline','body']].itertuples(index=False):
        p=patterns_by_ticker[row.ticker];d=bool(p.search(row.headline));body_context=context(row.body,p)
        direct.append(d)
        if d: focused.append(row.headline+' '+body_context);quality.append(1.)
        elif body_context:
            focused.append(body_context);quality.append(.5)
        else: focused.append('');quality.append(0.)
    records['direct']=direct;records['context']=focused;records['quality']=quality
    records=records.reset_index(drop=True)
    alltexts=pd.concat([records.headline,records.context]).drop_duplicates().loc[lambda x:x.str.len().gt(5)].sort_values().reset_index(drop=True)
    docs=pd.DataFrame({'doc_id':np.arange(len(alltexts)),'text':alltexts})
    text_index=pd.Series(docs.doc_id.to_numpy(),index=docs.text)
    records['headline_doc']=records.headline.map(text_index)
    records['context_doc']=records.context.map(text_index)
    event('news','Matched target-company context; constructing session windows',articles=len(records),texts=len(docs))
    key_rows=features.assign(row_id=np.arange(len(features)))
    positions=calendar.get_indexer(records.eligible)
    windows=[]
    for age in range(5):
        good=(positions>=0)&(positions+age<len(calendar))
        piece=records.loc[good,['ticker','headline_doc','context_doc','direct','quality','normal_title']].copy()
        piece['article_row']=piece.index
        piece['prediction_date']=calendar.to_numpy()[positions[good]+age]
        piece['age']=age
        windows.append(piece.merge(key_rows,on=['ticker','prediction_date'],how='inner',validate='many_to_one'))
    refs=pd.concat(windows,ignore_index=True)
    refs=refs.sort_values('age').drop_duplicates(['row_id','normal_title'])
    for kind in ['all','direct','context']:
        sub=refs.copy()
        if kind=='direct': sub=sub.loc[sub.direct]
        if kind=='context': sub=sub.loc[sub.context_doc.notna()&sub.quality.gt(0)]
        document=sub.context_doc.to_numpy(dtype=int) if kind=='context' else sub.headline_doc.to_numpy(dtype=int)
        weight=np.exp(-sub.age.to_numpy()/2.)
        if kind=='context': weight*=sub.quality.to_numpy()
        sums=np.bincount(sub.row_id,weights=weight,minlength=len(features))
        aggregation=sparse.csr_matrix((weight/np.maximum(sums[sub.row_id],1e-10),(sub.row_id,document)),shape=(len(features),len(docs)))
        sparse.save_npz(CACHE/f'news_{kind}.npz',aggregation)
        counts=np.bincount(sub.row_id,minlength=len(features))
        age=sub.groupby('row_id').age.min().reindex(np.arange(len(features))).fillna(5).to_numpy()
        np.savez_compressed(CACHE/f'news_{kind}_metadata.npz',count=counts,age=age)
    records.drop(columns=['body']).to_parquet(CACHE/'company_articles.parquet',index=False)
    docs.to_parquet(CACHE/'texts.parquet',index=False)
    refs.drop(columns=['normal_title']).to_parquet(CACHE/'news_references.parquet',index=False)
    coverage=features.copy()
    for kind in ['all','direct','context']:
        coverage[kind]=np.load(CACHE/f'news_{kind}_metadata.npz')['count']>0
    stats=coverage.groupby(coverage.prediction_date.str[:4]).agg(rows=('ticker','size'),all_covered=('all','sum'),direct_covered=('direct','sum'),context_covered=('context','sum'))
    stats.to_csv(OUT/'news_coverage.csv')
    write_json(OUT/'news_manifest.json',{'articles_before_deduplication':before,'articles_after_deduplication':len(records),
        'unique_texts':len(docs),'invalid_publications':invalid,'news_source_counts':records.source.value_counts().to_dict(),
        'duplicates_same_url_use_latest_eligibility':True,'timezone_ambiguous_ashraq_next_session':True,
        'headline_only_sources_not_discarded_for_missing_bodies':True,
        'text_sha256':digest(CACHE/'texts.parquet'),'later_news_included':(CACHE/'later_news.parquet').exists()})
    event('news','Prepared longer news history, direct-company windows, and body context',texts=len(docs),articles=len(records),coverage=stats.to_dict('index'))


if __name__=='__main__': prepare()
