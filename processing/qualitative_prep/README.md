# Qualitative news preparation

This pipeline starts with FNSPID Nasdaq news, identifies coverage gaps, and fills some of them with Benzinga full-text articles. It builds a five-trading-session article list for each ticker and prediction date in the price grid.

## Inputs and setup

Run the commands from the repository root. For a from-scratch run, use a checkout where you can regenerate the baseline tables. The FNSPID builders write directly to `data/qualitative_dataset/`.

- `data/raw/nasdaq_exteral_data.csv` is the original FNSPID export. Keep the filename spelling. The scripts read `Date`, `Stock_symbol`, `Article_title`, `Url`, `Publisher`, `Author`, `Article`, `Lsa_summary`, `Luhn_summary`, `Textrank_summary`, and `Lexrank_summary`.
- `data/raw/trading_calendar.csv` needs `date` and `close_et`. Use actual exchange closes, including early closes, with timezone offsets.
- `data/quantitative_dataset/quant_dataset_30day.csv` is the existing Git LFS price grid. The news code reads `ticker` and `prediction_date` to get the companies and forecast dates.
- For live Benzinga requests, put `BENZINGA_API_KEY` in the ignored `.env` file. A complete cached replay can run without a key.

~~~powershell
git lfs pull
if (-not (Test-Path .venv)) { python -m venv .venv }
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
~~~

## 1. Audit FNSPID source coverage

~~~powershell
& $py processing/qualitative_prep/audit_nasdaq_coverage.py
~~~

The audit scans the raw file with DuckDB and uses the price grid to select the project tickers. It normalizes the source symbols and checks known aliases, such as `FB` for `META`. It groups tagged rows by ticker and publication month for 2020–2023. It counts a full-text record when the body is nonblank and isn’t a placeholder such as `nan`, `null`, `none`, or `0`. These are source counts before story deduplication and company-match review.

The script writes:

- `data/qualitative_dataset/nasdaq_news_coverage_monthly_2020_2023.csv` with `ticker`, `coverage_month`, `source_records`, `full_text_records`, `source_symbols_counted`, `has_source_records`, and `has_full_text_records`.
- `data/nasdaq_news_coverage_matrix_2020_2023.csv` with one row per ticker and one column per month. `none` means zero tagged records, `tag_only` means tagged records with no usable body, and `full_text` means at least one source record with a body.

## 2. Build the FNSPID article and link tables

~~~powershell
& $py processing/qualitative_prep/prepare_nasdaq_article_links.py
~~~

The builder reads the raw stories, price universe, and calendar. It hashes the trimmed, lowercased URL into a short `article_id`. With no URL, it hashes the date, headline, and body together. It sorts copies by article ID and source date, keeps one record per ID, and gathers the source tags from all copies.

For each candidate company link, the script checks the headline first, then the body. It accepts an explicit ticker pattern such as `(AAPL)` or `NASDAQ: AAPL`, or a configured company name. A source tag without a matching text mention goes to the review queue. Eligibility comes from the timestamp and actual market close. After-close news moves to the next session. The original FNSPID rules also defer timestamps parsed as midnight UTC to a later session.

The builder writes the following under `data/qualitative_dataset/`:

- `nasdaq_unique_articles_2020_2023.csv` stores one row per story. Columns are `article_id`, `Date`, `eligible_trading_date`, `eligibility_rule`, `Article_title`, `Url`, `Publisher`, `Author`, `Article`, the four source summaries, and `original_source_tags`.
- `nasdaq_article_company_links_2020_2023.csv` stores the relationship and its evidence. Columns are `article_id`, `ticker`, `original_source_tag`, `source_tag_match_type`, `match_status`, `match_reason`, and `review_queue`. Join on `article_id` for the headline, URL, body, and timing.
- `nasdaq_company_match_review_queue_2020_2023.csv` is the diagnostic export for uncertain links.

## 3. Build the baseline five-session windows

~~~powershell
& $py processing/qualitative_prep/build_company_day_news_windows.py
~~~

The builder pairs each accepted company link with the article’s canonical eligibility date from the unique-articles table. It adds the story to that first eligible session and up to four subsequent sessions, deduplicates IDs within each company-day, and joins the lists back to the complete price grid.

