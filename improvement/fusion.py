"""Conservative rank fusion and residual correction from honest earlier forecasts."""
import json
import numpy as np
import pandas as pd
import joblib
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from .common import CACHE,OUT,MODELS,event,write_json
from .train_news import dense_features
from .metrics import daily_metrics

KEYS=['ticker','prediction_date']
PRICE_BASES=['momentum63','momentum126','learned_ensemble21','rolling_price_rank21']
NEWS_WEIGHT=[.05,.15,.30]


def percentile(frame,column='score'):
    return frame.groupby('prediction_date')[column].rank(pct=True)-.5


def sources():
    price=pd.read_parquet(CACHE/'price_oof.parquet')
    news=pd.read_parquet(CACHE/'news_oof.parquet')
    experiments=pd.read_csv(OUT/'news_experiments.csv')
    group=experiments.loc[experiments.horizon.eq(21)].groupby(['kind','mode','name']).agg(rank=('rank','mean')).reset_index()
    chosen=[]
    for (kind,mode),rows in group.groupby(['kind','mode']):
        if kind=='semantic' and mode=='all': continue
        chosen.append(rows.sort_values('rank',ascending=False).iloc[0]['name'])
    index=price.loc[price.model_name.eq('momentum126'),KEYS].copy()
    pieces={}
    for name in ['momentum63','momentum126','rolling_price_rank21']:
        part=price.loc[price.model_name.eq(name)].copy();part['rank']=percentile(part)
        pieces[name]=index.merge(part[KEYS+['rank']],on=KEYS,validate='one_to_one')['rank'].to_numpy()
    ensembles=[]
    for name in ['ridge_h21_a10000','ranker_h21','extratrees_h21']:
        part=price.loc[price.model_name.eq(name)].copy();part['rank']=percentile(part)
        ensembles.append(index.merge(part[KEYS+['rank']],on=KEYS,validate='one_to_one')['rank'].to_numpy())
    pieces['learned_ensemble21']=np.mean(ensembles,axis=0)
    news_sources={}
    for name in chosen:
        part=news.loc[news.model_name.eq(name)].copy();part['rank']=percentile(part)
        aligned=index.merge(part[KEYS+['rank','news_count','news_age']],on=KEYS,how='left',validate='one_to_one')
        news_sources[name]=aligned
    return index,pieces,news_sources


def run():
    index,price_sources,news_sources=sources();labels=pd.read_parquet(CACHE/'labels_development.parquet')
    frame=index.merge(labels,on=KEYS,validate='one_to_one')
    frame['target_rank']=frame.y21.groupby(frame.prediction_date).rank(pct=True)-.5
    configs=[];metrics=[]
    previous=pd.read_csv(OUT/'fusion_prediction_experiments.csv') if (OUT/'fusion_prediction_experiments.csv').exists() else pd.DataFrame()
    def save(name,score,config):
        path=CACHE/f'fusion_{name}.parquet'
        if path.exists() and not previous.empty:
            old=pd.read_parquet(path,columns=['score'])
            if np.allclose(old.score.to_numpy(),score,rtol=0,atol=1e-13,equal_nan=True):
                metrics.extend(previous.loc[previous.model_name.eq(name)].to_dict('records'))
                configs.append({'name':name,**config});return
        output=index.copy();output['score']=score;output['model_name']=name;output['horizon']=21
        output.to_parquet(CACHE/f'fusion_{name}.parquet',index=False)
        joined=output.merge(frame[KEYS+['y21','exit21']],on=KEYS,validate='one_to_one').rename(columns={'y21':'target_excess_return'})
        for year,day in joined.groupby(joined.prediction_date.dt.year):
            d=daily_metrics(day.loc[day.exit21<=pd.Timestamp(f'{year}-12-31')],'score')
            metrics.append({'model_name':name,'year':year,'rank':float(d['rank'].mean()),**config})
        configs.append({'name':name,**config})
    for pname,p in price_sources.items():
        for nname,n in news_sources.items():
            ns=n['rank'].to_numpy();available=np.isfinite(ns)
            for weight in NEWS_WEIGHT:
                name=f'{pname}__{nname}__news{int(weight*100)}'
                score=np.where(available,(1-weight)*p+weight*ns,p)
                save(name,score,{'kind':'fixed_rank','price_base':pname,'news_base':nname,'news_weight':weight})
        # Earlier-only statistical blending, with a protective 5%-30% news range.
        best_news=next(name for name in news_sources if name.startswith('semantic_context'))
        n=news_sources[best_news];ns=n['rank'].to_numpy();available=np.isfinite(ns)
        allscores=p.copy();weights_by_year={}
        for year in [2020,2021,2022,2023]:
            before=(frame.prediction_date<pd.Timestamp(f'{year}-01-01'))&(frame.exit21<pd.Timestamp(f'{year}-01-01'))&available
            weight=.1
            if before.sum()>100:
                # Learn the optimal correction toward news on earlier completed outcomes.
                delta=ns[before]-p[before];target=frame.loc[before,'target_rank'].to_numpy()-p[before]
                weight=float(np.clip(np.dot(delta,target)/(np.dot(delta,delta)+10),.05,.30))
            mask=frame.prediction_date.dt.year.eq(year).to_numpy()&available
            allscores[mask]=(1-weight)*p[mask]+weight*ns[mask];weights_by_year[str(year)]=weight
        save(pname+'__learned_gate',allscores,{'kind':'learned_weight','price_base':pname,'news_base':best_news,'weights_by_year':json.dumps(weights_by_year)})
        # News semantic residual correction learns what the price ranking missed.
        features=pd.read_parquet(CACHE/'price_features.parquet',columns=KEYS)
        features['feature_row']=np.arange(len(features))
        mapping=index.merge(features,on=KEYS,validate='one_to_one').feature_row.to_numpy()
        semantic=dense_features('semantic','context')[mapping]
        counts=np.load(CACHE/'news_context_metadata.npz')['count'][mapping]
        for correction in [.25,.5]:
            score=p.copy()
            for year in [2020,2021,2022,2023]:
                train=((frame.prediction_date<pd.Timestamp(f'{year}-01-01'))&(frame.exit21<pd.Timestamp(f'{year}-01-01'))&(counts>0)).to_numpy()
                valid=frame.prediction_date.dt.year.eq(year).to_numpy()&(counts>0)
                if train.sum()<100: continue
                x=np.column_stack([semantic,p])
                model=make_pipeline(StandardScaler(),Ridge(alpha=10000))
                model.fit(x[train],frame.loc[train,'target_rank'].to_numpy()-p[train])
                correction_pred=np.clip(model.predict(x[valid]),-.5,.5)
                score[valid]+=correction*correction_pred
            save(pname+f'__semantic_residual{int(correction*100)}',score,
                 {'kind':'residual','price_base':pname,'news_base':'semantic_context','correction':correction,'alpha':10000})
    pd.DataFrame(metrics).to_csv(OUT/'fusion_prediction_experiments.csv',index=False)
    write_json(OUT/'fusion_search.json',{'configs':configs,'news_configs_selected_on_seen_development':list(news_sources),
        'confirmation_outcomes_used':False,'rank_scores_are_not_calibrated_returns':True})
    event('fusion','Completed conservative rank blends, learned weights and semantic residual corrections',configurations=len(configs))


if __name__=='__main__': run()
