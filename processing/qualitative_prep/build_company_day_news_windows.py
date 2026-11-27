"""Build five-session news windows for each ticker/prediction date.

For prediction date t, the window is t plus the four preceding trading
sessions. A story is included only when its link to the ticker is accepted and
its first eligible trading session falls inside that five-session window.

Output:
    data/qualitative_dataset/company_day_news_window_5session.csv
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from audit_nasdaq_coverage import OUTPUT_DIR, QUANT_DATASET_PATH, REPO_ROOT


TRADING_CALENDAR_PATH = REPO_ROOT / "data/raw/trading_calendar.csv"
ARTICLE_LINKS_PATH = OUTPUT_DIR / "nasdaq_article_company_links_2020_2023.csv"
ARTICLES_PATH = OUTPUT_DIR / "nasdaq_unique_articles_2020_2023.csv"
WINDOW_COLUMNS = ["ticker", "prediction_date", "article_ids"]
OUTPUT_PATH = OUTPUT_DIR / "company_day_news_window_5session.csv"
WINDOW_SESSIONS = 5


def load_trading_dates(path=TRADING_CALENDAR_PATH) -> list[str]:
    calendar = pd.read_csv(path, usecols=["date"], dtype=str)
    calendar["date"] = pd.to_datetime(calendar["date"], errors="coerce")
    calendar = calendar.dropna(subset=["date"])
    if calendar.date.duplicated().any():
        raise ValueError("Trading calendar has duplicate sessions")
    return calendar["date"].sort_values().dt.strftime("%Y-%m-%d").tolist()


def load_ticker_dates(path=QUANT_DATASET_PATH) -> pd.DataFrame:
    ticker_dates = pd.read_csv(
        path,
        usecols=["ticker", "prediction_date"],
        dtype=str,
    )
    ticker_dates["ticker"] = ticker_dates["ticker"].str.upper().str.strip()
    ticker_dates["prediction_date"] = pd.to_datetime(
        ticker_dates["prediction_date"], errors="coerce"
    ).dt.date.astype(str)
    return ticker_dates.drop_duplicates()


def expand_links_to_prediction_dates(links: pd.DataFrame, trading_dates: list[str]) -> pd.DataFrame:
    date_to_index = {date: index for index, date in enumerate(trading_dates)}
    rows = []

    for row in links.itertuples(index=False):
        eligible_date = row.eligible_trading_date
        if eligible_date not in date_to_index:
            continue

        eligible_index = date_to_index[eligible_date]
        for offset in range(WINDOW_SESSIONS):
            prediction_index = eligible_index + offset
            if prediction_index >= len(trading_dates):
                break
            rows.append(
                {
                    "ticker": row.ticker,
                    "prediction_date": trading_dates[prediction_index],
                    "article_id": row.article_id,
                }
            )

    return pd.DataFrame(rows, columns=["ticker", "prediction_date", "article_id"])


def build_windows(ticker_dates, links_path, articles_path, trading_dates):
    links = pd.read_csv(links_path, usecols=["article_id", "ticker", "match_status"], dtype=str)
    articles = pd.read_csv(
        articles_path, usecols=["article_id", "eligible_trading_date"], dtype=str
    )
    accepted = links.loc[links.match_status.eq("accepted"), ["ticker", "article_id"]].drop_duplicates()
    accepted = accepted.merge(articles, on="article_id", how="left", validate="many_to_one", indicator=True)
    if not accepted._merge.eq("both").all():
        raise ValueError("An accepted company link has no article record")
    expanded = expand_links_to_prediction_dates(accepted, trading_dates)
    grouped = (
        expanded.drop_duplicates(["ticker", "prediction_date", "article_id"])
        .sort_values("article_id")
        .groupby(["ticker", "prediction_date"])["article_id"]
        .agg(",".join)
        .rename("article_ids")
        .reset_index()
    )
    grid = ticker_dates[["ticker", "prediction_date"]].merge(
        grouped, on=["ticker", "prediction_date"], how="left", validate="one_to_one"
    )
    grid["article_ids"] = grid.article_ids.fillna("")
    return grid[WINDOW_COLUMNS]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calendar", type=Path, default=TRADING_CALENDAR_PATH)
    parser.add_argument("--price-grid", type=Path, default=QUANT_DATASET_PATH)
    parser.add_argument("--links", type=Path, default=ARTICLE_LINKS_PATH)
    parser.add_argument("--articles", type=Path, default=ARTICLES_PATH)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    args = parser.parse_args()
    windows = build_windows(
        load_ticker_dates(args.price_grid), args.links, args.articles, load_trading_dates(args.calendar)
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    windows.to_csv(args.output, index=False)
    print(f"Wrote {len(windows):,} company-days to {args.output}")


if __name__ == "__main__":
    main()
