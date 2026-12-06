# BullsEye improvement study

Use branch **`improvement/robust-multimodal`**. The original complete system is
preserved on `completion/full-system` at `910cdfe`.

## Start the dashboard

From the repository root:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dashboard.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard/improvement.py --server.port 8502
```

Open **http://localhost:8502**. On the project machine the server is already
running. Its included assets work without raw news or embedding caches.
The original dashboard remains at port 8501.

## What changed

- More price history, longer features, 25 price specifications, and annual vs
  quarterly refitting. Most learned price methods still did not beat simple
  relative-trend controls.
- Earlier dated headlines, usable headline-only records, and company-specific
  body context. Compare TF-IDF, MiniLM semantics, and FinBERT sentiment across
  20 news specifications.
- Two early-fusion learners and 84 conservative late-fusion variants, including
  earlier-only semantic residual correction and constrained learned weights.
- Fully invested rank tilts instead of the old threshold/cash policy. No
  borrowing or short sales; trade only at the next session's open; cap weights
  at 10%; model 10 bps per side. Prices represent fractional adjusted units.
- Test 558 related model/allocation configurations. These are correlated
  development trials, not independent discoveries.

## Results to describe accurately

| Period | Robust primary | Historical champion | Monthly equal weight, net | SPY, gross |
| --- | ---: | ---: | ---: | ---: |
| 2022-2023, already seen development | 20.60% | 33.51% | 18.20% | 2.33% |
| May-September 2024, later confirmation | 14.98% | 15.84% | 16.47% | 14.52% |

The original combined replay returned 8.61%; its equal-weight reference
rebalanced daily and returned 17.43% gross. Initial equal-dollar buy-and-hold
instead returned 12.68% net. All of these definitions are retained explicitly.

The champion's price-only ablation returned 28.16% on seen dates and 15.62%
later. Thus news added 5.35 and 0.22 percentage points under identical rules.
Both finalists failed to beat equal weight later. All nominal ranking and
daily-excess uncertainty intervals include zero. The later interval was chosen
from coverage before outcomes; shortlist commit **9048c1c** predates confirmation.
No candidate was reselected afterward.

## New output contract

The new study produces a **21-session ranking score**, not a calibrated expected
return. Do not rename it `predicted_excess_return`, append a percent sign, or feed
it into the old simulator's percentage-point thresholds.

`results/improvement/selected_ranking_predictions.csv` contains:

```text
ticker,prediction_date,model_name,ranking_score,forecast_horizon_sessions,news_available
```

Use `improvement.portfolio.simulate` with a `score` column and the frozen policy
to replay these rankings. Original four-column five-session forecasts remain
unchanged in `results/final_system`.

## Report, figures, and all attempts

- `output/pdf/BullsEye_Improvement_Report.pdf`: new eight-page report.
- `reports/BullsEye_Improvement_Report.md`: editable source.
- `docs/IMPROVEMENT_PLAN.md`: coverage-based confirmation and experiment plan.
- `docs/IMPROVEMENT_LOG.md`: decisions, attempts, implementation issues, findings.
- `results/improvement/all_portfolio_attempts.csv`: every allocation trial.
- `price_experiments.csv`, `news_experiments.csv`, `joint_experiments.csv`,
  `fusion_prediction_experiments.csv`: model-level results by year.
- `all_price_forecasts.parquet`, `all_news_forecasts.parquet`,
  `all_fusion_forecasts.parquet`: every attempted model's forecasts.
- `curves/`: daily development and seen-period equity for every allocation.
- `confirmation/`: both frozen finalists and controls on the later interval.
- `news_incremental_contribution.csv`, `news_correction_placebos.csv`:
  attribution and exploratory shuffled-correction controls.
- `frozen_shortlist.json`, `.sha256`, `confirmation_started.json`:
  the exact settings and prediction hashes locked before evaluation.
- `figures/`: progression, complete model heatmaps, coverage, equity,
  confirmation, contribution, placebo, and architecture figures.
- `artifacts/improvement/`: fitted finalist regressions.
- `data/reproducibility/improvement/`: compressed frozen price sources.

## Reproduction

Install `requirements-final.txt` for training and verification. The original
prepared news tables use Git LFS. New raw/embedding caches are under ignored
`data_local/improvement`; source versions, byte ranges, and hashes are recorded.
There are no API credentials in the repository.

The research stages, in execution order, are:

```powershell
python -m improvement.fetch_sources --download-news
python -m improvement.extract_earlier
python -m improvement.later_news
python -m improvement.prices
python -m improvement.news
python -m improvement.encode
python -m improvement.train_price
python -m improvement.train_news
python -m improvement.adaptive
python -m improvement.adaptive --merge
python -m improvement.joint
python -m improvement.fusion
python -m improvement.sweep
python -m improvement.sweep --folder fusion
python -m improvement.confirm freeze
python -m improvement.confirm run
python -m improvement.diagnostics
python -m improvement.export
python -m improvement.summarize
python -m improvement.report
python -m improvement.verify
```

Do not overwrite the completed frozen study to tune on its confirmation dates.
For a full independent reproduction, use a separate clone/output copy and keep
the original frozen artifacts. The confirmation command refuses a second run.
Install `requirements-improvement.txt` and run `git lfs pull` in that clone:
the earlier prepared article/link tables under `data/qualitative_dataset` are
Git LFS inputs to news preparation. The portable saved-output ZIP omits these
raw training inputs; use a full repository clone for rebuilding the corpus.
The raw FNSPID external CSV and earlier headline Parquet have explicit public
URLs and exact byte hashes in `raw_source_manifest.json`. The restore command
fetches them only when `--download-news` is specified. Without that flag it
restores only the small frozen price snapshots. The source corpus is large; dashboard
viewing does not require these downloads. New later news downloads are bounded
to exactly 1 GiB of a pinned public archive, not the full 24.3 GB file.

For the completed project machine, run only the safe saved-output check:

```powershell
.\.venv\Scripts\python.exe -m improvement.verify
.\.venv\Scripts\python.exe -m pytest tests/test_improvement.py tests/test_final_system.py fusion/tests price_only_v2/tests --import-mode=importlib -q
```

Verification replays both finalists from the shipped compressed price archive,
checks configuration/prediction hashes, and reproduces model scores when the
embedding cache is available. It does not refit or reselect models.

## Portable saved-output package

`output/BullsEye_Improvement_Submission.zip` contains the research code, saved
forecasts, every replay curve, fitted finalists, frozen price snapshots,
dashboard assets, plots, and the new report. It excludes raw article corpora,
embedding caches, and local configuration. Extract it, install the requirements,
and start `dashboard/improvement.py` as above. The saved-output verifier also
works without raw news; rebuilding every training experiment requires the
source downloads and preparation described earlier.

Rebuild this package with `python -m improvement.submission`. The original
`BullsEye_Submission.zip` remains unchanged.
