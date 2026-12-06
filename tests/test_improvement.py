import numpy as np
import pandas as pd
from improvement.portfolio import weights,simulate,prepare_arrays,Policy


def test_rank_weights_no_shorts_cap_and_constant_scores():
    w=weights(np.arange(50),np.ones(50,dtype=bool),2.,.05)
    assert np.isclose(w.sum(),1.) and w.min()>=0 and w.max()<=.050000001
    np.testing.assert_allclose(weights(np.ones(50),np.ones(50,dtype=bool),2.,.1),np.full(50,.02))


def test_simulation_uses_next_open_and_costs():
    dates=pd.date_range('2021-01-01',periods=4)
    prices=pd.DataFrame([{'date':d,'ticker':t,'open':10.,'close':10.} for d in dates for t in ['A','B','SPY']])
    arrays=prepare_arrays(prices,['A','B'])
    predictions=pd.DataFrame({'prediction_date':[dates[0]]*2,'ticker':['A','B'],'score':[1.,2.]})
    met,daily=simulate(predictions,arrays,dates[0],dates[-1],Policy(strength=0,every=21,cost_bps=10))
    assert daily.date.iloc[0]==dates[1]
    assert np.isclose(met['net_return'],1/1.001-1)
    assert daily.cash.min()>=-1e-6 and met['total_costs']>0


def test_equal_buy_hold_is_unchanged_when_rank_changes():
    dates=pd.date_range('2021-01-01',periods=5)
    prices=pd.DataFrame([{'date':d,'ticker':t,'open':10.,'close':10.} for d in dates for t in ['A','B','SPY']])
    arrays=prepare_arrays(prices,['A','B'])
    preds=pd.DataFrame([{'prediction_date':d,'ticker':t,'score':(-1)**i} for i,d in enumerate(dates) for t in ['A','B']])
    met,daily=simulate(preds,arrays,dates[0],dates[-1],Policy(strength=0,every=1,cost_bps=0),buy_hold=True)
    assert met['trades']==2 and met['net_return']==0


def test_fast_statistics_match_existing_tie_and_missing_rules():
    from improvement.metrics import daily_metrics
    from bullseye.metrics import daily_metrics as reference
    rng=np.random.default_rng(42)
    f=pd.DataFrame({'prediction_date':np.repeat(['2021-01-04','2021-01-05'],50),
                    'target_excess_return':rng.normal(size=100)/100,'score':rng.integers(0,4,size=100).astype(float)})
    f.loc[3,'score']=np.nan
    a=daily_metrics(f,'score');b=reference(f,'score')
    np.testing.assert_allclose(a['rank'],b['rank'],atol=1e-12)
    np.testing.assert_allclose(a.top5_minus_middle10_pp,b.top5_minus_middle10_pp,atol=1e-12)


def test_order_eligibility_does_not_peek_at_same_day_closing_quote():
    dates=pd.date_range('2021-01-01',periods=3)
    prices=pd.DataFrame([{'date':d,'ticker':t,'open':10.,'close':10.} for d in dates for t in ['A','B','SPY']])
    prices.loc[(prices.date==dates[1])&(prices.ticker=='A'),'close']=np.nan
    preds=pd.DataFrame({'prediction_date':[dates[0]]*2,'ticker':['A','B'],'score':[1.,2.]})
    met,daily=simulate(preds,prepare_arrays(prices,['A','B']),dates[0],dates[-1],Policy(strength=0,cost_bps=0))
    assert met['trades']==2 and np.isclose(met['net_return'],0.)


def test_unlisted_company_does_not_poison_portfolio_valuation():
    dates=pd.date_range('2021-01-01',periods=4)
    prices=pd.DataFrame([{'date':d,'ticker':t,'open':10.,'close':10.} for d in dates for t in ['A','B','SPY']])
    prices.loc[(prices.date<dates[2])&(prices.ticker=='B'),['open','close']]=np.nan
    preds=pd.DataFrame({'prediction_date':[dates[0]]*2,'ticker':['A','B'],'score':[1.,np.nan]})
    met,daily=simulate(preds,prepare_arrays(prices,['A','B']),dates[0],dates[-1],Policy(strength=0,cost_bps=0))
    assert np.isfinite(daily.equity).all() and np.isclose(met['net_return'],0.)
