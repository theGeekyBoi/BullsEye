# BullsEye learning guide

## 1. Follow one company-day

Start with the [data map](data/README.md). Pick a 2021 row with `news_count > 0` in the company-day news table. Find the same ticker and date in the quantitative table. Trace an article ID to its story and accepted company link. The price row ends at the prediction close. Its target measures the stock's return minus SPY's from the next open to the fifth close.

Think of three separate questions as you go. What did we know at that close? What did the model forecast? What happened afterward?

From the repository root in PowerShell, use a working Python 3.12 installation:

```powershell
git lfs pull
python -m venv .venv
$py = (Resolve-Path .venv/Scripts/python.exe).Path
& $py -m pip install -r simulator/requirements.txt scipy
& $py -m price_only_v2.audit_news_coverage --news data/qualitative_dataset/company_day_news_window_5session.csv --output data_local/lab/audit/news_coverage_audit.json
```

The audit should find the same company-day keys and all 50 tickers. The full-text coverage flag is true on at least one 2021 row for 29 tickers. A matching key alone does not tell you whether that day has usable news.

## 2. Read the forecast and compare it with the outcome

Open [the saved price forecasts](results/price_refinement/predictions_2020_2021.csv). Compare `price_zero`, `price_trend_shrunk`, and `price_refinement_candidate` for one ticker and date. Zero is a forecast-error benchmark. Scaled trend preserves the ordering of recent price moves relative to SPY. The candidate is a trained Ridge model. A forecast of 0.003 means 0.3 percentage points above SPY.

Run the price and fusion checks, then compare the saved price forecasts with a seeded synthetic news input:

```powershell
& $py -m unittest discover -s price_only_v2/tests -v
& $py -m unittest discover -s fusion/tests -v
& $py -m fusion.run --demo --validation-only --validation-start 2021-01-11 --targets data/quantitative_dataset/quant_dataset_30day.csv --coverage "To Do/dhruv_news_comparison/headline_eligibility_2020_2021.csv" --coverage-flag include_in_headline_comparison --output data_local/lab/fusion
```

In `news_usage_by_company_day.csv`, find a blended row and a price-only fallback row. In `comparison_metrics.csv`, look at the matched-news comparison and the full-price-grid comparison. Daily Spearman measures whether the forecast ordering agreed with the actual ordering. Mean absolute error measures the typical size of the forecast miss. Synthetic news checks the plumbing. Actual news forecasts are needed to measure its value.

Read [the price follow-up study](results/price_study/README.md) to see which changes Aaditya tried and why the scaled trend and zero forecasts remain benchmarks.

## 3. Follow one trade

The simulator is a command-line program in [simulator](simulator). The Streamlit UI is planned. First run with made-up prices and predictions:

```powershell
Push-Location simulator
try {
    & $py -m pytest
    & $py run_demo.py
} finally {
    Pop-Location
}
```

Read `simulator/outputs/demo/trades.csv` beside `daily.csv`. Pick a trade and see how the position and cash move. The simulator reads a signal at a rebalance close, fills at the next open, charges costs, and values holdings at each close.

## 4. Connect the forecast to the simulator

For the 2021 replay, first install the price dependencies and generate the daily price panel. This step needs Yahoo Finance access, or an existing compatible local source file supplied with `--source`. Repeat the adapter and replay commands for the price and synthetic fusion signals to see how different predictions affect trades under identical rules.

```powershell
& $py -m pip install -r requirements-price-only-v2.txt
& $py -m price_refinement.daily_prices
& $py -m fusion.replay_inputs --predictions results/price_refinement/predictions_2020_2021.csv --model price_trend_shrunk --start 2021-01-11 --output data_local/lab/price_inputs
& $py simulator/run_development_replay.py --inputs data_local/lab/price_inputs --output data_local/lab/price_replay
& $py -m fusion.replay_inputs --predictions data_local/lab/fusion/combined_predictions.csv --model synthetic_demo_fusion_equal_weight --start 2021-01-11 --output data_local/lab/fusion_inputs
& $py simulator/run_development_replay.py --inputs data_local/lab/fusion_inputs --output data_local/lab/fusion_replay
```

The adapter converts decimal returns to percentage points and uses adjusted prices consistently for the companies and SPY. Compare the trades and metrics under `data_local/lab/`. The experimental comparison window is January 11 through December 23 for signals, with price sessions through December 31 for replay.

## 5. Run your first experiment

**Price path.** Follow the [price refinement reproduction commands](results/price_refinement/README.md#reproduce-from-the-repository-root) to fetch prices, build model inputs, and refit on development data. Try one clearly defined feature or training-window change. Compare it against the saved scaled trend and zero benchmarks on the same 2021 dates. The [current price run](results/price_only_current/README.md) also has separate tabular and LSTM training commands.

**News path.** Start from the existing screened headlines and accepted links. Build one feature row per company-day using only stories eligible by the prediction close. A starting experiment is TF-IDF word and phrase features with a Ridge predictor trained on 2020. Fit text transformations on training rows only. Export `ticker,prediction_date,model_name,predicted_excess_return` plus the matching coverage file, then follow the [real forecast comparison](To%20Do/05_DHRUV_SMALL_GAPS_AND_COMPARISON.md). Check both forecast accuracy and ranking before looking at replay results.

Use 2021 for development and keep 2022–2023 outcomes reserved. Record the data files, dates, eligibility rules, benchmark, and model settings alongside every run. The [experiment contract](EXPERIMENT_CONTRACT.md) has the boundary rules.

## Branch provenance

This lab starts from `aaditya/fusion-evaluation`, which already includes the integration and price-refinement work. The simulator source and tests come from `quant_model` at `8fc1ee5`. Quantitative data now sits beside qualitative data under `data/`, following `company-date/qualitative`. The simulator's historical output files and oracle forecasts are outside this lab. The team integration branch remains the documented base for shared project work.
