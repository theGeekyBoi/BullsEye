"""Freeze a shortlist, then evaluate the genuinely later coverage-based interval."""
import json
from dataclasses import asdict
import joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from .common import ROOT,CACHE,OUT,MODELS,event,write_json,digest
from .portfolio import Policy,prepare_arrays,simulate
from .sweep import prepare_benchmarks
from . import train_price,train_news,joint
from . import adaptive
from .fusion import sources,percentile
from .metrics import daily_metrics
from bullseye.metrics import block_interval

START='2024-05-01';END='2024-09-30';KEYS=['ticker','prediction_date']


def freeze():
    target=OUT/'frozen_shortlist.json'
    if target.exists(): raise RuntimeError('Improvement shortlist is already frozen')
    trials=pd.read_csv(OUT/'fusion_portfolio_experiments.csv')
    robust=trials.sort_values('selection_score',ascending=False).iloc[0]
    eligible=trials.loc[trials.selection_score.ge(0)]
    if eligible.empty: eligible=trials
    champion=eligible.sort_values('seen_2022_2023_net_return',ascending=False).iloc[0]
    configs=json.loads((OUT/'fusion_search.json').read_text())['configs']+[
        {'name':s['name'],'kind':'joint','spec':s} for s in joint.SPECS]
    lookup={s['name']:s for s in configs}
    selected=[]
    for role,row in [('robust_primary',robust),('seen_period_champion',champion)]:
        name=row.model_name
        selected.append({'role':role,'model_name':name,'config':lookup[name],
            'policy':{k:row[k] for k in ['strength','every','cap','risk','cost_bps']},
            'development_selection_score':row.selection_score,'seen_2022_2023_return':row.seen_2022_2023_net_return})
    for item in selected: item['policy']['every']=int(item['policy']['every'])
    payload={'confirmation_start':START,'confirmation_end':END,'coverage_chosen_without_outcomes':True,
        'selected':selected,'refit_cutoff':'2024-01-01','target_horizon_sessions':21,
        'previous_test_is_seen_development':True,'selection_methods':{
            'robust_primary':'mean annual log excess over monthly equal weight minus half its across-year standard deviation, 2020-2023',
            'seen_period_champion':'best 2022-2023 return among nonnegative four-year robustness scores'},
        'uncertainty':{'circular_block_sessions':21,'resamples':2000,'interval_level':.95,'multiple_search_adjusted':False},
        'manifests':{p.name:digest(p) for p in [OUT/'price_data_manifest.json',OUT/'news_manifest.json',OUT/'encoder_manifest.json']}}
    write_json(target,payload);(OUT/'frozen_shortlist.sha256').write_text(digest(target)+'\n')
    event('freeze','Frozen two declared candidates before later confirmation',selected=selected,hash=digest(target))


