"""Longer, as-of-only features; development and confirmation labels separated."""
import numpy as np
import pandas as pd
import joblib
from .common import ROOT,CACHE,OUT,event,write_json,digest


def prepare():
    source=ROOT/'data_local/replay_source_2016_2026.csv'
    current=pd.read_csv(source,parse_dates=['Date']).rename(columns={'Date':'date','Open':'open','High':'high','Low':'low','Close':'close','Volume':'volume'})
    ratio=current['Adj Close']/current.close
    for field in ['open','high','low','close']: current[field]*=ratio
    old=pd.read_csv(ROOT/'data_local/price_study_early.csv',parse_dates=['date']).rename(columns=str.lower)
    merged=old.merge(current,on=['ticker','date'],suffixes=('_old','_new'))
    scale=(merged.close_new/merged.close_old).groupby(merged.ticker).median()
    spread=(merged.close_new/merged.close_old/merged.ticker.map(scale)-1).abs().max()
    if spread>.002: raise ValueError('Earlier/current price adjustment overlap is inconsistent')
    old=old.loc[old.date<current.date.min()].copy()
    for field in ['open','high','low','close']: old[field]*=old.ticker.map(scale)
    fields=['ticker','date','open','high','low','close','volume']
    prices=pd.concat([old[fields],current[fields]],ignore_index=True).sort_values(['date','ticker'])
    if prices.duplicated(['ticker','date']).any(): raise ValueError('Duplicate daily bar')
    tickers=pd.read_csv(ROOT/'CURRENT_COMPANIES.csv').set_index('ticker').sector.to_dict()
    sessions=pd.DatetimeIndex(sorted(prices.loc[prices.ticker.eq('SPY'),'date'].unique()))
    spy=prices.loc[prices.ticker.eq('SPY')].set_index('date').reindex(sessions)
    cl=prices.pivot(index='date',columns='ticker',values='close').reindex(sessions)
    op=prices.pivot(index='date',columns='ticker',values='open').reindex(sessions)
    marketret=np.log(spy.close).diff()
    rows=[];labels=[]
    for ticker,sector in tickers.items():
        d=prices.loc[prices.ticker.eq(ticker)].set_index('date').reindex(sessions)
        c=d.close;o=d.open;r=np.log(c).diff();f={}
        for h in [1,5,10,21,63,126,252]:
            f[f'return_{h}']=np.log(c/c.shift(h));f[f'relative_{h}']=f[f'return_{h}']-np.log(spy.close/spy.close.shift(h))
        f['momentum_252_21']=np.log(c.shift(21)/c.shift(252))-np.log(spy.close.shift(21)/spy.close.shift(252))
        for h in [10,21,63]: f[f'volatility_{h}']=r.rolling(h,min_periods=max(5,h//2)).std(ddof=0)
        for h in [21,63,252]:
            f[f'drawdown_{h}']=c/c.rolling(h,min_periods=15).max()-1
        for h in [21,63,200]: f[f'price_vs_ma_{h}']=c/c.rolling(h,min_periods=15).mean()-1
        f['intraday']=c/o-1;f['intraday_5']=(c/o-1).rolling(5).mean()
        f['overnight_5']=(o/c.shift()-1).rolling(5).mean()
        f['range_14']=np.log(d.high/d.low).rolling(14).mean()
        up=r.clip(lower=0).rolling(14).mean();down=(-r.clip(upper=0)).rolling(14).mean()
        f['rsi_14']=up/(up+down).clip(lower=1e-6)
        f['volume_surprise']=np.log1p(d.volume)-np.log1p(d.volume.rolling(21,min_periods=5).median())
        beta=r.rolling(126,min_periods=40).cov(marketret)/marketret.rolling(126,min_periods=40).var().clip(lower=1e-7)
        f['beta_126']=beta;f['residual_momentum_63']=f['return_63']-beta*np.log(spy.close/spy.close.shift(63))
        for h in [5,21,63]: f[f'spy_return_{h}']=np.log(spy.close/spy.close.shift(h))
        f['spy_volatility_21']=marketret.rolling(21).std(ddof=0)
        f['spy_vs_ma200']=spy.close/spy.close.rolling(200,min_periods=50).mean()-1
        others=[t for t,s in tickers.items() if s==sector and t!=ticker]
        peer=np.log(cl[others]).diff().mean(axis=1) if others else pd.Series(0.,index=sessions)
        f['sector_relative_21']=(r-peer).rolling(21).sum()
        for name in sorted(set(tickers.values())): f['sector_'+name]=float(name==sector)
        valid=(np.isfinite(d[['open','high','low','close','volume']]).all(axis=1)&d.close.gt(0)).rolling(30).sum().eq(30)
        valid &= sessions>='2010-01-01'
        feature=pd.DataFrame(f,index=sessions).loc[valid].rename_axis('prediction_date').reset_index()
        feature['ticker']=ticker;feature['sector']=sector;rows.append(feature)
        target=pd.DataFrame({'prediction_date':sessions,'ticker':ticker})
        for h in [5,21,63]:
            stock=c.shift(-h)/o.shift(-1)-1;benchmark=spy.close.shift(-h)/spy.open.shift(-1)-1
            target[f'y{h}']=stock.to_numpy()-benchmark.to_numpy()
            target[f'exit{h}']=pd.Series(sessions).shift(-h)
        labels.append(target)
    features=pd.concat(rows,ignore_index=True).sort_values(['prediction_date','ticker']).reset_index(drop=True)
    for name in ['relative_5','relative_21','relative_63','momentum_252_21','volatility_21','residual_momentum_63']:
        features['rank_'+name]=features.groupby('prediction_date')[name].rank(pct=True).fillna(.5)-.5
    names=[c for c in features if c not in ['ticker','prediction_date','sector']]
    features[names]=features[names].replace([np.inf,-np.inf],np.nan).fillna(0).clip(-20,20)
    labels=pd.concat(labels,ignore_index=True).merge(features[['ticker','prediction_date']],on=['ticker','prediction_date'],validate='one_to_one')
    development=labels.loc[labels.prediction_date<'2024-01-01']
    confirmation=labels.loc[labels.prediction_date.between('2024-01-01','2025-12-31')]
    development.to_parquet(CACHE/'labels_development.parquet',index=False)
    confirmation.to_parquet(CACHE/'labels_confirmation_DO_NOT_SELECT.parquet',index=False)
    features.to_parquet(CACHE/'price_features.parquet',index=False)
    prices.to_parquet(CACHE/'daily_prices.parquet',index=False)
    write_json(OUT/'price_data_manifest.json',{'source_sha256':digest(source),
        'early_source_sha256':digest(ROOT/'data_local/price_study_early.csv'),
        'feature_count':len(names),'feature_names':names,'feature_rows':len(features),
        'overlap_scale_max_discrepancy':float(spread),'features_sha256':digest(CACHE/'price_features.parquet'),
        'development_label_rows':len(development),'confirmation_label_rows':len(confirmation),
        'confirmation_policy':'2024-2025 outcomes saved separately and not used by development code',
        'news_asof_coverage_pending':True})
    event('prices','Prepared longer historical features and isolated later confirmation outcomes',features=len(names),rows=len(features))


if __name__=='__main__': prepare()
