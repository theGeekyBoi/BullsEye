import numpy as np
import pandas as pd
import pytest
from bullseye.train import blend,split,news_fit
from bullseye.metrics import block_interval,daily_metrics
from bullseye.prepare import normalize_title
from bullseye.common import prediction_frame
from bullseye.learned_fusion import predict_fusion


def test_news_fallback_and_return_units():
    actual=blend([.02,-.03],[.06,np.nan],.25)
    np.testing.assert_allclose(actual,[.05,-.03])
    frame=prediction_frame(pd.DataFrame({'ticker':['A'],'prediction_date':['2021-01-04']}),'combined',[.02])
    assert frame.columns.tolist()==['ticker','prediction_date','model_name','predicted_excess_return']
    assert frame.predicted_excess_return.iloc[0]==.02


def test_target_boundary_purge():
    meta=pd.DataFrame({'prediction_date':['2020-12-23','2020-12-31','2021-01-04'],
                       'exit_date':['2020-12-31','2021-01-08','2021-01-11']})
    np.testing.assert_array_equal(split(meta,2020,2020),[True,False,False])


def test_no_rank_for_constant_predictions_and_ticker_independent_ties():
    frame=pd.DataFrame({'prediction_date':['2021-01-04']*30,'ticker':[str(i) for i in range(30)],
                        'target_excess_return':np.arange(30)/100,'p':np.repeat([1.,2.,3.],10)})
    first=daily_metrics(frame,'p')
    second=daily_metrics(frame.sample(frac=1,random_state=42),'p')
    np.testing.assert_allclose(first.top5_minus_middle10_pp,second.top5_minus_middle10_pp)
    assert np.isnan(daily_metrics(frame.assign(p=0),'p')['rank'].iloc[0])


def test_block_interval_reproducible_and_constant():
    assert block_interval(np.ones(30))==[1.,1.]
    assert block_interval(np.arange(30))==block_interval(np.arange(30))


def test_normalized_title_dedup_basis():
    assert normalize_title('  A&amp;B\n raises   outlook ')=='A&B raises outlook'


def test_learned_fusion_handles_an_entire_missing_news_batch():
    pred,weights=predict_fusion({},[.01,-.02],[np.nan,np.nan],[0,0],[5,5])
    np.testing.assert_allclose(pred,[.01,-.02])
    np.testing.assert_allclose(weights,[1,1])


def test_text_vocabulary_is_fit_only_on_training_articles():
    from scipy import sparse
    docs=pd.DataFrame({'headline':['market revenue grows','market profit falls','revenue profit report','futureleak market','futureleak revenue']})
    bundle=news_fit('tfidf',1.,np.array([True,True,True,False,False]),np.array([.01,-.01,.02,np.nan,np.nan]),
                    sparse.eye(5,format='csr'),docs,np.zeros((5,6)))
    assert 'futureleak' not in bundle['vectorizer'].vocabulary_