def inference(config,features,labels,valid,cache):
    cutoff=pd.Timestamp('2024-01-01')
    index,pieces,news_sources=sources()
    oof=index.merge(labels,on=KEYS,validate='one_to_one')
    target_rank=oof.y21.groupby(oof.prediction_date).rank(pct=True)-.5
    oof['target_rank']=target_rank
    final_index=features.loc[valid,KEYS].reset_index(drop=True)
    def rank_values(values):
        temporary=final_index.assign(score=values)
        return percentile(temporary).to_numpy()
    def price(name):
        if name in cache: return cache[name]
        if name.startswith('momentum'):
            field={'momentum63':'relative_63','momentum126':'relative_126'}[name]
            result=rank_values(features.loc[valid,field].to_numpy())
        elif name.startswith('rolling_'):
            aligned=features[KEYS].merge(labels,on=KEYS,how='left',validate='one_to_one')
            train=((features.prediction_date<cutoff)&(aligned.exit21<cutoff)&aligned.y21.notna()).to_numpy()
            pred,bundle=adaptive.fit_price(name,features,aligned,train,valid,cutoff)
            result=rank_values(pred);joblib.dump(bundle,MODELS/f'final_{name}.joblib')
        else:
            values=[]
            for base in ['ridge_h21_a10000','ranker_h21','extratrees_h21']:
                spec=next(s for s in train_price.SPECS if s['name']==base)
                frame=features.merge(labels,on=KEYS,how='left',validate='one_to_one')
                train=((frame.prediction_date<cutoff)&(frame.exit21<cutoff)&frame.y21.notna()).to_numpy(copy=True)
                train&=(frame.prediction_date>=pd.Timestamp(f"{2024-spec['years']}-01-01")).to_numpy()
                names=json.loads((OUT/'price_search.json').read_text())['feature_names']
                pred,model=train_price.fit_predict(spec,frame,names,train,valid)
                joblib.dump(model,MODELS/f'final_{base}.joblib');values.append(rank_values(pred))
            result=np.mean(values,axis=0)
        cache[name]=result;return result
    def news(name):
        key='news_'+name
        if key in cache: return cache[key]
        aligned=features[KEYS].merge(labels,on=KEYS,how='left',validate='one_to_one')
        train=((features.prediction_date<cutoff)&(aligned.exit21<cutoff)&aligned.y21.notna()).to_numpy()
        if name.startswith('rolling_news_'):
            pred,bundle=adaptive.fit_news(name,features,aligned,train,valid,cutoff)
        else:
            spec=next(s for s in train_news.SPECS if s['name']==name)
            pred,bundle=train_news.fit(spec,features,aligned,train,valid)
        joblib.dump(bundle,MODELS/f'final_{name}.joblib')
        result=rank_values(pred);cache[key]=result;return result
    kind=config['kind']
    if kind=='joint':
        aligned=features[KEYS].merge(labels,on=KEYS,how='left',validate='one_to_one')
        train=((features.prediction_date<cutoff)&(features.prediction_date>=pd.Timestamp('2019-01-01'))&(aligned.exit21<cutoff)&aligned.y21.notna()).to_numpy()
        pred,bundle=joint.fit(config['spec'],features,aligned,train,valid)
        joblib.dump(bundle,MODELS/f"final_{config['name']}.joblib")
        return pred,np.full(len(pred),np.nan),np.full(len(pred),np.nan)
    pname=config['price_base'];p=price(pname);pold=pieces[pname]
    if kind=='residual':
        feature_rows=features[KEYS].assign(feature_row=np.arange(len(features)))
        mapping=index.merge(feature_rows,on=KEYS,validate='one_to_one').feature_row.to_numpy()
        semantic=train_news.dense_features('semantic','context')
        count=np.load(CACHE/'news_context_metadata.npz')['count']
        xold=np.column_stack([semantic[mapping],pold])
        train=((oof.exit21<cutoff)&oof.y21.notna()&(count[mapping]>0)).to_numpy()
        model=make_pipeline(StandardScaler(),Ridge(alpha=config['alpha']))
        model.fit(xold[train],oof.target_rank.to_numpy()[train]-pold[train])
        x=np.column_stack([semantic[valid],p]);available=count[valid]>0
        score=p.copy();correction=np.clip(model.predict(x[available]),-.5,.5)
        score[available]+=config['correction']*correction
        joblib.dump(model,MODELS/f"final_{config['name']}.joblib")
        return score,p,np.where(available,score-p,np.nan)
    ns=news(config['news_base']);available=np.isfinite(ns)
    weight=config.get('news_weight',.1)
    if kind=='learned_weight':
        oldnews=news_sources[config['news_base']]['rank'].to_numpy()
        train=((oof.exit21<cutoff)&np.isfinite(oldnews)).to_numpy()
        delta=oldnews[train]-pold[train];target=oof.target_rank.to_numpy()[train]-pold[train]
        weight=float(np.clip(np.dot(delta,target)/(np.dot(delta,delta)+10),.05,.30))
    combined=np.where(available,(1-weight)*p+weight*ns,p)
    return combined,p,ns


def active_interval(strategy,benchmark):
    joined=strategy[['date','equity']].merge(benchmark[['date','equity']],on='date',suffixes=('_strategy','_benchmark'))
    sr=joined.equity_strategy.to_numpy()/np.r_[100000.,joined.equity_strategy.to_numpy()[:-1]]-1
    br=joined.equity_benchmark.to_numpy()/np.r_[100000.,joined.equity_benchmark.to_numpy()[:-1]]-1
    lo,hi=block_interval((sr-br)*100,block=21)
    return {'mean_daily_excess_pp':float((sr-br).mean()*100),'daily_excess_ci_low':lo,'daily_excess_ci_high':hi}


