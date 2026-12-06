"""Same date-level measures with array operations for larger experiment grids."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata


def daily_metrics(frame,prediction):
    frame=frame.loc[np.isfinite(frame[prediction])&np.isfinite(frame.target_excess_return)]
    p=frame[prediction].to_numpy();y=frame.target_excess_return.to_numpy();rows=[]
    for date,index in frame.groupby('prediction_date',sort=True).indices.items():
        pred=p[index];actual=y[index];n=len(index);rank=np.nan;spread=np.nan
        if n>1 and np.ptp(pred)>0 and np.ptp(actual)>0:
            rank=float(np.corrcoef(rankdata(pred),rankdata(actual))[0,1])
        if n>=20 and np.ptp(pred)>0:
            _,inverse=np.unique(pred,return_inverse=True)
            tied=(np.bincount(inverse,weights=actual)/np.bincount(inverse))[inverse]
            ordered=tied[np.argsort(-pred,kind='stable')];middle=(n-10)//2
            spread=float((ordered[:5].mean()-ordered[middle:middle+10].mean())*100)
        rows.append({'prediction_date':date,'companies':n,'rank':rank,'mae_pp':float(np.abs(pred-actual).mean()*100),
                     'sign_accuracy':float(((pred>0)==(actual>0)).mean()),'top5_minus_middle10_pp':spread})
    return pd.DataFrame(rows)
