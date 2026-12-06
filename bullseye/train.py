"""Bounded validation search, frozen configuration, then one final test."""
from __future__ import annotations
import argparse
import json
import time
import joblib
import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor
from .common import ROOT,CACHE,OUT,MODELS,KEYS,SEED,event,write_json,digest,prediction_frame
from .metrics import summary,daily_metrics,block_interval
from .prepare import PRICE
from .learned_fusion import fit_fusion,predict_fusion

ALPHAS=(1.,10.,100.)
PRICE_ALPHAS=(10.,100.,1000.)
WEIGHTS=(.25,.5,.75) # price weight; remaining weight is news


def price_model(kind,setting):
    if kind=='ridge': return make_pipeline(StandardScaler(),Ridge(alpha=setting))
    return XGBRegressor(n_estimators=int(setting),max_depth=2,learning_rate=.05,min_child_weight=20,
        subsample=.8,colsample_bytree=.8,reg_lambda=5.,random_state=SEED,n_jobs=4,tree_method='hist')


def inputs():
    price=joblib.load(CACHE/'price_inputs.joblib')
    meta=price['meta']; grid=pd.read_parquet(CACHE/'news_grid.parquet')
    a=sparse.load_npz(CACHE/'article_aggregation.npz')
    docs=pd.read_parquet(CACHE/'headlines.parquet')
    sentiments=pd.read_parquet(CACHE/'finbert_scores.parquet')
    if not sentiments.headline.equals(docs.headline): raise ValueError('Sentiment input mismatch')
    probs=sentiments[['positive','negative','neutral']].to_numpy()
    mean=np.asarray(a@probs)
    signed=probs[:,0]-probs[:,1]
    signed_mean=np.asarray(a@signed).ravel()
    signed_sd=np.sqrt(np.maximum(np.asarray(a@(signed**2)).ravel()-signed_mean**2,0))
    entropy=-(probs*np.log(np.maximum(probs,1e-10))).sum(axis=1)
    age=np.fromfile(CACHE/'latest_news_age.f32',dtype='float32')
    dense=np.column_stack([mean[:,:2],signed_sd,np.asarray(a@entropy).ravel(),np.log1p(grid.news_count),age])
    return price,grid,a,docs,dense


def news_fit(kind,alpha,train,y,a,docs,dense):
    if kind=='finbert':
        model=make_pipeline(StandardScaler(),Ridge(alpha=alpha))
        model.fit(dense[train],y[train]*100)
        return {'kind':kind,'model':model}
    used=np.unique(a[train].indices)
    vec=TfidfVectorizer(max_features=15000,min_df=2,max_df=.98,ngram_range=(1,2),
                        stop_words='english',sublinear_tf=True,dtype=np.float64)
    vec.fit(docs.headline.iloc[used])
    article_x=vec.transform(docs.headline)
    x=(a@article_x).tocsr()
    model=Ridge(alpha=alpha,solver='lsqr',tol=1e-5)
    model.fit(x[train],y[train]*100)
    return {'kind':kind,'vectorizer':vec,'model':model}


def news_predict(bundle,a,docs,dense):
    x=dense if bundle['kind']=='finbert' else a@bundle['vectorizer'].transform(docs.headline)
    return bundle['model'].predict(x)/100


def split(meta,first,last):
    year=meta.prediction_date.str[:4].astype(int)
    exit_year=meta.exit_date.str[:4].astype(int)
    return (year.between(first,last)&exit_year.le(last)).to_numpy()


def to_rank(value): return -np.inf if value is None or not np.isfinite(value) else value


