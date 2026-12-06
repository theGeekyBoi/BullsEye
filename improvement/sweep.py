"""Evaluate allocation effects separately; all seen-period sweeps are development."""
import json
from dataclasses import asdict
import numpy as np
import pandas as pd
from .common import ROOT,CACHE,OUT,event,write_json
from .portfolio import Policy,simulate,prepare_arrays

POLICIES=[*[Policy(strength=s,every=n) for s in [.5,1.,2.] for n in [5,21]],
          *[Policy(strength=1.,every=n,risk=r) for n in [5,21] for r in ['trend_half','trend_cash','vol15']]]
FUSION_POLICIES=[Policy(strength=1.,every=21),Policy(strength=2.,every=21),Policy(strength=2.,every=5)]


def annual_returns(daily):
    d=daily.copy();d['year']=d.date.dt.year
    starts=d.equity.shift(1).fillna(100000.)
    return {str(year):float(g.equity.iloc[-1]/starts.loc[g.index[0]]-1) for year,g in d.groupby('year')}


def benchmark_predictions(features):
    return features[['ticker','prediction_date']].assign(score=0.)


def evaluate_model(name,predictions,arrays,benchmarks,folder='price'):
    results=[];curves=OUT/'curves'/folder;curves.mkdir(parents=True,exist_ok=True)
    policies=FUSION_POLICIES if folder=='fusion' else POLICIES
    for number,policy in enumerate(policies):
        trial=f'{name}__p{number:02d}'
        record_path=OUT/'trials'/f'{trial}.json';record_path.parent.mkdir(exist_ok=True)
        if record_path.exists():
            results.append(json.loads(record_path.read_text()));continue
        full,curve=simulate(predictions,arrays,'2020-01-01','2023-12-31',policy)
        target,target_curve=simulate(predictions,arrays,'2022-01-01','2023-12-31',policy)
        yearly=annual_returns(curve);baseline=benchmarks['development_annual_equal']
        gaps=np.array([np.log1p(value)-np.log1p(baseline[year]) for year,value in yearly.items()])
        row={'trial':trial,'model_name':name,'policy_number':number,**asdict(policy),
            **{f'development_{k}':v for k,v in full.items() if k not in asdict(policy)},
            **{f'seen_2022_2023_{k}':v for k,v in target.items() if k not in asdict(policy)},
            'selection_score':float(gaps.mean()-.5*gaps.std()),
            'development_annual_returns':yearly,
            'seen_2022_2023_excess_equal_pp':float((target['net_return']-benchmarks['target_equal']['net_return'])*100),
            'seen_2022_2023_excess_spy_pp':float((target['net_return']-benchmarks['target_spy_return'])*100),
            'confirmation_outcomes_used':False}
        write_json(record_path,row)
        curve.to_parquet(curves/f'{trial}_development.parquet',index=False)
        target_curve.to_parquet(curves/f'{trial}_seen_2022_2023.parquet',index=False)
        results.append(row)
    event('allocation','Completed fully logged allocation comparison',model=name,policies=len(policies),best_seen_return=max(v['seen_2022_2023_net_return'] for v in results))
    return results


def prepare_benchmarks(arrays,features):
    folder=OUT/'benchmarks';folder.mkdir(exist_ok=True)
    preds=benchmark_predictions(features);result={}
    for span,start,end in [('development','2020-01-01','2023-12-31'),('target','2022-01-01','2023-12-31')]:
        for label,policy,hold in [('equal_monthly_net',Policy(strength=0,every=21),False),
            ('equal_weekly_net',Policy(strength=0,every=5),False),('equal_buyhold_net',Policy(strength=0,every=21),True),
            ('equal_buyhold_gross',Policy(strength=0,every=21,cost_bps=0),True),
            ('equal_daily_net',Policy(strength=0,every=1),False)]:
            met,curve=simulate(preds,arrays,start,end,policy,buy_hold=hold)
            curve.to_parquet(folder/f'{span}_{label}.parquet',index=False)
            result[f'{span}_{label}']=met
            if label=='equal_monthly_net':
                if span=='development': result['development_annual_equal']=annual_returns(curve)
                else: result['target_equal']=met
        # Exact previous gross daily-rebalanced reference (close-to-close convention).
        dates=arrays['dates'];first=np.flatnonzero(dates>=pd.Timestamp(start))[1];last=np.flatnonzero(dates<=pd.Timestamp(end))[-1]
        o=arrays['open'][first];c=arrays['close'][first:last+1]
        daily=c/np.vstack([o,c[:-1]])-1
        gross=100000*np.cumprod(1+np.nanmean(daily,axis=1))
        pd.DataFrame({'date':dates[first:last+1],'equity':gross}).to_parquet(folder/f'{span}_original_equal_daily_gross.parquet',index=False)
        result[f'{span}_original_equal_daily_gross_return']=float(gross[-1]/100000-1)
        # SPY gross reference uses a matching first-open entry.
        prices=pd.read_parquet(CACHE/'daily_prices.parquet')
        spy=prices.loc[prices.ticker.eq('SPY')].set_index('date')
        s=spy.reindex(dates[first:last+1])
        result[f'{span}_spy_return']=float(s.close.iloc[-1]/s.open.iloc[0]-1)
        result[f'{span}_spy_net_initial_cost_return']=float(s.close.iloc[-1]/s.open.iloc[0]/1.001-1)
        pd.DataFrame({'date':s.index,'equity':100000*s.close.to_numpy()/s.open.iloc[0]}).to_parquet(folder/f'{span}_spy_gross.parquet',index=False)
    write_json(OUT/'benchmarks.json',result)
    return result


def run(folder='price'):
    prices=pd.read_parquet(CACHE/'daily_prices.parquet')
    features=pd.read_parquet(CACHE/'price_features.parquet',columns=['ticker','prediction_date'])
    tickers=sorted(pd.read_csv(ROOT/'CURRENT_COMPANIES.csv').ticker)
    arrays=prepare_arrays(prices,tickers)
    benchmarks=prepare_benchmarks(arrays,features)
    results=[]
    paths=sorted(CACHE.glob('price_*.parquet')) if folder=='price' else sorted(CACHE.glob('fusion_*.parquet'))
    for path in paths:
        if path.stem in ['price_features','price_oof']: continue
        predictions=pd.read_parquet(path,columns=['ticker','prediction_date','score'])
        name=path.stem.removeprefix('price_').removeprefix('fusion_')
        results.extend(evaluate_model(name,predictions,arrays,benchmarks,folder))
        table=pd.DataFrame(results)
        table['development_annual_returns']=table.development_annual_returns.map(json.dumps)
        table.to_csv(OUT/f'{folder}_portfolio_experiments.csv',index=False)
    event('sweep','Completed current '+folder+' portfolio candidates',trials=len(results),all_results_development=True)


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--folder',default='price',choices=['price','fusion']);a=p.parse_args();run(a.folder)
