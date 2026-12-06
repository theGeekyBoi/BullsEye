"""Cost-matched long-only rank tilts with next-open execution and no leverage."""
from dataclasses import dataclass,asdict
import numpy as np
import pandas as pd
from scipy.stats import rankdata


@dataclass(frozen=True)
class Policy:
    strength:float=1.
    every:int=21
    cap:float=.10
    risk:str='none'
    cost_bps:float=10.


def weights(scores,active,strength,cap):
    active=np.asarray(active,dtype=bool)
    output=np.zeros(len(scores));n=int(active.sum())
    if n==0: return output
    values=np.nan_to_num(np.asarray(scores)[active],nan=0.)
    ranks=(rankdata(values)-.5)/n-.5
    unbounded=np.exp(4*strength*ranks)
    w=unbounded/unbounded.sum()
    # Water filling keeps fully invested weights without exceeding a feasible cap.
    cap=max(cap,1/n)
    fixed=np.zeros(n,dtype=bool)
    for _ in range(n):
        over=(w>cap+1e-12)&~fixed
        if not over.any(): break
        w[over]=cap;fixed|=over
        free=~fixed;remaining=1-w[fixed].sum()
        if free.any(): w[free]=remaining*unbounded[free]/unbounded[free].sum()
    output[active]=w
    return output


def prepare_arrays(prices,tickers):
    dates=pd.DatetimeIndex(sorted(prices.date.unique()))
    op=prices.pivot(index='date',columns='ticker',values='open').reindex(index=dates,columns=tickers).to_numpy()
    cl=prices.pivot(index='date',columns='ticker',values='close').reindex(index=dates,columns=tickers).to_numpy()
    spy=prices.loc[prices.ticker.eq('SPY')].set_index('date').close.reindex(dates)
    ma=spy.rolling(200,min_periods=100).mean().to_numpy()
    vol=np.log(spy).diff().rolling(21).std().to_numpy()*np.sqrt(252)
    return {'dates':dates,'open':op,'close':cl,'spy':spy.to_numpy(),'ma':ma,'vol':vol,'tickers':tickers}


def simulate(predictions,arrays,start,end,policy=Policy(),buy_hold=False):
    dates=arrays['dates'];tickers=arrays['tickers']
    idx=np.flatnonzero((dates>=pd.Timestamp(start))&(dates<=pd.Timestamp(end)))
    pivot=predictions.pivot(index='prediction_date',columns='ticker',values='score').reindex(index=dates,columns=tickers)
    scores=pivot.to_numpy();available=pivot.notna().any(axis=1).to_numpy()
    signal=next((i for i in idx if available[i]),None)
    if signal is None or signal+1>idx[-1]: raise ValueError('No usable signal in requested replay')
    first=signal+1;last=idx[-1]
    schedule=set(range(first,last+1,policy.every)) if not buy_hold else {first}
    shares=np.zeros(len(tickers));cash=100000.;cost_total=0.;trade_count=0;traded=0.;rows=[]
    O=arrays['open'];C=arrays['close'];rate=policy.cost_bps/10000
    previous=np.zeros(len(tickers))
    for i in range(first,last+1):
        fallback=np.where(previous>0,previous,np.nan_to_num(O[i],nan=0.))
        close=np.where(np.isfinite(C[i]),C[i],fallback)
        opening=np.where(np.isfinite(O[i]),O[i],previous)
        equity=cash+np.dot(shares,opening)
        if i in schedule and available[i-1]:
            active=np.isfinite(O[i])&(O[i]>0)&np.isfinite(scores[i-1])
            target=weights(scores[i-1],active,policy.strength,policy.cap)
            exposure=1.
            below=arrays['spy'][i-1]<arrays['ma'][i-1]
            if policy.risk=='trend_half' and below: exposure=.5
            elif policy.risk=='trend_cash' and below: exposure=0.
            elif policy.risk=='vol15': exposure=min(1.,.15/max(arrays['vol'][i-1],.01))
            target*=exposure
            desired=np.divide(equity*target,opening,out=np.zeros_like(shares),where=opening>0)
            delta=desired-shares
            sell=np.maximum(-delta,0);notional=sell*opening
            cash+=notional.sum()*(1-rate);shares-=sell
            cost_total+=notional.sum()*rate;traded+=notional.sum();trade_count+=int((sell>1e-8).sum())
            buy=np.maximum(delta,0);wanted=(buy*opening).sum()*(1+rate)
            if wanted>0: buy*=min(1.,max(cash,0)/wanted)
            notional=buy*opening;shares+=buy;cash-=notional.sum()*(1+rate)
            cost_total+=notional.sum()*rate;traded+=notional.sum();trade_count+=int((buy>1e-8).sum())
        assert cash>=-1e-6 and shares.min()>=-1e-8
        equity=cash+np.dot(shares,close)
        rows.append((dates[i],equity,cash,(shares>1e-8).sum()))
        previous=close
    daily=pd.DataFrame(rows,columns=['date','equity','cash','positions'])
    returns=daily.equity.to_numpy()/np.r_[100000.,daily.equity.to_numpy()[:-1]]-1
    total=daily.equity.iloc[-1]/100000-1
    curve=np.r_[100000.,daily.equity.to_numpy()]
    drawdown=(curve/np.maximum.accumulate(curve)-1).min()
    sd=returns.std(ddof=1)
    metrics={'net_return':float(total),'annualized_return':float((1+total)**(252/len(daily))-1),
        'sharpe':float(returns.mean()/sd*np.sqrt(252)) if sd>0 else np.nan,
        'max_drawdown':float(drawdown),'total_costs':float(cost_total),'trades':trade_count,
        'turnover':float(traded/daily.equity.mean()),'sessions':len(daily),'mean_cash_fraction':float((daily.cash/daily.equity).mean()),
        **asdict(policy)}
    return metrics,daily