def evaluate_table(table,stage,intervals=False):
    metrics=[];daily=[]
    model_cols=['zero','trend','price','news_tfidf','news_finbert','news','fusion_equal','fusion_weighted','fusion_neural','fusion_gate','combined']
    for label,period in [('all',table),*[(str(y),g) for y,g in table.groupby(table.prediction_date.str[:4])]]:
        # Avoid duplicating the same single-year validation summary.
        if label!='all' and period.prediction_date.str[:4].nunique()==table.prediction_date.str[:4].nunique()==1: continue
        for scope,rows in [('full_universe',period),('matched_news',period.loc[period.news_eligible])]:
            for model in model_cols:
                if scope=='full_universe' and model.startswith('news'): continue
                result=summary(rows,model,intervals)
                metrics.append({'period':label,'scope':scope,'model':model,**result})
                d=daily_metrics(rows,model).assign(period=label,scope=scope,model=model)
                daily.append(d)
    pd.DataFrame(metrics).to_csv(OUT/f'{stage}_metrics.csv',index=False)
    pd.concat(daily,ignore_index=True).to_csv(OUT/f'{stage}_daily_metrics.csv',index=False)
    matched=table.loc[table.news_eligible]
    paired=daily_metrics(matched,'combined').merge(daily_metrics(matched,'price'),on='prediction_date',suffixes=('_fusion','_price'))
    delta=paired['rank_fusion']-paired['rank_price']
    write_json(OUT/f'{stage}_paired_comparison.json',{'scope':'matched_news','mean_daily_rank_difference_fusion_minus_price':float(delta.mean()),
        'paired_ten_session_block_95_interval':block_interval(delta),'block_repetitions':2000,'block_sessions':10,
        'date_count':len(paired)})
    coverage=table.groupby('prediction_date').agg(companies=('ticker','size'),news_companies=('news_eligible','sum'))
    coverage['fallback_companies']=coverage.companies-coverage.news_companies
    coverage.to_csv(OUT/f'{stage}_coverage.csv')


def export(table,stage):
    names=['zero','trend','price','news_tfidf','news_finbert','news','fusion_equal','fusion_weighted','fusion_neural','fusion_gate','combined']
    rows=[]
    for name in names:
        finite=np.isfinite(table[name]); rows.append(prediction_frame(table.loc[finite],name,table.loc[finite,name]))
    pd.concat(rows,ignore_index=True).to_csv(OUT/f'{stage}_predictions.csv',index=False,float_format='%.12g')
    table.to_csv(OUT/f'{stage}_company_days.csv',index=False,float_format='%.12g')
    prediction_frame(table,'combined',table.combined).to_csv(OUT/f'combined_predictions_{stage}.csv',index=False,float_format='%.12g')


