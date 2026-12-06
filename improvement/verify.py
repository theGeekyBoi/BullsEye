"""Reproduce saved replays from shipped sources and check frozen-model inference."""
import json
import joblib
import numpy as np
import pandas as pd
from .common import ROOT,CACHE,OUT,event,write_json,digest
from .portfolio import Policy,prepare_arrays,simulate
from .train_news import dense_features
from .fusion import percentile


def verify():
    frozen=OUT/'frozen_shortlist.json'
    assert digest(frozen)==(OUT/'frozen_shortlist.sha256').read_text().strip()
    config=json.loads(frozen.read_text())
    started=json.loads((OUT/'confirmation_started.json').read_text())
    assert started['frozen_sha256']==digest(frozen)
    assert started['predictions_sha256']==digest(OUT/'confirmation_predictions_unscored.parquet')
    source=ROOT/'data/reproducibility/improvement/replay_source_2016_2026.csv.gz'
    p=pd.read_csv(source,parse_dates=['Date'])
    factor=p['Adj Close']/p.Close
    prices=pd.DataFrame({'date':p.Date,'ticker':p.ticker,'open':p.Open*factor,'close':p.Close*factor})
    arrays=prepare_arrays(prices,sorted(pd.read_csv(ROOT/'CURRENT_COMPANIES.csv').ticker))
    confirmed=pd.read_parquet(OUT/'confirmation_predictions_unscored.parquet')
    metrics=pd.read_csv(OUT/'confirmation_portfolio_metrics.csv').set_index('role')
    records=[]
    for item in config['selected']:
        name=item['model_name'];role=item['role'];policy=Policy(**item['policy'])
        prediction=pd.read_parquet(OUT/'all_fusion_forecasts.parquet',filters=[('model_name','=',name)])
        met,curve=simulate(prediction,arrays,'2022-01-01','2023-12-31',policy)
        np.testing.assert_allclose(met['net_return'],item['seen_2022_2023_return'],atol=1e-10)
        later=confirmed.loc[confirmed.model_name.eq(role)]
        fresh,freshcurve=simulate(later,arrays,config['confirmation_start'],config['confirmation_end'],policy)
        np.testing.assert_allclose(fresh['net_return'],metrics.loc[role,'net_return'],atol=1e-10)
        assert curve.cash.min()>=-1e-6 and freshcurve.cash.min()>=-1e-6
        assert not prediction.duplicated(['ticker','prediction_date']).any()
        assert not later.duplicated(['ticker','prediction_date']).any()
        records.append({'role':role,'seen_return_reproduced':True,'later_return_reproduced':True,'nonnegative_cash':True})
    inference_checks=[]
    if (CACHE/'price_features.parquet').exists():
        features=pd.read_parquet(CACHE/'price_features.parquet');valid=features.prediction_date.between(config['confirmation_start'],config['confirmation_end']).to_numpy()
        keys=features.loc[valid,['ticker','prediction_date']].reset_index(drop=True)
        counts=np.load(CACHE/'news_context_metadata.npz')['count'][valid]
        for item in config['selected']:
            role=item['role'];selected=item['config'];field='relative_63' if selected['price_base']=='momentum63' else 'relative_126'
            price=percentile(keys.assign(score=features.loc[valid,field].to_numpy())).to_numpy()
            ok=counts>0
            if selected['kind']=='fixed_rank':
                bundle=joblib.load(ROOT/'artifacts/improvement'/f"final_{selected['news_base']}.joblib")
                x=dense_features('sentiment','context')[valid]
                pred=bundle['model'].predict(x);pred[~ok]=np.nan
                nrank=percentile(keys.assign(score=pred)).to_numpy()
                score=np.where(ok,(1-selected['news_weight'])*price+selected['news_weight']*nrank,price)
            else:
                model=joblib.load(ROOT/'artifacts/improvement'/f"final_{item['model_name']}.joblib")
                x=np.column_stack([dense_features('semantic','context')[valid],price])
                score=price.copy();score[ok]+=selected['correction']*np.clip(model.predict(x[ok]),-.5,.5)
            expected=confirmed.loc[confirmed.model_name.eq(role),'score'].to_numpy()
            np.testing.assert_allclose(score,expected,atol=1e-10)
            inference_checks.append({'role':role,'saved_artifact_reproduces_confirmation_score':True})
    write_json(OUT/'verification.json',{'frozen_config_and_prediction_hashes':True,'replay_checks':records,
        'inference_checks':inference_checks,'source':'shipped frozen price archive and all-attempt forecast files',
        'confirmation_was_not_reselected':True})
    event('verify','Reproduced finalist returns and checked frozen hashes; original study remains separate',
          saved_model_inference_checks=len(inference_checks))


if __name__=='__main__': verify()
