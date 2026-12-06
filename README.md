# BullsEye

**Final consolidated branch: `Final-Bullseye-Implementation`.** Start with
[the complete implementation and report guide](FINAL_IMPLEMENTATION_AND_REPORT_GUIDE.md).
It contains the project history, model/data design, all attempted improvements,
results, tests, report-writing instructions, and appendices of every saved trial.
Both [PDF reports](output/pdf), [all research figures](results/improvement/figures),
[verification evidence](results/submission_verification), and
[historical documents/models](archive/README.md) are included on this branch.
The [team message](TEAM_REPORT_HANDOFF.md) is ready to share.

The expanded research is on this branch: see [the improvement guide](RUN_IMPROVEMENT_STUDY.md),
[updated eight-page report](output/pdf/BullsEye_Improvement_Report.pdf), and
[complete experiment ledger](results/improvement/all_portfolio_attempts.csv).
Run `python -m streamlit run dashboard/improvement.py --server.port 8502`.
The historical champion returned 33.5% on seen 2022-2023 dates, but failed to beat
equal weight in the later 2024 confirmation. Both findings are retained.

The original BullsEye experiment ranks 50 stocks by expected five-trading-session return relative to SPY. Forecasts use information available at the prediction close. The target measures the stock's return minus SPY's from the next session's open to the fifth session's close. The separate expanded study produces 21-session ranking scores, with a different allocation rule; its scores are not expected percentage returns.

## Setup

The completed research system is documented in [RUN_FINAL_SYSTEM.md](RUN_FINAL_SYSTEM.md).
Start the historical dashboard with `python -m streamlit run dashboard/app.py`.
The [final report](output/pdf/BullsEye_Final_Report.pdf), [editable report](reports/BullsEye_Final_Report.md),
[real final results](results/final_system/test_metrics.csv), and
[build log](docs/BUILD_LOG.md) describe the actual 2022-2023 evaluation.
The final models did not establish reliable ranking skill; the report preserves
that finding. The `bullseye` package is the completed real-data workflow.

Install Git LFS and Python, then run from the repository root in PowerShell:

~~~powershell
git lfs install
git lfs pull
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-final.txt
~~~

## Project workflow

- [Data and schemas](data/README.md) · The prepared inputs join on ticker and prediction date. The [experiment contract](EXPERIMENT_CONTRACT.md) defines the target, eligibility rules, and chronological split.
- [Qualitative preparation](processing/qualitative_prep/README.md) · Build the article, company-link, and five-session news window tables. The [Benzinga commands](processing/qualitative_prep/README.md#4-plan-and-fetch-benzinga-backfill) plan gaps and extend full-text coverage.
- [Price models](price_only_v2/README.md) · Rebuild the current price inputs with SPY history, fit tabular and LSTM models, and validate on 2021. See the [current results](results/price_only_current/README.md) and [price refinement forecasts](results/price_refinement/README.md).
- [Completed real-data workflow](RUN_FINAL_SYSTEM.md) · Train text and price branches, compare fixed/neural/gated fusion, freeze settings, evaluate 2022-2023, and launch the dashboard. Real forecasts and results are saved under `results/final_system`.
- [Earlier fusion adapter](fusion/README.md) · Development file interfaces and synthetic connection checks, preserved for reference.
- [Simulator](simulator/README.md) · Replay saved forecasts with daily prices, next-open execution, and trading costs.

## Data

The price dataset lives in [data/quantitative_dataset](data/quantitative_dataset). The five [qualitative CSVs](data/qualitative_dataset) are tracked with Git LFS:

- [Unique articles](data/qualitative_dataset/nasdaq_unique_articles_2020_2023.csv) contain headlines, bodies, publication dates, and eligibility dates.
- [Article-company links](data/qualitative_dataset/nasdaq_article_company_links_2020_2023.csv) record ticker matches and their evidence. Join on article_id to get story details.
- [Five-session news windows](data/qualitative_dataset/company_day_news_window_5session.csv) contain ticker, prediction_date, and article_ids.
- The [combined coverage matrix](data/qualitative_dataset/benzinga_combined_coverage_matrix_2020_2023.csv) and [monthly coverage report](data/qualitative_dataset/benzinga_combined_coverage_monthly_2020_2023.csv) track source gaps separately from model inputs.

API keys and local caches are excluded from version control. Frozen price
snapshots under `data/reproducibility` and fitted artifacts under
`artifacts/final_system` support the final result reproduction. The prepared
news includes [FNSPID](https://huggingface.co/datasets/Zihan1004/FNSPID) and Benzinga records.