def validation():
    if (OUT/'frozen_config.json').exists(): raise RuntimeError('Validation is frozen; use a new output directory for a new study')
    MODELS.mkdir(parents=True,exist_ok=True)
    price,grid,a,docs,dense=inputs()
    meta=price['meta']
    dev=pd.read_parquet(CACHE/'development_targets.parquet')
    py=meta[KEYS].merge(dev,on=KEYS,how='left',validate='one_to_one').target_excess_return.to_numpy()
    ny=grid[KEYS].merge(dev,on=KEYS,how='left',validate='one_to_one').target_excess_return.to_numpy()
    ptr=split(meta,2017,2020); pva=split(meta,2021,2021)
    ntr=split(grid,2020,2020)&grid.news_eligible.to_numpy()
    nva=split(grid,2021,2021)
    if not np.isfinite(py[ptr|pva]).all() or not np.isfinite(ny[ntr|nva]).all(): raise ValueError('Missing development targets')
    if meta.loc[ptr,'exit_date'].max()>=meta.loc[pva,'prediction_date'].min(): raise ValueError('Price label overlap')
    if grid.loc[ntr,'exit_date'].max()>=grid.loc[nva,'prediction_date'].min(): raise ValueError('News label overlap')
    table=meta.loc[pva].reset_index(drop=True)
    table['target_excess_return']=py[pva]; table['zero']=0.;table['trend']=price['trend'][pva]
    experiments=[];price_candidates=[];news_candidates=[]
    for alpha in PRICE_ALPHAS:
        started=time.monotonic();model=make_pipeline(StandardScaler(),Ridge(alpha=alpha))
        model.fit(price['x'][ptr],py[ptr]*100)
        pred=model.predict(price['x'][pva])/100
        met=summary(table.assign(candidate=pred),'candidate')
        item={'family':'price_ridge','alpha':alpha,'train_rows':int(ptr.sum()),'seconds':time.monotonic()-started,**met}
        experiments.append(item);price_candidates.append((item,pred,model))
        event('validation','Evaluated price Ridge',**item)
    for rounds in (20,60):
        started=time.monotonic();model=price_model('xgboost',rounds)
        model.fit(price['x'][ptr],py[ptr]*100)
        pred=model.predict(price['x'][pva])/100
        met=summary(table.assign(candidate=pred),'candidate')
        item={'family':'price_xgboost','alpha':float(rounds),'train_rows':int(ptr.sum()),'seconds':time.monotonic()-started,**met}
        experiments.append(item);price_candidates.append((item,pred,model))
        event('validation','Evaluated shallow price XGBoost',**item)
    selected_price=max(price_candidates,key=lambda t:to_rank(t[0]['mean_daily_spearman']))
    table['price']=selected_price[1]
    joblib.dump(selected_price[2],MODELS/'validation_price.joblib')
    news_view=grid.loc[nva].reset_index(drop=True)
    news_view['target_excess_return']=ny[nva]
    best_by_kind={}
    for kind in ('tfidf','finbert'):
        subset=[]
        for alpha in ALPHAS:
            started=time.monotonic();bundle=news_fit(kind,alpha,ntr,ny,a,docs,dense)
            pred=news_predict(bundle,a,docs,dense)[nva]
            pred[~news_view.news_eligible.to_numpy()]=np.nan
            met=summary(news_view.loc[news_view.news_eligible].assign(candidate=pred[news_view.news_eligible]),'candidate')
            item={'family':kind,'alpha':alpha,'train_rows':int(ntr.sum()),'seconds':time.monotonic()-started,**met}
            experiments.append(item);subset.append((item,pred,bundle));news_candidates.append((item,pred,bundle))
            event('validation','Evaluated news model',**item)
        best_by_kind[kind]=max(subset,key=lambda t:to_rank(t[0]['mean_daily_spearman']))
        joblib.dump(best_by_kind[kind][2],MODELS/f'validation_{kind}.joblib')
        news_view['news_'+kind]=best_by_kind[kind][1]
    selected_news=max(news_candidates,key=lambda t:to_rank(t[0]['mean_daily_spearman']))
    news_view['news']=selected_news[1]
    table=table.merge(news_view[KEYS+['news_eligible','news_count','news','news_tfidf','news_finbert']],on=KEYS,validate='one_to_one')
    table['fusion_equal']=blend(table.price,table.news,.5)
    fusion_candidates=[]
    for weight in WEIGHTS:
        pred=blend(table.price,table.news,weight)
        met=summary(table.assign(candidate=pred),'candidate')
        item={'family':'fusion_weight','price_weight':weight,'train_rows':0,**met}
        experiments.append(item);fusion_candidates.append((item,pred))
        event('validation','Evaluated fixed fusion weight',**item)
    selected_fusion=max(fusion_candidates,key=lambda t:to_rank(t[0]['mean_daily_spearman']))
    table['fusion_weighted']=selected_fusion[1]
    # Base learners predicting these 2020 rows never fit their outcomes.
    selected_price_family=selected_price[0]['family'].removeprefix('price_')
    oof=build_oof(price,grid,a,docs,dense,py,ny,selected_price_family,selected_price[0]['alpha'],
                  selected_news[0]['family'],selected_news[0]['alpha'])
    oof.to_csv(OUT/'fusion_training_oof.csv',index=False)
    latest=np.fromfile(CACHE/'latest_news_age.f32',dtype='float32')
    news_view['latest_news_age']=latest[nva]
    table=table.merge(news_view[KEYS+['latest_news_age']],on=KEYS,validate='one_to_one')
    fusion_options=[('fusion_weighted',selected_fusion[0],selected_fusion[1])]
    for kind in ('neural','gate'):
        bundle=fit_fusion(kind,oof.price,oof.news,oof.news_count,oof.latest_news_age,oof.target_excess_return)
        pred,weights=predict_fusion(bundle,table.price,table.news,table.news_count,table.latest_news_age)
        name='fusion_'+kind;table[name]=pred
        if kind=='gate': table['gate_price_weight']=weights
        item={'family':name,'train_rows':len(oof),**summary(table,name)}
        experiments.append(item);fusion_options.append((name,item,pred))
        joblib.dump(bundle,MODELS/f'fusion_{kind}.joblib')
        write_json(OUT/f'fusion_{kind}_training.json',{k:bundle[k] for k in ('kind','epochs','seed','hidden_units','learning_rate','weight_decay','training_losses','training_rows')})
        event('validation','Evaluated learned fusion on honest earlier forecasts',**item)
    selected_method=max(fusion_options,key=lambda t:to_rank(t[1]['mean_daily_spearman']))
    table['combined']=selected_method[2]
    for name in ('zero','trend'):
        experiments.append({'family':name,'train_rows':0,**summary(table,name)})
    pd.DataFrame(experiments).to_csv(OUT/'validation_experiments.csv',index=False)
    evaluate_table(table,'validation',intervals=True);export(table,'validation')
    config={'seed':SEED,'price_family':selected_price_family,'price_alpha':selected_price[0]['alpha'],
        'news_family':selected_news[0]['family'],'news_alpha':selected_news[0]['alpha'],
        'news_ablation_alphas':{k:v[0]['alpha'] for k,v in best_by_kind.items()},
        'price_weight':selected_fusion[0]['price_weight'],'features':price['names'],
        'fusion_method':selected_method[0],
        'train_price_years_validation':[2017,2020],'train_news_years_validation':[2020,2020],
        'validation_year':2021,'final_test_years':[2022,2023],
        'selection':'2021 daily ranking: price and news within family; fusion on full universe',
        'refit':'price 2017-2021; news 2020-2021; completed outcomes only; fixed model through 2023',
        'data_manifest_sha256':digest(OUT/'data_manifest.json'),
        'finbert_manifest_sha256':digest(OUT/'finbert_manifest.json'),
        'scope':'frozen FinBERT; trained Ridge regressions; weighted, neural and gated late fusion; learned combiners fit chronological 2020 OOF forecasts and remain fixed after base-model refit'}
    write_json(OUT/'selected_models.json',config)
    event('validation','Finished bounded development search; awaiting portfolio freeze',selected=config)


