"""Early fusion: reduce semantic features on training text, then learn rankings."""
import time
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from xgboost import XGBRegressor
from .common import CACHE,OUT,event,write_json
from .train_news import dense_features
from .metrics import daily_metrics

SPECS=[{'name':'joint_ridge21','family':'ridge','horizon':21},
       {'name':'joint_xgb21','family':'xgb','horizon':21}]


def fit(spec,features,labels,train,valid):
    news=dense_features('semantic','context');meta=np.load(CACHE/'news_context_metadata.npz')
    pca=PCA(n_components=24,svd_solver='randomized',random_state=5424)
    covered=train&(meta['count']>0)
    pca.fit(news[covered,:384])
    reduced=pca.transform(news[:,:384]);reduced[meta['count']==0]=0
    names=[c for c in features if c not in ['ticker','prediction_date','sector','volume_surprise']]
    x=np.column_stack([features[names].to_numpy(),reduced,news[:,384:]])
    h=spec['horizon'];target=labels[f'y{h}'].groupby(features.prediction_date).rank(pct=True).to_numpy()-.5
    if spec['family']=='ridge': model=make_pipeline(StandardScaler(),Ridge(alpha=1000))
    else:
        model=XGBRegressor(n_estimators=180,max_depth=3,learning_rate=.03,min_child_weight=100,
            reg_lambda=20,max_bin=64,n_jobs=4,random_state=5424,subsample=.8,colsample_bytree=.7,tree_method='hist')
    model.fit(x[train],target[train])
    return model.predict(x[valid]),{'pca':pca,'model':model,'price_features':names,'spec':spec}


def run():
    features=pd.read_parquet(CACHE/'price_features.parquet')
    labels=features[['ticker','prediction_date']].merge(pd.read_parquet(CACHE/'labels_development.parquet'),on=['ticker','prediction_date'],how='left',validate='one_to_one')
    trials=[]
    for spec in SPECS:
        forecasts=[];h=spec['horizon']
        for year in [2020,2021,2022,2023]:
            start=pd.Timestamp(f'{year}-01-01');end=pd.Timestamp(f'{year}-12-31')
            train=((features.prediction_date<start)&(features.prediction_date>=pd.Timestamp(f'{year-5}-01-01'))&(labels[f'exit{h}']<start)&labels[f'y{h}'].notna()).to_numpy()
            valid=features.prediction_date.dt.year.eq(year).to_numpy()
            began=time.monotonic();pred,bundle=fit(spec,features,labels,train,valid)
            frame=labels.loc[valid,['ticker','prediction_date',f'y{h}',f'exit{h}']].copy().rename(columns={f'y{h}':'target_excess_return',f'exit{h}':'exit_date'})
            frame['score']=pred;frame['model_name']=spec['name'];frame['horizon']=h
            day=daily_metrics(frame.loc[frame.exit_date<=end],'score')
            item={**spec,'year':year,'train_rows':int(train.sum()),'rank':float(day['rank'].mean()),'seconds':time.monotonic()-began}
            trials.append(item);forecasts.append(frame);event('joint_trial','Evaluated early-fusion learner',**item)
        pd.concat(forecasts,ignore_index=True).to_parquet(CACHE/f"fusion_{spec['name']}.parquet",index=False)
    pd.DataFrame(trials).to_csv(OUT/'joint_experiments.csv',index=False)
    write_json(OUT/'joint_search.json',{'specs':SPECS,'pca_training_only':True,'confirmation_outcomes_used':False})


if __name__=='__main__': run()
