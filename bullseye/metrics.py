"""Daily metrics and paired moving-block intervals for overlapping outcomes."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from evaluation import evaluate_predictions
from .common import SEED


def daily_metrics(frame, prediction):
    rows=[]
    for date,day in frame.groupby('prediction_date',sort=True):
        day=day.loc[np.isfinite(day[prediction])]
        if day.empty: continue
        p=day[prediction].to_numpy(); y=day.target_excess_return.to_numpy()
        rank=float(np.corrcoef(rankdata(p),rankdata(y))[0,1]) if len(day)>1 and np.ptp(p)>0 and np.ptp(y)>0 else np.nan
        spread=np.nan
        if len(day)>=20 and np.ptp(p)>0:
            # Tied predictions share the same realized mean, independent of ticker sort.
            ordered=day.assign(tie_y=day.groupby(prediction).target_excess_return.transform('mean')).sort_values(prediction,ascending=False)
            middle=(len(day)-10)//2
            spread=(ordered.tie_y.iloc[:5].mean()-ordered.tie_y.iloc[middle:middle+10].mean())*100
        rows.append({'prediction_date':date,'companies':len(day),'rank':rank,
                     'mae_pp':float(np.abs(p-y).mean()*100),'sign_accuracy':float(((p>0)==(y>0)).mean()),
                     'top5_minus_middle10_pp':spread})
    return pd.DataFrame(rows)


def block_interval(values, repetitions=2000, block=10):
    values=np.asarray(values,dtype=float)
    if len(values)==0 or not np.isfinite(values).any(): return [None,None]
    rng=np.random.default_rng(SEED); samples=[]; n=len(values)
    for _ in range(repetitions):
        starts=rng.integers(0,n,size=int(np.ceil(n/block)))
        idx=((starts[:,None]+np.arange(block))%n).ravel()[:n]
        selected=values[idx]
        if np.isfinite(selected).any(): samples.append(np.nanmean(selected))
    return np.quantile(samples,[.025,.975]).tolist()


def summary(frame,prediction,intervals=False):
    metrics=evaluate_predictions(frame.reset_index(drop=True),frame.target_excess_return,frame[prediction])
    daily=daily_metrics(frame,prediction)
    metrics['top5_minus_middle10_pp']=float(daily.top5_minus_middle10_pp.mean()) if len(daily) else np.nan
    metrics['median_companies_per_day']=float(daily.companies.median()) if len(daily) else 0
    if intervals:
        metrics['rank_ci_low'],metrics['rank_ci_high']=block_interval(daily['rank'])
        metrics['spread_ci_low'],metrics['spread_ci_high']=block_interval(daily.top5_minus_middle10_pp)
    return metrics