def blend(price,news,price_weight):
    price=np.asarray(price,dtype=float);news=np.asarray(news,dtype=float)
    return np.where(np.isfinite(news),price_weight*price+(1-price_weight)*news,price)


def build_oof(price,grid,a,docs,dense,py,ny,price_family,price_alpha,news_kind,news_alpha):
    """Expanding fits and five-session label purging before each 2020 fold."""
    meta=price['meta'];pieces=[]
    positions=meta[KEYS].assign(price_row=np.arange(len(meta)))
    mapping=grid[KEYS].merge(positions,on=KEYS,validate='one_to_one').price_row.to_numpy()
    age=np.fromfile(CACHE/'latest_news_age.f32',dtype='float32')
    for first,last in [('2020-07-01','2020-08-31'),('2020-09-01','2020-10-31'),('2020-11-01','2020-12-31')]:
        ptr=(meta.prediction_date.lt(first)&meta.exit_date.lt(first)).to_numpy()
        ntr=(grid.prediction_date.lt(first)&grid.exit_date.lt(first)&grid.news_eligible).to_numpy()
        va=(grid.prediction_date.between(first,last)&grid.exit_date.le(last)&grid.news_eligible).to_numpy()
        if not va.any() or ntr.sum()<100: raise ValueError('Insufficient honest fusion training data')
        pm=price_model(price_family,price_alpha).fit(price['x'][ptr],py[ptr]*100)
        nm=news_fit(news_kind,news_alpha,ntr,ny,a,docs,dense)
        fold=grid.loc[va,KEYS+['news_count']].copy()
        fold['price']=pm.predict(price['x'][mapping[va]])/100
        fold['news']=news_predict(nm,a,docs,dense)[va]
        fold['latest_news_age']=age[va];fold['target_excess_return']=ny[va]
        fold['fold_start']=first;fold['price_training_max_exit']=meta.loc[ptr,'exit_date'].max()
        fold['news_training_max_exit']=grid.loc[ntr,'exit_date'].max()
        pieces.append(fold)
        event('oof','Built purged earlier-to-later fusion fold',first=first,last=last,rows=len(fold),price_train=int(ptr.sum()),news_train=int(ntr.sum()))
    return pd.concat(pieces,ignore_index=True)


