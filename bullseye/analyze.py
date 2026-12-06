"""Descriptive post-test analysis; this module never selects or refits a model."""
import json
import numpy as np
import pandas as pd
from .common import OUT,event,write_json
from .metrics import daily_metrics,block_interval


def analyze():
    comparisons=[];behavior=[]
    for stage in ('validation','test'):
        table=pd.read_csv(OUT/f'{stage}_company_days.csv')
        matched=table.loc[table.news_eligible]
        series={name:daily_metrics(matched,name).set_index('prediction_date')['rank'] for name in
                ['price','news','fusion_equal','fusion_weighted','fusion_neural','fusion_gate','combined']}
        for a,b in [('combined','price'),('combined','news'),('fusion_gate','fusion_equal'),('fusion_neural','fusion_equal')]:
            paired=pd.concat([series[a].rename('a'),series[b].rename('b')],axis=1)
            delta=paired.a-paired.b;lo,hi=block_interval(delta)
            comparisons.append({'stage':stage,'scope':'matched_news','comparison':a+' minus '+b,
                'rank_difference':delta.mean(),'ci_low':lo,'ci_high':hi,'dates':len(paired)})
        for name in ['price','news','combined']:
            valid=table.loc[np.isfinite(table[name])]
            behavior.append({'stage':stage,'model':name,'rows':len(valid),
                'mean_prediction_pp':valid[name].mean()*100,
                'mean_daily_prediction_sd_pp':valid.groupby('prediction_date')[name].std().mean()*100,
                'positive_prediction_fraction':valid[name].gt(0).mean()})
        errors=table.assign(abs_error_pp=(table.combined-table.target_excess_return).abs()*100)
        errors.sort_values('abs_error_pp',ascending=False).head(10).to_csv(OUT/f'{stage}_largest_errors.csv',index=False)
        gates=matched[['prediction_date','news_count','gate_price_weight']].copy()
        gates['coverage_bin']=pd.cut(gates.news_count,[0,1,5,20,np.inf],labels=['1','2-5','6-20','21+'])
        gates.groupby('coverage_bin',observed=True).agg(company_days=('news_count','size'),mean_price_weight=('gate_price_weight','mean')).to_csv(OUT/f'{stage}_gate_diagnostics.csv')
    pd.DataFrame(comparisons).to_csv(OUT/'paired_rank_differences.csv',index=False)
    pd.DataFrame(behavior).to_csv(OUT/'prediction_behavior.csv',index=False)
    event('analysis','Saved paired comparisons, forecast behavior, gate diagnostics, and largest errors without model changes')


if __name__=='__main__': analyze()
