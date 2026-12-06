"""Scheduled quarterly refits test whether models can adapt to regime changes."""
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from xgboost import XGBRegressor
from .common import CACHE,OUT,event,write_json
from .train_news import dense_features
from .metrics import daily_metrics

PRICE_NAMES=['rolling_price_rank21','rolling_price_ridge21','regime_factor21']
NEWS_NAMES=['rolling_news_context21','rolling_news_direct21']


def fit_price(name,features,labels,train,valid,cutoff):
    if name=='regime_factor21':
        bearish=features.loc[valid,'spy_vs_ma200'].to_numpy()<0
        p=features.loc[valid]
        rank126=p.groupby('prediction_date').relative_126.rank(pct=True)-.5
        pred=np.where(bearish,.7*p.rank_relative_63+.3*rank126,
                      .7*p.rank_relative_21+.3*p.rank_relative_63)
        return np.asarray(pred),None
    dates=features.prediction_date
    train=train&(dates>=cutoff-pd.DateOffset(years=3)).to_numpy()
    target=labels.y21.groupby(dates).rank(pct=True).to_numpy()-.5
    weights=np.exp(-(cutoff-dates.loc[train]).dt.days.to_numpy()/365.)
    if name=='rolling_price_rank21':
        names=[c for c in features if c.startswith('rank_') or c.startswith('spy_')]
        x=features[names].to_numpy()
        model=XGBRegressor(n_estimators=120,max_depth=2,learning_rate=.04,min_child_weight=100,
            reg_lambda=30,max_bin=64,random_state=5424,n_jobs=4,subsample=.8,colsample_bytree=.9,tree_method='hist')
        model.fit(x[train],target[train],sample_weight=weights)
        return model.predict(x[valid]),{'model':model,'features':names,'kind':'rolling_price'}
    names=[c for c in features if c not in ['ticker','prediction_date','sector','volume_surprise']]
    x=features[names].to_numpy();scaler=StandardScaler().fit(x[train],sample_weight=weights)
    model=Ridge(alpha=5000).fit(scaler.transform(x[train]),target[train],sample_weight=weights)
    return model.predict(scaler.transform(x[valid])),{'model':model,'scaler':scaler,'features':names,'kind':'rolling_price'}


def fit_news(name,features,labels,train,valid,cutoff):
    mode='direct' if 'direct' in name else 'context'
    x=dense_features('semantic',mode);meta=np.load(CACHE/f'news_{mode}_metadata.npz');covered=meta['count']>0
    train=train&(features.prediction_date>=cutoff-pd.DateOffset(years=2)).to_numpy()&covered
    target=labels.y21.groupby(features.prediction_date).rank(pct=True).to_numpy()-.5
    weights=np.exp(-(cutoff-features.loc[train,'prediction_date']).dt.days.to_numpy()/252.)
    scaler=StandardScaler().fit(x[train],sample_weight=weights)
    model=Ridge(alpha=1000).fit(scaler.transform(x[train]),target[train],sample_weight=weights)
    pred=np.full(int(valid.sum()),np.nan);ok=covered[valid]
    pred[ok]=model.predict(scaler.transform(x[valid][ok]))
    return pred,{'model':model,'scaler':scaler,'mode':mode,'kind':'rolling_news'}


def run():
    features=pd.read_parquet(CACHE/'price_features.parquet')
    labels=features[['ticker','prediction_date']].merge(pd.read_parquet(CACHE/'labels_development.parquet'),on=['ticker','prediction_date'],how='left',validate='one_to_one')
    allmetrics=[]
    for name in PRICE_NAMES+NEWS_NAMES:
        target=CACHE/f"{'news' if name in NEWS_NAMES else 'price'}_{name}.parquet"
        pieces=[]
        for year in [2020,2021,2022,2023]:
            for quarter in [1,4,7,10]:
                first=pd.Timestamp(year,quarter,1);last=first+pd.DateOffset(months=3)
                train=((features.prediction_date<first)&(labels.exit21<first)&labels.y21.notna()).to_numpy()
                valid=features.prediction_date.between(first,last,inclusive='left').to_numpy()
                fit=fit_news if name in NEWS_NAMES else fit_price
                pred,_=fit(name,features,labels,train,valid,first)
                part=labels.loc[valid,['ticker','prediction_date','y21','exit21']].copy().rename(columns={'y21':'target_excess_return','exit21':'exit_date'})
                part['score']=pred;part['model_name']=name;part['horizon']=21
                if name in NEWS_NAMES:
                    mode='direct' if 'direct' in name else 'context';meta=np.load(CACHE/f'news_{mode}_metadata.npz')
                    part['news_count']=meta['count'][valid];part['news_age']=meta['age'][valid]
                pieces.append(part)
        frame=pd.concat(pieces,ignore_index=True);frame.to_parquet(target,index=False)
        for year,g in frame.groupby(frame.prediction_date.dt.year):
            scored=g.loc[g.exit_date<=pd.Timestamp(f'{year}-12-31')]
            d=daily_metrics(scored,'score')
            item={'name':name,'family':'adaptive','kind':'adaptive_semantic' if name in NEWS_NAMES else 'adaptive_price',
                'mode':'direct' if 'direct' in name else 'context','horizon':21,'alpha':1000,'year':int(year),
                'rank':float(d['rank'].mean()),'rows':int(np.isfinite(g.score).sum()),'refit':'quarterly','confirmation_used':False}
            allmetrics.append(item)
        event('adaptive','Completed scheduled quarterly-refit comparison',model=name)
    pd.DataFrame(allmetrics).to_csv(OUT/'adaptive_experiments.csv',index=False)


def merge():
    allstats=pd.read_csv(OUT/'adaptive_experiments.csv')
    for kind,names in [('price',PRICE_NAMES),('news',NEWS_NAMES)]:
        path=CACHE/f'{kind}_oof.parquet';old=pd.read_parquet(path)
        old=old.loc[~old.model_name.isin(names)]
        new=[pd.read_parquet(CACHE/f'{kind}_{name}.parquet') for name in names]
        pd.concat([old,*new],ignore_index=True).to_parquet(path,index=False)
        csvpath=OUT/f'{kind}_experiments.csv';stats=pd.read_csv(csvpath)
        stats=stats.loc[~stats.name.isin(names)]
        extra=allstats.loc[allstats.name.isin(names)]
        pd.concat([stats,extra],ignore_index=True).to_csv(csvpath,index=False)
    event('adaptive','Merged completed adaptive comparisons into the study catalog')


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--merge',action='store_true');a=p.parse_args()
    merge() if a.merge else run()
