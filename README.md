# BullsEye

BullsEye is a course project that ranks 50 stocks by expected five-trading-session return relative to SPY. Forecasts use information available at the prediction close. The target measures the stock's return minus SPY's from the next session's open to the fifth session's close.

## Setup

Install Git LFS and Python, then run from the repository root in PowerShell:

~~~powershell
git lfs install
git lfs pull
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-price-only-v2.txt -r simulator/requirements.txt
~~~

## Project workflow

- [Data and schemas](data/README.md) · The prepared inputs join on ticker and prediction date. The [experiment contract](EXPERIMENT_CONTRACT.md) defines the target, eligibility rules, and chronological split.
- [Qualitative preparation](processing/qualitative_prep/README.md) · Build the article, company-link, and five-session news window tables. The [Benzinga commands](processing/qualitative_prep/README.md#4-plan-and-fetch-benzinga-backfill) plan gaps and extend full-text coverage.
- [Price models](price_only_v2/README.md) · Rebuild the current price inputs with SPY history, fit tabular and LSTM models, and validate on 2021. See the [current results](results/price_only_current/README.md) and [price refinement forecasts](results/price_refinement/README.md).
- [Fusion](fusion/README.md) · Compare saved price, news, and combined forecasts. The demo uses synthetic news forecasts. A real comparison requires a news model's forecast file.
- [Simulator](simulator/README.md) · Replay saved forecasts with daily prices, next-open execution, and trading costs.

## Data

The price dataset lives in [data/quantitative_dataset](data/quantitative_dataset). The five [qualitative CSVs](data/qualitative_dataset) are tracked with Git LFS:

- [Unique articles](data/qualitative_dataset/nasdaq_unique_articles_2020_2023.csv) contain headlines, bodies, publication dates, and eligibility dates.
- [Article-company links](data/qualitative_dataset/nasdaq_article_company_links_2020_2023.csv) record ticker matches and their evidence. Join on article_id to get story details.
- [Five-session news windows](data/qualitative_dataset/company_day_news_window_5session.csv) contain ticker, prediction_date, and article_ids.
- The [combined coverage matrix](data/qualitative_dataset/benzinga_combined_coverage_matrix_2020_2023.csv) and [monthly coverage report](data/qualitative_dataset/benzinga_combined_coverage_monthly_2020_2023.csv) track source gaps separately from model inputs.

Raw downloads, API keys, local output caches, and trained weights are kept outside version control. The prepared source data includes [FNSPID](https://huggingface.co/datasets/Zihan1004/FNSPID) and Benzinga records.
