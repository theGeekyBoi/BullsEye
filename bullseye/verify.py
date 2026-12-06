"""Recheck saved outputs and inference without refitting or selecting models."""
import json
import joblib
import numpy as np
import pandas as pd
from .common import ROOT,CACHE,OUT,MODELS,KEYS,event,write_json,digest
from .metrics import summary
from .train import inputs,split,news_predict,blend
from .learned_fusion import predict_fusion


def verify():
    checks={}
    oof=pd.read_csv(OUT/'fusion_training_oof.csv')
    assert (oof.price_training_max_exit<oof.fold_start).all()
    assert (oof.news_training_max_exit<oof.fold_start).all()
    assert not oof.duplicated(KEYS).any()
    checks['purged_oof_training']=True
    for stage in ['validation','test']:
        path=OUT/f'{stage}_company_days.csv'
        if not path.exists(): continue
        table=pd.read_csv(path)
        assert not table.duplicated(KEYS).any()
        assert np.isfinite(table[['price','combined','target_excess_return']]).all().all()
        assert table.loc[~table.news_eligible,'news'].isna().all()
        np.testing.assert_allclose(table.loc[~table.news_eligible,'price'],table.loc[~table.news_eligible,'combined'],atol=1e-11)
        predictions=pd.read_csv(OUT/f'{stage}_predictions.csv')
        assert predictions.columns.tolist()==KEYS+['model_name','predicted_excess_return']
        assert not predictions.duplicated(KEYS+['model_name']).any()
        assert not predictions.model_name.str.contains('demo|synthetic').any()
        metrics=pd.read_csv(OUT/f'{stage}_metrics.csv')
        stored=metrics.loc[(metrics.period=='all')&(metrics.scope=='full_universe')&(metrics.model=='combined')].iloc[0]
        recomputed=summary(table,'combined')
        np.testing.assert_allclose(stored.mean_daily_spearman,recomputed['mean_daily_spearman'],atol=1e-10)
        checks[f'{stage}_outputs_and_recomputed_metrics']=True
    if (OUT/'test_company_days.csv').exists():
        frozen=OUT/'frozen_config.json';assert digest(frozen)==(OUT/'frozen_config.sha256').read_text().strip()
        config=json.loads(frozen.read_text());price,grid,a,docs,dense=inputs();mask=split(price['meta'],2022,2023)
        table=pd.read_csv(OUT/'test_company_days.csv')
        pred=joblib.load(MODELS/'final_price.joblib').predict(price['x'][mask])/100
        np.testing.assert_allclose(pred,table.price,rtol=2e-6,atol=1e-10)
        nmask=split(grid,2022,2023)
        for kind in ['tfidf','finbert']:
            pred=news_predict(joblib.load(MODELS/f'final_{kind}.joblib'),a,docs,dense)[nmask]
            ok=table.news_eligible.to_numpy()
            np.testing.assert_allclose(pred[ok],table['news_'+kind].to_numpy()[ok],rtol=2e-6,atol=1e-10)
        checks['saved_final_models_reproduce_forecasts']=True
        for model in ['price','combined','trend','zero']:
            folder=OUT/'portfolio/test'/model
            if not folder.exists(): continue
            daily=pd.read_csv(folder/'daily.csv');holdings=pd.read_csv(folder/'holdings.csv')
            assert daily.cash.min()>=-1e-6
            assert holdings.empty or holdings.shares.min()>=0
        checks['saved_portfolio_long_only_invariants']=True
    write_json(OUT/'verification.json',checks)
    event('verify','Saved predictions, metrics, OOF boundaries, and model inference verified',**checks)


if __name__=='__main__': verify()
