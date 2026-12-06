"""Validation-only trade configuration selection and frozen real-data replays."""
from dataclasses import asdict
import argparse
import json
import numpy as np
import pandas as pd
from simulator.bullseye_sim import SimConfig,run_simulation
from .common import ROOT,OUT,CACHE,KEYS,event,digest,write_json


def load_prices():
    source=ROOT/'data_local/daily_prices_replay.csv'
    p=pd.read_csv(source)
    expected=json.loads(source.with_suffix('.manifest.json').read_text())['output_sha256']
    if digest(source)!=expected: raise ValueError('Daily price snapshot changed')
    prices=p[['date','ticker','adjusted_open','adjusted_close']].rename(columns={'adjusted_open':'open','adjusted_close':'close'})
    if prices.duplicated(['date','ticker']).any() or not np.isfinite(prices[['open','close']]).all().all():
        raise ValueError('Invalid simulator daily prices')
    return prices


def replay(table,prices,cfg,model,stage,save=True):
    finite=np.isfinite(table[model])
    preds=table.loc[finite,KEYS+[model]].rename(columns={'prediction_date':'date',model:'pred_diff_pp'})
    preds['pred_diff_pp']*=100 # exactly one conversion from decimal returns
    start='2021-01-01' if stage=='validation' else '2022-01-01'
    end='2021-12-31' if stage=='validation' else '2023-12-31'
    result=run_simulation(preds,prices,cfg,start=start,end=end)
    if (result.daily.cash < -1e-6).any() or (not result.holdings.empty and (result.holdings.shares<0).any()):
        raise ValueError('Long-only invariant violated')
    sessions=pd.Index(sorted(prices.date.unique()))
    if not result.trades.empty:
        idx=sessions.get_indexer(result.trades.signal_date.dt.strftime('%Y-%m-%d'))
        actual=result.trades.trade_date.dt.strftime('%Y-%m-%d').to_numpy()
        if not np.array_equal(sessions[idx+1].to_numpy(),actual): raise ValueError('Trade did not use next-session open')
    if save:
        folder=OUT/'portfolio'/stage/model;folder.mkdir(parents=True,exist_ok=True)
        for name in ('trades','daily','holdings','log','periods'):
            getattr(result,name).to_csv(folder/f'{name}.csv',index=False)
        pd.DataFrame(result.benchmarks).rename_axis('date').to_csv(folder/'benchmarks.csv')
        write_json(folder/'metrics.json',result.metrics)
    return result


def freeze():
    if (OUT/'frozen_config.json').exists(): raise RuntimeError('Configuration already frozen')
    table=pd.read_csv(OUT/'validation_company_days.csv')
    prices=load_prices();trials=[]
    for threshold in (0.,.1,.25,.5):
        cfg=SimConfig(neutral_threshold_pp=threshold,max_buy_names=10)
        result=replay(table,prices,cfg,'combined','validation',save=False)
        trials.append({'neutral_threshold_pp':threshold,**result.metrics})
    selected=max(trials,key=lambda x: x['sharpe'] if np.isfinite(x['sharpe']) else -np.inf)
    cfg=SimConfig(neutral_threshold_pp=selected['neutral_threshold_pp'],max_buy_names=10)
    pd.DataFrame(trials).to_csv(OUT/'portfolio_validation_trials.csv',index=False)
    config=json.loads((OUT/'selected_models.json').read_text())
    config['portfolio']=asdict(cfg)
    config['portfolio_selection']='2021 combined strategy net Sharpe, thresholds 0/0.1/0.25/0.5 pp; identical frozen config for model comparisons'
    config['daily_prices_sha256']=digest(ROOT/'data_local/daily_prices_replay.csv')
    config['source_code_sha256']={str(p.relative_to(ROOT)):digest(p) for p in (ROOT/'bullseye').glob('*.py')}
    from datetime import datetime,timezone
    config['frozen_utc']=datetime.now(timezone.utc).isoformat()
    write_json(OUT/'frozen_config.json',config)
    (OUT/'frozen_config.sha256').write_text(digest(OUT/'frozen_config.json')+'\n')
    metrics=[]
    for model in ('zero','trend','price','combined'):
        result=replay(table,prices,cfg,model,'validation')
        metrics.append({'model':model,**result.metrics})
    pd.DataFrame(metrics).to_csv(OUT/'portfolio_validation_metrics.csv',index=False)
    event('freeze','Locked models, fusion weights, and portfolio settings before final testing',config_sha256=digest(OUT/'frozen_config.json'),threshold_pp=cfg.neutral_threshold_pp)


def test():
    frozen=OUT/'frozen_config.json'
    if digest(frozen)!=(OUT/'frozen_config.sha256').read_text().strip(): raise ValueError('Frozen settings changed')
    config=json.loads(frozen.read_text());cfg=SimConfig(**config['portfolio'])
    if digest(ROOT/'data_local/daily_prices_replay.csv')!=config['daily_prices_sha256']: raise ValueError('Daily prices changed')
    table=pd.read_csv(OUT/'test_company_days.csv');prices=load_prices();metrics=[];costs=[]
    for model in ('zero','trend','price','combined'):
        result=replay(table,prices,cfg,model,'test')
        metrics.append({'model':model,**result.metrics})
        for cost in (0.,10.,20.):
            sensitivity=SimConfig(**{**asdict(cfg),'commission_bps':cost/2,'slippage_bps':cost/2})
            r=replay(table,prices,sensitivity,model,'test',save=False)
            costs.append({'model':model,'one_side_cost_bps':cost,**r.metrics})
    pd.DataFrame(metrics).to_csv(OUT/'portfolio_test_metrics.csv',index=False)
    pd.DataFrame(costs).to_csv(OUT/'portfolio_test_cost_sensitivity.csv',index=False)
    event('portfolio','Completed real final-test portfolio replays and cost sensitivity; all invariants passed')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['freeze','test']);a=p.parse_args()
    (freeze if a.stage=='freeze' else test)()
