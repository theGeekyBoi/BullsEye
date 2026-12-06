"""Portable research/dashboard outputs; ranking scores are never called returns."""
import gzip
import json
import shutil
import numpy as np
import pandas as pd
from .common import ROOT,CACHE,OUT,MODELS,event,write_json,digest
from .fusion import sources


def export():
    config=json.loads((OUT/'frozen_shortlist.json').read_text())
    index,pieces,_=sources();labels=pd.read_parquet(CACHE/'labels_development.parquet')
    feature_keys=pd.read_parquet(CACHE/'price_features.parquet',columns=['ticker','prediction_date'])
    feature_keys['feature_row']=np.arange(len(feature_keys))
    news=np.load(CACHE/'news_context_metadata.npz')['count']
    allrows=[]
    for item in config['selected']:
        role=item['role'];model=item['model_name']
        rows=pd.read_parquet(CACHE/f'fusion_{model}.parquet').merge(labels,on=['ticker','prediction_date'],validate='one_to_one')
        rows['role']=role;rows['price_component']=pieces.get(item['config'].get('price_base'),np.full(len(rows),np.nan))
        rows['news_component']=rows.score-rows.price_component
        rows['period']=np.where(rows.prediction_date<'2022-01-01','development_2020_2021','seen_2022_2023')
        rows.loc[rows.exit21>=pd.Timestamp('2024-01-01'),'y21']=np.nan
        allrows.append(rows)
    confirm=pd.read_parquet(OUT/'confirmation_company_days.parquet').rename(columns={'model_name':'role'})
    confirm['period']='later_confirmation'
    confirm.loc[confirm.exit21>pd.Timestamp(config['confirmation_end']),'y21']=np.nan
    allrows.append(confirm)
    result=pd.concat(allrows,ignore_index=True).merge(feature_keys,on=['ticker','prediction_date'],validate='many_to_one')
    result['news_count']=news[result.feature_row.to_numpy()]
    result['news_available']=result.news_count>0
    result['forecast_horizon_sessions']=21
    result=result[['ticker','prediction_date','role','period','score','price_component','news_component','news_count','news_available','forecast_horizon_sessions','y21','exit21']]
    result.to_parquet(OUT/'dashboard_predictions.parquet',index=False)
    result[['ticker','prediction_date','role','score','forecast_horizon_sessions','news_available']].rename(columns={'role':'model_name','score':'ranking_score'}).to_csv(OUT/'selected_ranking_predictions.csv',index=False,float_format='%.12g')
    # All attempted raw forecasts are retained, not just the shortlisted results.
    for family in ['price','news']:
        d=pd.read_parquet(CACHE/f'{family}_oof.parquet')
        cols=[c for c in ['ticker','prediction_date','model_name','horizon','score','news_count','news_age'] if c in d]
        d[cols].to_parquet(OUT/f'all_{family}_forecasts.parquet',index=False)
    fusion=[]
    for path in CACHE.glob('fusion_*.parquet'):
        d=pd.read_parquet(path);fusion.append(d[['ticker','prediction_date','model_name','horizon','score']])
    pd.concat(fusion,ignore_index=True).to_parquet(OUT/'all_fusion_forecasts.parquet',index=False)
    prices=pd.read_parquet(CACHE/'daily_prices.parquet')
    prices.loc[prices.date.between('2019-01-01','2024-10-31'),['ticker','date','close']].to_parquet(OUT/'dashboard_prices.parquet',index=False)
    refs=pd.read_parquet(CACHE/'news_references.parquet')
    wanted=result[['ticker','prediction_date']].drop_duplicates().merge(feature_keys,on=['ticker','prediction_date'],validate='one_to_one')
    refs=refs.loc[refs.row_id.isin(wanted.feature_row)&refs.quality.gt(0)&refs.context_doc.notna()]
    refs=refs.sort_values('age').groupby('row_id').head(2)
    articles=pd.read_parquet(CACHE/'company_articles.parquet',columns=['headline','url','eligible','publisher'])
    articles['article_row']=np.arange(len(articles))
    sample=refs[['row_id','article_row']].merge(articles,on='article_row',validate='many_to_one').merge(wanted,left_on='row_id',right_on='feature_row',validate='many_to_one')
    sample[['ticker','prediction_date','headline','url','eligible','publisher']].to_parquet(OUT/'dashboard_articles.parquet',index=False)
    artifacts=ROOT/'artifacts/improvement';artifacts.mkdir(parents=True,exist_ok=True)
    for p in MODELS.glob('*.joblib'): shutil.copyfile(p,artifacts/p.name)
    # Exact price sources are small enough to keep; large public news is reproducible by hash/range.
    sources_dir=ROOT/'data/reproducibility/improvement';sources_dir.mkdir(exist_ok=True)
    provenance={}
    for name in ['replay_source_2016_2026.csv','price_study_early.csv']:
        src=ROOT/'data_local'/name;target=sources_dir/(name+'.gz')
        with src.open('rb') as a,gzip.open(target,'wb',compresslevel=6) as b: shutil.copyfileobj(a,b)
        provenance[name]={'sha256':digest(src),'compressed_sha256':digest(target)}
    write_json(sources_dir/'manifest.json',provenance)
    write_json(OUT/'output_contract.json',{'keys':['ticker','prediction_date','model_name'],
        'numeric_output':'ranking_score','unit':'dimensionless score; higher means higher rank',
        'forecast_horizon_sessions':21,'not_calibrated_return':True,
        'portfolio_policy':'fully invested benchmark-anchored rank tilts; no shorts; next-open execution',
        'old_five_day_contract_unchanged':True,'source_snapshots':provenance})
    event('export','Saved all candidate forecasts, selected handoff, dashboard assets and trained artifacts',selected_rows=len(result))


if __name__=='__main__': export()
