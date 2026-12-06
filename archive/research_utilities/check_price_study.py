import joblib
import numpy as np
import pandas as pd
from price_refinement.study import OUT, MODEL
from price_refinement.study_data import project_prices
from price_refinement.study_predict import score_daily
from price_refinement.experiment import DATA, read_research
prices,_=project_prices()
groups=pd.read_csv("CURRENT_COMPANIES.csv").set_index("ticker").sector
p=pd.read_csv(OUT / "predictions_2020_2021.csv",parse_dates=["prediction_date"])
assert p.columns.tolist()==["ticker","prediction_date","model_name","predicted_excess_return"]
assert not p.duplicated(["prediction_date","ticker","model_name"]).any()
assert np.isfinite(p.predicted_excess_return).all()
frozen=read_research(DATA)
frozen=frozen[frozen.prediction_date.dt.year.isin([2020,2021]) & (frozen.prediction_date.dt.year==frozen.exit_date.dt.year)]
assert p[["prediction_date","ticker"]].reset_index(drop=True).equals(frozen[["prediction_date","ticker"]].reset_index(drop=True))
for year in [2020,2021]:
    start=f"{year}-01-01"
    expected=p[p.prediction_date.dt.year==year].reset_index(drop=True)
    end=expected.prediction_date.max().strftime("%Y-%m-%d")
    b=joblib.load(MODEL / f"candidate_{year}.joblib")
    actual=score_daily(prices,groups,b,start,end).reset_index(drop=True)
    assert actual[["prediction_date","ticker"]].equals(expected[["prediction_date","ticker"]])
    np.testing.assert_allclose(actual.predicted_excess_return,expected.predicted_excess_return,atol=1e-10)
    day=actual.prediction_date.max()
    cutoff_score=score_daily(prices[prices.date<=day],groups,b,day.strftime("%Y-%m-%d"),day.strftime("%Y-%m-%d"))
    np.testing.assert_allclose(cutoff_score.predicted_excess_return,
                               actual.loc[actual.prediction_date==day,"predicted_excess_return"],atol=1e-10)
    print(year,len(expected),b["name"],"price-only inference parity and key match")
