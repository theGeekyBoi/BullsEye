# Data map

The join key is **ticker + prediction_date**. A prediction date means the forecast is made after that session closes. The target is the stock's return minus SPY's return from the next session's open through the fifth session's close.

| File | What one row means |
| --- | --- |
| `quantitative_dataset/dataset_summary.csv` | One of the current 50 tickers and its date coverage. |
| `quantitative_dataset/quant_dataset_30day.csv` | One company-day with 30 sessions of price and volume inputs and the subsequent outcome. The `target_*` columns are for training labels and scoring. |
| `qualitative_dataset/nasdaq_unique_articles_2020_2023.csv` | One story with an ID, headline, available body, source URL, and eligibility date. |
| `qualitative_dataset/nasdaq_article_company_links_2020_2023.csv` | One story-to-company link. The model uses accepted links. |
| `qualitative_dataset/company_day_news_window_5session.csv` | One company-day with story IDs and coverage flags for the five sessions ending on the prediction date. |

The four large tables use Git LFS. Run `git lfs pull` to materialize them. Preparation code lives in [processing](../processing). Generated model inputs and replay tables go in the ignored `data_local/` directory. Published development forecasts and metrics live in [results](../results).

[The experiment contract](../EXPERIMENT_CONTRACT.md) describes the distinction between a covered day with zero stories and a day with missing source coverage.
