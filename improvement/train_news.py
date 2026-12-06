"""Semantic and sentiment news models, with more years and clearer company links."""
import json
import time
import joblib
import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import Ridge
from sklearn.feature_extraction.text import TfidfVectorizer
from .common import ROOT,CACHE,OUT,MODELS,event,write_json
from .metrics import daily_metrics

SPECS=[
    *[{'name':f'semantic_{mode}_h{h}_a{alpha}','kind':'semantic','mode':mode,'horizon':h,'alpha':alpha}
      for mode in ['all','direct','context'] for h in [5,21] for alpha in [100,1000]],
    *[{'name':f'sentiment_context_h{h}_a{alpha}','kind':'sentiment','mode':'context','horizon':h,'alpha':alpha}
      for h in [5,21] for alpha in [100,1000]],
    *[{'name':f'tfidf_direct_h{h}','kind':'tfidf','mode':'direct','horizon':h,'alpha':100}
      for h in [5,21]],
]


def dense_features(kind,mode):
    path=CACHE/f'{kind}_{mode}_features.npy'
    if path.exists(): return np.load(path,mmap_mode='r')
    a=sparse.load_npz(CACHE/f'news_{mode}.npz')
    meta=np.load(CACHE/f'news_{mode}_metadata.npz');count=meta['count'];age=meta['age']
    if kind=='semantic':
        x=np.asarray(a@np.load(CACHE/'semantic.npy',mmap_mode='r'),dtype='float32')
    else:
        p=np.load(CACHE/'sentiment.npy',mmap_mode='r');mean=np.asarray(a@p)
        signed=p[:,0]-p[:,1]
        sd=np.sqrt(np.maximum(np.asarray(a@(signed**2)).ravel()-np.asarray(a@signed).ravel()**2,0))
        x=np.column_stack([mean[:,:2],sd]).astype('float32')
    x=np.column_stack([x,np.log1p(count),age,count>0]).astype('float32')
    np.save(path,x);return np.load(path,mmap_mode='r')


def fit(spec,features,labels,train,valid):
    mode=spec['mode'];kind=spec['kind'];h=spec['horizon']
    count=np.load(CACHE/f'news_{mode}_metadata.npz')['count']
    eligible=count>0
    train=train&eligible
    target=labels[f'y{h}'];target=(target-target.groupby(features.prediction_date).transform('mean')).to_numpy()*100
    if kind=='tfidf':
        a=sparse.load_npz(CACHE/f'news_{mode}.npz');docs=pd.read_parquet(CACHE/'texts.parquet')
        used=np.unique(a[train].indices)
        vectorizer=TfidfVectorizer(max_features=10000,min_df=3,max_df=.98,ngram_range=(1,2),sublinear_tf=True,stop_words='english')
        vectorizer.fit(docs.text.iloc[used])
        x=(a@vectorizer.transform(docs.text)).tocsr()
        model=Ridge(alpha=spec['alpha'],solver='lsqr',tol=1e-4).fit(x[train],target[train])
        bundle={'model':model,'vectorizer':vectorizer,'spec':spec}
    else:
        x=dense_features(kind,mode)
        model=make_pipeline(StandardScaler(),Ridge(alpha=spec['alpha'])).fit(x[train],target[train])
        bundle={'model':model,'spec':spec}
    pred=np.full(int(valid.sum()),np.nan)
    available=eligible[valid]
    pred[available]=model.predict(x[valid][available])
    return pred,bundle


def run():
    features=pd.read_parquet(CACHE/'price_features.parquet',columns=['ticker','prediction_date'])
    labels=pd.read_parquet(CACHE/'labels_development.parquet')
    labels=features.merge(labels,on=['ticker','prediction_date'],how='left',validate='one_to_one')
    trials=[];allpred=[]
    for j,spec in enumerate(SPECS):
        path=CACHE/f"news_{spec['name']}.parquet"
        if path.exists():
            allpred.append(pd.read_parquet(path));trials.extend(json.loads((OUT/f"news_trial_{spec['name']}.json").read_text()));continue
        forecasts=[];metrics=[];h=spec['horizon'];meta=np.load(CACHE/f"news_{spec['mode']}_metadata.npz")
        for year in [2020,2021,2022,2023]:
            start=pd.Timestamp(f'{year}-01-01');end=pd.Timestamp(f'{year}-12-31')
            train=((features.prediction_date<start)&(labels[f'exit{h}']<start)&labels[f'y{h}'].notna()).to_numpy()
            valid=features.prediction_date.dt.year.eq(year).to_numpy()
            started=time.monotonic();pred,bundle=fit(spec,features,labels,train,valid)
            item=labels.loc[valid,['ticker','prediction_date',f'y{h}',f'exit{h}']].copy().rename(columns={f'y{h}':'target_excess_return',f'exit{h}':'exit_date'})
            item['score']=pred;item['model_name']=spec['name'];item['horizon']=h
            item['news_count']=meta['count'][valid];item['news_age']=meta['age'][valid]
            scored=item.loc[(item.exit_date<=end)&np.isfinite(item.score)]
            d=daily_metrics(scored,'score')
            metric={**spec,'year':year,'train_rows':int((train&(meta['count']>0)).sum()),'rows':len(scored),
                'rank':float(d['rank'].mean()),'top5_minus_middle10_pp':float(d.top5_minus_middle10_pp.mean()),
                'seconds':time.monotonic()-started,'train_max_exit':str(labels.loc[train,f'exit{h}'].max().date())}
            trials.append(metric);metrics.append(metric);forecasts.append(item)
            event('news_trial',f"{j+1}/{len(SPECS)} {spec['name']} {year}",**metric)
        saved=pd.concat(forecasts,ignore_index=True);saved.to_parquet(path,index=False);allpred.append(saved)
        write_json(OUT/f"news_trial_{spec['name']}.json",metrics)
        pd.DataFrame(trials).to_csv(OUT/'news_experiments.csv',index=False)
    pd.concat(allpred,ignore_index=True).to_parquet(CACHE/'news_oof.parquet',index=False)
    write_json(OUT/'news_search.json',{'specs':SPECS,'folds':[2020,2021,2022,2023],
        'earlier_records_from_2010':True,'confirmation_outcomes_used':False})
    event('news_search','Completed richer news-family comparison',configurations=len(SPECS))


if __name__=='__main__': run()
