"""Record concrete boundary and failure examples without changing the experiment."""
import pandas as pd
import numpy as np
from .common import ROOT,CACHE,OUT,KEYS,write_json,event


def review():
    refs=pd.read_parquet(CACHE/'article_references.parquet')
    grid=pd.read_parquet(CACHE/'news_grid.parquet')
    refs=refs.merge(grid[['row_id','ticker','prediction_date']],on='row_id',validate='many_to_one')
    unique=refs.drop_duplicates('article_id').copy()
    publication=pd.to_datetime(unique.Date,utc=True,format='mixed').dt.tz_convert('America/New_York')
    unique['local_publication']=publication.astype(str)
    unique['local_date']=publication.dt.strftime('%Y-%m-%d')
    unique['local_hour']=publication.dt.hour
    after=unique.loc[unique.Date.str.contains('T')&unique.local_hour.ge(16)&unique.eligible_trading_date.gt(unique.local_date)].iloc[0]
    midnight=unique.loc[unique.Date.str.contains('00:00:00 UTC',regex=False)].iloc[0]
    holiday=unique.loc[unique.eligible_trading_date.between('2021-07-06','2021-07-06')].iloc[0]
    ordinary=refs.loc[refs.ticker.eq('AAPL')&refs.prediction_date.eq('2021-06-15')].iloc[0]
    columns=['ticker','prediction_date','Date','eligible_trading_date','headline','Url']
    cases=[]
    for label,row,note in [('ordinary',ordinary,'Known article ID in an accepted company link and eligible five-session window.'),
        ('after_close',after,'Recorded after-close publication is eligible on a later trading session.'),
        ('midnight_timestamp',midnight,'Source date-only midnight record uses the prepared conservative eligibility rule; not treated as an exact intraday publication time.'),
        ('holiday_boundary',holiday,'Eligibility uses the July 6 session after the July 5 market holiday; the model uses trading-session ages.')]:
        cases.append({'case':label,**{c:str(row[c]) for c in columns},'check':note})
    validation=pd.read_csv(OUT/'validation_company_days.csv')
    none=validation.loc[validation.ticker.eq('META')].iloc[0]
    assert not none.news_eligible and np.isclose(none.price,none.combined)
    cases.append({'case':'no_news','ticker':'META','prediction_date':none.prediction_date,
                  'price':none.price,'combined':none.combined,'check':'Exact price fallback; no news-only forecast.'})
    prices=pd.read_csv(ROOT/'data_local/daily_prices_replay.csv').set_index(['ticker','date'])
    for label,ticker,date in [('split_target','AAPL','2020-08-27'),('ordinary_target','AAPL','2021-06-15')]:
        row=validation.loc[validation.ticker.eq(ticker)&validation.prediction_date.eq(date)]
        if row.empty:
            # The split example belongs to training, so read its existing development label.
            meta=__import__('joblib').load(CACHE/'price_inputs.joblib')['meta']
            dev=pd.read_parquet(CACHE/'development_targets.parquet')
            row=meta.merge(dev,on=KEYS).loc[lambda x:x.ticker.eq(ticker)&x.prediction_date.eq(date)]
        row=row.iloc[0]
        stock=prices.loc[(ticker,row.exit_date),'adjusted_close']/prices.loc[(ticker,row.entry_date),'adjusted_open']-1
        spy=prices.loc[('SPY',row.exit_date),'adjusted_close']/prices.loc[('SPY',row.entry_date),'adjusted_open']-1
        delta=abs(stock-spy-row.target_excess_return)*100
        assert delta<.03
        cases.append({'case':label,'ticker':ticker,'prediction_date':date,'entry_date':row.entry_date,'exit_date':row.exit_date,
            'saved_target_decimal':row.target_excess_return,'recomputed_target_decimal':stock-spy,'difference_pp':delta,
            'check':'Adjusted entry/exit prices reproduce the outcome; split is embedded in the adjustment basis.'})
    # An explicit boundary example demonstrates the outcome purge.
    meta=__import__('joblib').load(CACHE/'price_inputs.joblib')['meta']
    boundary=meta.loc[meta.ticker.eq('AAPL')&meta.prediction_date.eq('2020-12-31')].iloc[0]
    assert boundary.exit_date>'2020-12-31'
    cases.append({'case':'training_boundary','ticker':'AAPL','prediction_date':boundary.prediction_date,'exit_date':boundary.exit_date,
        'check':'Excluded from the fit ending in 2020 because the outcome reaches 2021.'})
    # Verify an exact headline repeated under different source article identifiers.
    catalog=pd.read_csv(ROOT/'data/qualitative_dataset/nasdaq_unique_articles_2020_2023.csv',
        usecols=['article_id','Article_title'],dtype=str,keep_default_na=False)
    from .prepare import normalize_title
    catalog['normalized']=catalog.Article_title.map(normalize_title).str.casefold()
    original=pd.read_csv(ROOT/'data/qualitative_dataset/company_day_news_window_5session.csv',dtype=str,keep_default_na=False)
    exploded=original.loc[original.article_ids.ne(''),KEYS+['article_ids']].copy()
    exploded['article_id']=exploded.pop('article_ids').str.split(',');exploded=exploded.explode('article_id')
    exploded=exploded.merge(catalog,on='article_id',validate='many_to_one')
    duplicate=exploded.loc[exploded.duplicated(KEYS+['normalized'],keep=False)&exploded.normalized.str.len().gt(5)].iloc[0]
    cases.append({'case':'duplicate_headline','ticker':duplicate.ticker,'prediction_date':duplicate.prediction_date,
        'headline':duplicate.Article_title,'check':'Same normalized headline occurs under multiple IDs in this raw window; final preparation deduplicates on row and normalized headline.'})
    write_json(OUT/'review_examples.json',{'cases':cases,'scope':'post-test descriptive checks; no cleaning, selection, or model changes made',
        'semantic_review_observation':'Some accepted links concern broad competitor/industry stories; a valid company mention in the body does not guarantee target-specific headline sentiment.'})
    lines=['# Concrete review examples','', 'These are data and execution checks, not additional independent model tests. No model settings were changed.', '']
    for item in cases:
        lines.extend(['## '+item['case'].replace('_',' ').title(),'',*['- **'+str(k)+'**: '+str(v) for k,v in item.items() if k!='case'],''])
    (ROOT/'docs/REVIEW_EXAMPLES.md').write_text('\n'.join(lines),encoding='utf-8')
    event('review','Recorded ordinary, holiday, after-close, midnight, no-news, split, target, boundary, and duplicate examples')


if __name__=='__main__': review()