def run():
    frozen=OUT/'frozen_shortlist.json';expected=(OUT/'frozen_shortlist.sha256').read_text().strip()
    if digest(frozen)!=expected: raise ValueError('Frozen shortlist changed')
    if (OUT/'confirmation_started.json').exists(): raise RuntimeError('Later confirmation already started; do not silently rerun or retune')
    config=json.loads(frozen.read_text());features=pd.read_parquet(CACHE/'price_features.parquet')
    labels=pd.read_parquet(CACHE/'labels_development.parquet')
    valid=features.prediction_date.between(START,END).to_numpy();final=features.loc[valid,KEYS].reset_index(drop=True)
    scores=[];cache={}
    for item in config['selected']:
        model_config={**item['config'],'name':item['model_name']}
        score,price,news=inference(model_config,features,labels,valid,cache)
        frame=final.assign(score=score,price_component=price,news_component=news,model_name=item['role'])
        scores.append(frame)
    predictions=pd.concat(scores,ignore_index=True)
    predictions.to_parquet(OUT/'confirmation_predictions_unscored.parquet',index=False)
    write_json(OUT/'confirmation_started.json',{'frozen_sha256':expected,'predictions_sha256':digest(OUT/'confirmation_predictions_unscored.parquet'),
        'rows':len(predictions),'outcomes_not_used_for_selection':True})
    event('confirmation','All later forecasts generated; opening confirmation outcomes for fixed evaluation')
    truth=pd.read_parquet(CACHE/'labels_confirmation_DO_NOT_SELECT.parquet')
    joined=predictions.merge(truth,on=KEYS,validate='many_to_one')
    prices=pd.read_parquet(CACHE/'daily_prices.parquet');tickers=sorted(pd.read_csv(ROOT/'CURRENT_COMPANIES.csv').ticker)
    arrays=prepare_arrays(prices,tickers);metrics=[];rankings=[]
    destination=OUT/'confirmation';destination.mkdir(exist_ok=True)
    neutral=final.assign(score=0.)
    baseline={}
    for name,policy,hold in [('equal_monthly_net',Policy(strength=0,every=21),False),('equal_buyhold_net',Policy(strength=0),True)]:
        met,curve=simulate(neutral,arrays,START,END,policy,buy_hold=hold)
        baseline[name]=curve;metrics.append({'role':name,**met});curve.to_parquet(destination/f'{name}.parquet',index=False)
    dates=baseline['equal_monthly_net'].date
    spy=prices.loc[prices.ticker.eq('SPY')].set_index('date').reindex(dates)
    spy_curve=pd.DataFrame({'date':dates.to_numpy(),'equity':100000*spy.close.to_numpy()/spy.open.iloc[0]})
    spy_curve.to_parquet(destination/'spy_gross.parquet',index=False)
    metrics.append({'role':'spy_gross','net_return':float(spy.close.iloc[-1]/spy.open.iloc[0]-1)})
    for item in config['selected']:
        role=item['role'];rows=joined.loc[joined.model_name.eq(role)]
        met,curve=simulate(rows,arrays,START,END,Policy(**item['policy']))
        intervals=active_interval(curve,baseline['equal_monthly_net'])
        spy_intervals=active_interval(curve,spy_curve)
        metrics.append({'role':role,**met,**intervals,
            'excess_equal_monthly_pp':(met['net_return']-(baseline['equal_monthly_net'].equity.iloc[-1]/100000-1))*100,
            'excess_spy_pp':(met['net_return']-(spy.close.iloc[-1]/spy.open.iloc[0]-1))*100,
            **{'vs_spy_'+k:v for k,v in spy_intervals.items()}})
        curve.to_parquet(destination/f'{role}.parquet',index=False)
        if np.isfinite(rows.price_component).all():
            ablation=rows.copy();ablation['score']=rows.price_component
            ab_met,ab_curve=simulate(ablation,arrays,START,END,Policy(**item['policy']))
            metrics.append({'role':role+'_price_ablation',**ab_met});ab_curve.to_parquet(destination/f'{role}_price_ablation.parquet',index=False)
        scored=rows.loc[(rows.exit21<=pd.Timestamp(END))&rows.y21.notna()].rename(columns={'y21':'target_excess_return'})
        d=daily_metrics(scored,'score');lo,hi=block_interval(d['rank'],block=21)
        rankings.append({'role':role,'mean_daily_rank':d['rank'].mean(),'rank_ci_low':lo,'rank_ci_high':hi,'company_days':len(scored)})
    pd.DataFrame(metrics).to_csv(OUT/'confirmation_portfolio_metrics.csv',index=False)
    pd.DataFrame(rankings).to_csv(OUT/'confirmation_rank_metrics.csv',index=False)
    joined.to_parquet(OUT/'confirmation_company_days.parquet',index=False)
    event('confirmation','Completed fixed later confirmation; no reselection',results=metrics)


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['freeze','run']);a=p.parse_args()
    (freeze if a.stage=='freeze' else run)()
