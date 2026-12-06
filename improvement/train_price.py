"""Diverse price objectives, earlier-to-later forecasts, all attempts retained."""
import time
import joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor,HistGradientBoostingRegressor
from xgboost import XGBRegressor,XGBRanker
from .common import CACHE,OUT,MODELS,event,write_json
from .metrics import daily_metrics

SPECS=[
    *[{'name':name,'family':'rule','field':field,'sign':sign,'horizon':21} for name,field,sign in [
        ('momentum63','relative_63',1),('momentum126','relative_126',1),('momentum252_skip21','momentum_252_21',1),
        ('short_reversal','relative_5',-1),('low_volatility','volatility_21',-1),('trend_blend','relative_21',1)]],
    *[{'name':f'ridge_h{h}_a{a}','family':'ridge','alpha':a,'horizon':h,'years':7} for h in [5,21] for a in [100,1000,10000]],
    *[{'name':f'xgb_h{h}_s{s}','family':'xgb','horizon':h,'seed':s,'years':5} for h in [5,21] for s in [42,123]],
    *[{'name':f'ranker_h{h}','family':'ranker','horizon':h,'seed':42,'years':5} for h in [5,21]],
    *[{'name':f'hist_h{h}','family':'hist','horizon':h,'seed':42,'years':5} for h in [5,21]],
    *[{'name':f'extratrees_h{h}','family':'extra','horizon':h,'seed':42,'years':5} for h in [5,21]],
]


def make_model(spec):
    kind=spec['family'];seed=spec.get('seed',5424)
    if kind=='ridge': return make_pipeline(StandardScaler(),Ridge(alpha=spec['alpha']))
    if kind=='extra': return ExtraTreesRegressor(n_estimators=120,max_depth=7,min_samples_leaf=150,max_features=.7,n_jobs=4,random_state=seed)
    if kind=='hist': return HistGradientBoostingRegressor(max_iter=120,max_leaf_nodes=7,min_samples_leaf=150,l2_regularization=20,learning_rate=.04,random_state=seed)
    params=dict(n_estimators=160,max_depth=3,learning_rate=.03,min_child_weight=80,reg_lambda=20,
        subsample=.8,colsample_bytree=.8,max_bin=64,n_jobs=4,random_state=seed,tree_method='hist')
    if kind=='ranker': return XGBRanker(objective='rank:pairwise',lambdarank_num_pair_per_sample=4,**params)
    return XGBRegressor(objective='reg:pseudohubererror',huber_slope=2.,**params)


def fit_predict(spec,frame,names,train,valid):
    if spec['family']=='rule':
        p=frame.loc[valid,spec['field']].to_numpy()*spec['sign']
        if spec['name']=='trend_blend': p=.5*frame.loc[valid,'rank_relative_21']+.5*frame.loc[valid,'rank_relative_63']
        return np.asarray(p),None
    h=spec['horizon'];y=frame[f'y{h}'].copy()
    # Train on within-date relative outcomes; this removes the spurious market-wide mean.
    if spec['family']=='ranker': target=y.groupby(frame.prediction_date).rank(pct=True).to_numpy()
    else: target=(y-y.groupby(frame.prediction_date).transform('mean')).to_numpy()*100
    model=make_model(spec)
    args={}
    if spec['family']=='ranker': args['qid']=pd.factorize(frame.loc[train,'prediction_date'],sort=True)[0]
    model.fit(frame.loc[train,names].to_numpy(),target[train],**args)
    pred=model.predict(frame.loc[valid,names].to_numpy())
    return pred,model


def run():
    features=pd.read_parquet(CACHE/'price_features.parquet')
    labels=pd.read_parquet(CACHE/'labels_development.parquet')
    frame=features.loc[features.prediction_date<'2024-01-01'].merge(labels,on=['ticker','prediction_date'],validate='one_to_one')
    frame=frame.sort_values(['prediction_date','ticker']).reset_index(drop=True)
    names=[c for c in features if c not in ['ticker','prediction_date','sector','volume_surprise']]
    trials=[];allpred=[]
    for j,spec in enumerate(SPECS):
        path=CACHE/f"price_{spec['name']}.parquet"
        if path.exists():
            saved=pd.read_parquet(path);allpred.append(saved)
            trials.extend(__import__('json').loads((OUT/f"price_trial_{spec['name']}.json").read_text()));continue
        forecasts=[];metrics=[];h=spec['horizon']
        for year in [2020,2021,2022,2023]:
            start=pd.Timestamp(f'{year}-01-01');last=pd.Timestamp(f'{year}-12-31')
            train=((frame.prediction_date<start)&(frame[f'exit{h}']<start)&frame[f'y{h}'].notna()).to_numpy(copy=True)
            if spec.get('years'): train&=(frame.prediction_date>=pd.Timestamp(f"{year-spec['years']}-01-01")).to_numpy()
            valid=frame.prediction_date.dt.year.eq(year).to_numpy()
            started=time.monotonic();pred,model=fit_predict(spec,frame,names,train,valid)
            item=frame.loc[valid,['ticker','prediction_date',f'y{h}',f'exit{h}']].copy()
            item=item.rename(columns={f'y{h}':'target_excess_return',f'exit{h}':'exit_date'})
            item['score']=pred;item['model_name']=spec['name'];item['horizon']=h
            scored=item.loc[item.exit_date<=last]
            d=daily_metrics(scored,'score')
            metric={**spec,'year':year,'train_rows':int(train.sum()),'rows':len(item),'rank':float(d['rank'].mean()),
                'top5_minus_middle10_pp':float(d.top5_minus_middle10_pp.mean()),'seconds':time.monotonic()-started,
                'train_max_exit':str(frame.loc[train,f'exit{h}'].max().date())}
            trials.append(metric);metrics.append(metric);forecasts.append(item)
            event('price_trial',f"{j+1}/{len(SPECS)} {spec['name']} {year}",**metric)
        saved=pd.concat(forecasts,ignore_index=True);saved.to_parquet(path,index=False);allpred.append(saved)
        write_json(OUT/f"price_trial_{spec['name']}.json",metrics)
        pd.DataFrame(trials).to_csv(OUT/'price_experiments.csv',index=False)
    pd.concat(allpred,ignore_index=True).to_parquet(CACHE/'price_oof.parquet',index=False)
    write_json(OUT/'price_search.json',{'specs':SPECS,'feature_names':names,'folds':[2020,2021,2022,2023],
        'all_fold_results_are_development':True,'confirmation_targets_used':False})
    event('price_search','Completed price-family comparison',configurations=len(SPECS),folds=4)


if __name__=='__main__': run()