`company_day_news_window_5session.csv` has exactly `ticker`, `prediction_date`, and `article_ids`. A blank list means the window contains no accepted story. Monthly reports stay separate. A full-text model or fusion can look up the listed IDs to check whether any eligible story has a usable body.

## 4. Plan and fetch Benzinga backfill

~~~powershell
$script = "processing/qualitative_prep/backfill_benzinga_news.py"
$calendar = "data/raw/trading_calendar.csv"
$matrix = "data/nasdaq_news_coverage_matrix_2020_2023.csv"
$monthly = "data/qualitative_dataset/nasdaq_news_coverage_monthly_2020_2023.csv"
$plan = "data_local/benzinga_plan"
$run = "data_local/benzinga_run"

& $py $script plan --matrix $matrix --output $plan
$backfill = @("backfill", "--matrix", $matrix, "--monthly", $monthly,
    "--intervals", "$plan/gap_intervals.csv", "--calendar", $calendar, "--output", $run)
& $py $script @backfill --ticker-filter tickers --max-requests 500
~~~

`plan` lists all gap months in `gap_months.csv` and groups consecutive months for each ticker in `gap_intervals.csv`. The planner recognizes `none`, `tag_only`, and `no_text` as gaps.

`backfill` makes paginated GET requests to the [Benzinga News API](https://docs.benzinga.com/api-reference/news-api/get-news-items) with the requested ticker or search term, date bounds, and `displayOutput=full`. It requests 25 results per page and saves the responses under the run’s `pages/` directory. Rerun with the same inputs and output directory to resume. Check `interval_results.csv` for request completion.

The importer converts HTML bodies to plain text. It requires a matching provider stock tag, a headline, a URL, and usable body text. Company-name searches and links recovered from another ticker’s cached pages also require company or ticker evidence in the text. It checks normalized URLs and existing article/ticker pairs to avoid adding the same record twice. Eligibility uses the later of publication and last update when an update timestamp is available, so an edited body does not enter an earlier forecast.

Each run adds stories and accepted links to a local copy of the baseline and rebuilds the windows from those combined tables. It writes the combined monthly report and matrix alongside the three rebuilt CSVs. `filled_gap_months.csv` records which publication months gained full text, and `summary.json` reports the gain in company-days. A filled month can still contain forecast dates without usable text.

### Follow-up passes and cached replay

For another pass, point the planner at the preceding run’s combined matrix and use that run’s matching monthly report and tables as the next baseline. Use `--dataset` with the preceding run directory if you have not applied it. Give each pass a different output directory.

The current dataset was built in this order:

1. Query all initial intervals with `--ticker-filter tickers`.
2. Plan from the first pass’s combined matrix. Query the remaining intervals with `--ticker-filter primaryTickers`. Use `--cached-pages <first-run>/pages --cross-tag NVDA --cross-tag LIN --cross-tag RTX` to also check stock tags in the first pass’s responses.
3. Plan again. Limit the remaining interval CSV to NVDA, LIN, and RTX and use `--ticker-filter topics`. That searches for Nvidia, Linde, and Raytheon.

For a reproducible replay, use the same code revision, baseline, intervals, and saved pages for each pass. Pass `--page-cache <saved-run>/pages --max-requests 0` to read the original responses without making API calls. A fresh API pull may return different coverage or updated text.

## 5. Verify and apply the final run

Use the output folder for the final pass as `$run`.

~~~powershell
& $py -m price_only_v2.audit_news_coverage --news "$run/company_day_news_window_5session.csv" --links "$run/nasdaq_article_company_links_2020_2023.csv" --articles "$run/nasdaq_unique_articles_2020_2023.csv" --calendar $calendar --output "$run/verification/news_coverage_audit.json"
~~~

The audit checks that the windows match the full price grid, every listed ID has an accepted ticker link and a story record, and every story falls inside the five-session window. It reports usable text by prediction date. It does not read return targets.

After the audit passes, repeat the final backfill invocation with the same inputs, `--page-cache "$run/pages" --max-requests 0 --apply --apply-to data/qualitative_dataset`. If you used a separate page cache, reuse that path instead of the run's pages directory. The apply step backs up the destination tables and replaces them with the verified result. Close the CSVs in Excel before applying.

`data_local/` is ignored by Git. It holds raw API response caches, intermediate rebuilds, run reports, and backups. The prepared tables for normal use are in [data/qualitative_dataset](../../data/qualitative_dataset).