def final_test():
    frozen=OUT/'frozen_config.json'
    expected=(OUT/'frozen_config.sha256').read_text().strip()
    if digest(frozen)!=expected: raise ValueError('Frozen configuration was changed')
    if (OUT/'test_started.json').exists(): raise RuntimeError('Final test already started; do not silently rerun or retune')
    config=json.loads(frozen.read_text())
    if digest(OUT/'data_manifest.json')!=config['data_manifest_sha256']: raise ValueError('Data manifest changed')
    if digest(OUT/'finbert_manifest.json')!=config['finbert_manifest_sha256']: raise ValueError('FinBERT manifest changed')
    price,grid,a,docs,dense=inputs();meta=price['meta']
    dev=pd.read_parquet(CACHE/'development_targets.parquet')
    py=meta[KEYS].merge(dev,on=KEYS,how='left',validate='one_to_one').target_excess_return.to_numpy()
    ny=grid[KEYS].merge(dev,on=KEYS,how='left',validate='one_to_one').target_excess_return.to_numpy()
    ptr=split(meta,2017,2021);pte=split(meta,2022,2023)
    ntr=split(grid,2020,2021)&grid.news_eligible.to_numpy();nte=split(grid,2022,2023)
    model=price_model(config['price_family'],config['price_alpha'])
    model.fit(price['x'][ptr],py[ptr]*100);joblib.dump(model,MODELS/'final_price.joblib')
    table=meta.loc[pte].reset_index(drop=True)
    table['price']=model.predict(price['x'][pte])/100
    table['zero']=0.;table['trend']=price['trend'][pte]
    news_view=grid.loc[nte].reset_index(drop=True)
    for kind,alpha in config['news_ablation_alphas'].items():
        bundle=news_fit(kind,alpha,ntr,ny,a,docs,dense)
        pred=news_predict(bundle,a,docs,dense)[nte];pred[~news_view.news_eligible.to_numpy()]=np.nan
        news_view['news_'+kind]=pred;joblib.dump(bundle,MODELS/f'final_{kind}.joblib')
    news_view['news']=news_view['news_'+config['news_family']]
    table=table.merge(news_view[KEYS+['news_eligible','news_count','news','news_tfidf','news_finbert']],on=KEYS,validate='one_to_one')
    table['fusion_equal']=blend(table.price,table.news,.5)
    table['fusion_weighted']=blend(table.price,table.news,config['price_weight'])
    age=np.fromfile(CACHE/'latest_news_age.f32',dtype='float32')
    news_view['latest_news_age']=age[nte]
    table=table.merge(news_view[KEYS+['latest_news_age']],on=KEYS,validate='one_to_one')
    for kind in ('neural','gate'):
        bundle=joblib.load(MODELS/f'fusion_{kind}.joblib')
        pred,weights=predict_fusion(bundle,table.price,table.news,table.news_count,table.latest_news_age)
        table['fusion_'+kind]=pred
        if kind=='gate': table['gate_price_weight']=weights
    table['combined']=table[config['fusion_method']]
    # Freeze predictions before opening reserved test outcomes.
    export(table.assign(target_excess_return=np.nan),'test_unscored')
    write_json(OUT/'test_started.json',{'frozen_config_sha256':expected,'prediction_sha256':digest(OUT/'test_unscored_predictions.csv'),
        'price_training_rows':int(ptr.sum()),'news_training_rows':int(ntr.sum()),'test_rows':len(table),
        'note':'All test predictions generated before reading test target values'})
    event('test','Frozen forecasts; opening reserved outcomes for final evaluation')
    targets=pd.read_csv(PRICE,usecols=KEYS+['target_excess_return'])
    table=table.merge(targets,on=KEYS,validate='one_to_one')
    if table.target_excess_return.isna().any(): raise ValueError('Missing final target')
    evaluate_table(table,'test',intervals=True);export(table,'test')
    # Report prediction behavior across months and companies, without reselection.
    monthly=[];companies=[]
    for name in ('price','news','combined'):
        for month,g in table.groupby(table.prediction_date.str[:7]):
            monthly.append({'month':month,'model':name,**summary(g,name)})
        for ticker,g in table.groupby('ticker'):
            finite=g[np.isfinite(g[name])]
            companies.append({'ticker':ticker,'model':name,'rows':len(finite),
                'mae_pp':float((finite[name]-finite.target_excess_return).abs().mean()*100),
                'sign_accuracy':float(((finite[name]>0)==(finite.target_excess_return>0)).mean())})
    pd.DataFrame(monthly).to_csv(OUT/'test_monthly_metrics.csv',index=False)
    pd.DataFrame(companies).to_csv(OUT/'test_company_metrics.csv',index=False)
    event('test','Completed final evaluation; no model reselection',test_rows=len(table))


def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['validation','test']);args=p.parse_args()
    (validation if args.stage=='validation' else final_test)()


if __name__=='__main__': main()
