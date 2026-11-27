# Data map

The join key is **ticker + prediction_date**. A prediction date means the forecast is made after that session closes. The target is the stock's return minus SPY's return from the next session's open through the fifth session's close.

| File | What one row means |
| --- | --- |
| `quantitative_dataset/dataset_summary.csv` | One of the current 50 tickers and its date coverage. |
| `quantitative_dataset/quant_dataset_30day.csv` | One company-day with 30 sessions of price and volume inputs and the subsequent outcome. The `target_*` columns are for training labels and scoring. |
| `qualitative_dataset/nasdaq_unique_articles_2020_2023.csv` | One story with an ID, headline, available body, source URL, and eligibility date. |
| `qualitative_dataset/nasdaq_article_company_links_2020_2023.csv` | One story-to-company link with matching evidence. Join article_id to the unique article table for title, URL, and timing. |
| `qualitative_dataset/company_day_news_window_5session.csv` | One company-day with only ticker, prediction_date, and eligible article_ids. |

The price example table and all qualitative CSVs use Git LFS. Run `git lfs pull` to materialize them. Preparation code lives in [processing](../processing). Generated model inputs and replay tables go in the ignored `data_local/` directory. Published development forecasts and metrics live in [results](../results).

Monthly source counts and status are kept in the separate coverage reports. Fusion derives default eligibility from usable bodies in the saved company-day window.
