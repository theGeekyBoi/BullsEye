"""Post-selection evidence: time-block intervals, contribution, and placebo checks."""
import json
import numpy as np
import pandas as pd
from .common import ROOT,CACHE,OUT,event,write_json
from .portfolio import Policy,prepare_arrays,simulate
from .fusion import sources
from .confirm import active_interval
from .metrics import daily_metrics
from bullseye.metrics import block_interval


def run():
    frozen=json.loads((OUT/'frozen_shortlist.json').read_text())
    index,pieces,_=sources();prices=pd.read_parquet(CACHE/'daily_prices.parquet')
    tickers=sorted(pd.read_csv(ROOT/'CURRENT_COMPANIES.csv').ticker);arrays=prepare_arrays(prices,tickers)
    labels=pd.read_parquet(CACHE/'labels_development.parquet')
    evidence=[];placebos=[];contributions=[]
    targetbench=pd.read_parquet(OUT/'benchmarks/target_equal_monthly_net.parquet')
    targetspy=pd.read_parquet(OUT/'benchmarks/target_spy_gross.parquet')
    for item in frozen['selected']:
        name=item['model_name'];role=item['role'];policy=Policy(**item['policy'])
        predictions=pd.read_parquet(CACHE/f'fusion_{name}.parquet')
        met,curve=simulate(predictions,arrays,'2022-01-01','2023-12-31',policy)
        own=predictions.merge(labels,on=['ticker','prediction_date'],validate='one_to_one')
        selected=own.loc[own.prediction_date.between('2022-01-01','2023-12-31')&(own.exit21<=pd.Timestamp('2023-12-31'))].rename(columns={'y21':'target_excess_return'})
        day=daily_metrics(selected,'score');lo,hi=block_interval(day['rank'],block=21)
        evidence.append({'role':role,'population':'seen_2022_2023','rank':day['rank'].mean(),'rank_ci_low':lo,'rank_ci_high':hi,
            **active_interval(curve,targetbench),**{'vs_spy_'+k:v for k,v in active_interval(curve,targetspy).items()}})
        pname=item['config'].get('price_base')
        if pname:
            p=pieces[pname];base=index.assign(score=p)
            base_met,base_curve=simulate(base,arrays,'2022-01-01','2023-12-31',policy)
            base_curve.to_parquet(OUT/'curves'/f'{role}_seen_price_ablation.parquet',index=False)
            contributions.append({'role':role,'period':'seen_2022_2023','fusion_return':met['net_return'],'price_ablation_return':base_met['net_return'],
                'news_increment_pp':(met['net_return']-base_met['net_return'])*100})
            # Shuffle only the news-derived correction within each prediction date.
            corrected=predictions[['ticker','prediction_date','score']].copy()
            delta=corrected.score.to_numpy()-p
            groups=corrected.groupby('prediction_date').indices
            for seed in range(20):
                rng=np.random.default_rng(5424+seed);fake=delta.copy()
                for idx in groups.values(): fake[idx]=rng.permutation(fake[idx])
                placebo=index.assign(score=p+fake)
                fake_met,_=simulate(placebo,arrays,'2022-01-01','2023-12-31',policy)
                placebos.append({'role':role,'seed':seed,'net_return':fake_met['net_return'],'observed_fusion_return':met['net_return'],
                    'definition':'within-date shuffled news-derived correction; exploratory, not a causal test'})
    confirmation=pd.read_csv(OUT/'confirmation_portfolio_metrics.csv')
    for role in confirmation.role:
        if role.endswith('_price_ablation'):
            primary=role.removesuffix('_price_ablation')
            fusion=confirmation.loc[confirmation.role.eq(primary)].iloc[0]
            ablation=confirmation.loc[confirmation.role.eq(role)].iloc[0]
            contributions.append({'role':primary,'period':'later_confirmation','fusion_return':fusion.net_return,'price_ablation_return':ablation.net_return,
                'news_increment_pp':(fusion.net_return-ablation.net_return)*100})
    pd.DataFrame(evidence).to_csv(OUT/'selected_seen_uncertainty.csv',index=False)
    pd.DataFrame(placebos).to_csv(OUT/'news_correction_placebos.csv',index=False)
    pd.DataFrame(contributions).to_csv(OUT/'news_incremental_contribution.csv',index=False)
    if placebos:
        write_json(OUT/'placebo_summary.json',pd.DataFrame(placebos).groupby('role').apply(
            lambda x:pd.Series({'fraction_shuffled_at_least_observed':float((x.net_return>=x.observed_fusion_return).mean()),
                'permutation_count':len(x),'median_shuffled_return':float(x.net_return.median())}),include_groups=False).to_dict('index'))
    event('diagnostics','Saved uncertainty, news-ablation, and shuffled-correction controls; no selection changes')


if __name__=='__main__': run()
