"""Audit FNSPID Nasdaq news coverage for the modeling tickers.

For each ticker in the quantitative dataset and each month from 2020 through
2023, count source-tagged Nasdaq records and records with nonempty article text.

Output:
    data/qualitative_dataset/nasdaq_news_coverage_monthly_2020_2023.csv
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
QUANT_DATASET_PATH = REPO_ROOT / "data/quantitative_dataset/quant_dataset_30day.csv"
NASDAQ_NEWS_PATH = REPO_ROOT / "data/raw/nasdaq_exteral_data.csv"
OUTPUT_DIR = REPO_ROOT / "data/qualitative_dataset"


KNOWN_ALTERNATES = {
    "BRK-B": ["BRK.B", "BRKB", "BRK/A", "BRK.A"],
    "GOOG": ["GOOGL"],
    "GOOGL": ["GOOG"],
    "META": ["FB"],
    "FB": ["META"],
    "RTX": ["RTN", "UTX"],
}


def sql_string(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def candidate_symbols(ticker: str) -> list[tuple[str, str]]:
    ticker = ticker.upper().strip()
    candidates = [(ticker, "exact")]

    if "-" in ticker:
        candidates.append((ticker.replace("-", "."), "hyphen_to_dot"))
        candidates.append((ticker.replace("-", ""), "hyphen_removed"))
        candidates.append((ticker.replace("-", "/"), "hyphen_to_slash"))

    if "." in ticker:
        candidates.append((ticker.replace(".", "-"), "dot_to_hyphen"))
        candidates.append((ticker.replace(".", ""), "dot_removed"))

    for alternate in KNOWN_ALTERNATES.get(ticker, []):
        candidates.append((alternate, "known_alternate"))

    deduped = []
    seen = set()
    for symbol, match_type in candidates:
        if symbol not in seen:
            deduped.append((symbol, match_type))
            seen.add(symbol)
    return deduped


def load_model_tickers() -> pd.DataFrame:
    quantitative_df = pd.read_csv(QUANT_DATASET_PATH, usecols=["ticker"])
    tickers = sorted(quantitative_df["ticker"].dropna().str.upper().str.strip().unique())
    return pd.DataFrame({"ticker": tickers})


COVERAGE_MONTHS = pd.period_range("2020-01", "2023-12", freq="M").astype(str).tolist()


def build_candidate_table(model_tickers: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for ticker in model_tickers["ticker"]:
        for nasdaq_symbol, match_type in candidate_symbols(ticker):
            rows.append(
                {
                    "ticker": ticker,
                    "nasdaq_symbol": nasdaq_symbol,
                    "match_type": match_type,
                }
            )
    return pd.DataFrame(rows)


def count_nasdaq_coverage(symbols: list[str]) -> pd.DataFrame:
    symbol_list = ", ".join(sql_string(symbol) for symbol in symbols)
    month_list = ", ".join(sql_string(month) for month in COVERAGE_MONTHS)

    query = f"""
    SELECT
        upper(trim(Stock_symbol)) AS nasdaq_symbol,
        substr(Date, 1, 7) AS coverage_month,
        count(*) AS source_records,
        sum(
            CASE
                WHEN Article IS NOT NULL
                    AND length(trim(Article)) > 0
                    AND lower(trim(Article)) NOT IN ('nan', 'none', 'null', '0')
                THEN 1
                ELSE 0
            END
        ) AS full_text_records
    FROM read_csv_auto(
        {sql_string(NASDAQ_NEWS_PATH.as_posix())},
        header=true,
        all_varchar=true,
        strict_mode=false,
        ignore_errors=true
    )
    WHERE upper(trim(Stock_symbol)) IN ({symbol_list})
      AND substr(Date, 1, 7) IN ({month_list})
    GROUP BY nasdaq_symbol, coverage_month
    """
    return duckdb.sql(query).df()


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    model_tickers = load_model_tickers()
    candidates = build_candidate_table(model_tickers)
    counts = count_nasdaq_coverage(sorted(candidates["nasdaq_symbol"].unique()))

    candidate_counts = candidates.merge(counts, on="nasdaq_symbol", how="left")
    candidate_counts["coverage_month"] = candidate_counts["coverage_month"].fillna("")
    candidate_counts[["source_records", "full_text_records"]] = candidate_counts[
        ["source_records", "full_text_records"]
    ].fillna(0).astype(int)

    ticker_month_grid = pd.MultiIndex.from_product(
        [model_tickers["ticker"], COVERAGE_MONTHS],
        names=["ticker", "coverage_month"],
    ).to_frame(index=False)

    coverage = (
        candidate_counts[candidate_counts["coverage_month"].isin(COVERAGE_MONTHS)]
        .groupby(["ticker", "coverage_month"])
        .agg(
            source_records=("source_records", "sum"),
            full_text_records=("full_text_records", "sum"),
            source_symbols_counted=(
                "nasdaq_symbol",
                lambda values: ",".join(sorted(set(values))),
            ),
        )
        .reset_index()
    )

    coverage = ticker_month_grid.merge(coverage, on=["ticker", "coverage_month"], how="left")
    coverage[["source_records", "full_text_records"]] = coverage[
        ["source_records", "full_text_records"]
    ].fillna(0).astype(int)
    coverage["source_symbols_counted"] = coverage["source_symbols_counted"].fillna("")
    coverage["has_source_records"] = coverage["source_records"] > 0
    coverage["has_full_text_records"] = coverage["full_text_records"] > 0

    output_path = OUTPUT_DIR / "nasdaq_news_coverage_monthly_2020_2023.csv"
    coverage.to_csv(output_path, index=False)

    matrix = coverage.assign(state="none")
    matrix.loc[matrix.has_source_records, "state"] = "tag_only"
    matrix.loc[matrix.has_full_text_records, "state"] = "full_text"
    matrix_path = REPO_ROOT / "data/nasdaq_news_coverage_matrix_2020_2023.csv"
    matrix.pivot(index="ticker", columns="coverage_month", values="state").reindex(
        columns=COVERAGE_MONTHS
    ).to_csv(matrix_path)

    print(f"Wrote Nasdaq coverage audit: {output_path}")
    print(f"Wrote Nasdaq coverage matrix: {matrix_path}")
    print("\nTicker-months without source records:")
    print(
        coverage.loc[
            ~coverage["has_source_records"],
            ["ticker", "coverage_month"],
        ].to_string(index=False)
    )
    print("\nTicker-months with source records but no full article text:")
    print(
        coverage.loc[
            coverage["has_source_records"] & ~coverage["has_full_text_records"],
            ["ticker", "coverage_month", "source_records"],
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
