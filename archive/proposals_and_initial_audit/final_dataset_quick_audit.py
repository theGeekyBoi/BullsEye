import csv
import math
from collections import Counter
from pathlib import Path

path = Path(r"C:\Users\ado19\Documents\Codex\2026-10-11\rea\outputs\BullsEye\final_dataset\quant_dataset_30day.csv")
counts_by_ticker = Counter()
counts_by_year = Counter()
counts_by_date = Counter()
duplicates = 0
seen_keys = set()
blank_cells = Counter()
nonfinite = Counter()
bad_dates = Counter()
target_disagreement = 0
max_target_delta = 0.0
min_date = "9999"
max_date = "0000"
first = None
last = None

with path.open(newline="", encoding="utf-8-sig") as f:
    rows = csv.DictReader(f)
    fields = rows.fieldnames
    for row in rows:
        key = (row["ticker"], row["prediction_date"])
        if key in seen_keys:
            duplicates += 1
        seen_keys.add(key)
        counts_by_ticker[row["ticker"]] += 1
        counts_by_date[row["prediction_date"]] += 1
        counts_by_year[row["prediction_date"][:4]] += 1
        min_date = min(min_date, row["prediction_date"])
        max_date = max(max_date, row["prediction_date"])
        first = first or row
        last = row
        if not (row["prediction_date"] < row["entry_date"] < row["exit_date"]):
            bad_dates["order"] += 1
        if row["entry_date"][:4] != row["prediction_date"][:4]:
            bad_dates["entry_cross_year"] += 1
        if row["exit_date"][:4] != row["prediction_date"][:4]:
            bad_dates["exit_cross_year"] += 1
        for k, v in row.items():
            if v == "":
                blank_cells[k] += 1
            elif k not in ("ticker", "prediction_date", "entry_date", "exit_date"):
                try:
                    if not math.isfinite(float(v)):
                        nonfinite[k] += 1
                except ValueError:
                    nonfinite[k] += 1
        delta = abs(float(row["target_company_return"]) - float(row["target_spy_return"]) - float(row["target_excess_return"]))
        max_target_delta = max(max_target_delta, delta)
        if delta > 1e-10:
            target_disagreement += 1

print("rows", sum(counts_by_ticker.values()), "columns", len(fields), "unique_tickers", len(counts_by_ticker), "unique_dates", len(counts_by_date))
print("date_range", min_date, max_date)
print("rows_by_year", dict(sorted(counts_by_year.items())))
print("per_date_min_max", min(counts_by_date.values()), max(counts_by_date.values()))
print("ticker_count_min_max", min(counts_by_ticker.values()), max(counts_by_ticker.values()))
print("duplicate_keys", duplicates, "blank_cells", sum(blank_cells.values()), "nonfinite_cells", sum(nonfinite.values()))
print("bad_dates", dict(bad_dates))
print("target_disagreement", target_disagreement, "max_target_delta", max_target_delta)
print("first_row", {k: first[k] for k in ["ticker", "prediction_date", "entry_date", "exit_date", "close_lag_1", "target_company_return", "target_spy_return", "target_excess_return"]})
print("last_row", {k: last[k] for k in ["ticker", "prediction_date", "entry_date", "exit_date", "close_lag_1", "target_company_return", "target_spy_return", "target_excess_return"]})
