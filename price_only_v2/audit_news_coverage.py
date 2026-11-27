"""Audit story references and usable full text without reading price outcomes."""

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from fusion.combine import KEYS, read_article_catalog, resolve_windows

NEWS_DIR = Path("data/qualitative_dataset")


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def audit(args):
    news = pd.read_csv(args.news, usecols=KEYS + ["article_ids"], dtype=str, keep_default_na=False)
    price = pd.read_csv(args.price_grid, usecols=KEYS, dtype=str)
    tickers = set(pd.read_csv(args.summary, usecols=["ticker"]).ticker)
    if set(news.ticker) != tickers or set(price.ticker) != tickers:
        raise ValueError("News, price, and summary ticker lists disagree")
    if news.duplicated(KEYS).any() or price.duplicated(KEYS).any():
        raise ValueError("Duplicate company-day key")
    if not pd.MultiIndex.from_frame(news[KEYS]).sort_values().equals(
        pd.MultiIndex.from_frame(price[KEYS]).sort_values()
    ):
        raise ValueError("News and price company-day grids differ")

    catalog = read_article_catalog(args.articles)
    refs = resolve_windows(news, catalog)
    links = pd.read_csv(args.links, usecols=["ticker", "article_id", "match_status"], dtype=str)
    accepted = links.loc[links.match_status.eq("accepted"), ["ticker", "article_id"]].drop_duplicates()
    accepted = accepted.merge(catalog[["article_id", "Date"]], on="article_id", how="left",
                              validate="many_to_one", indicator=True)
    if not accepted._merge.eq("both").all():
        raise ValueError("An accepted article-company link refers to an unknown article")
    matched = refs.merge(accepted[["ticker", "article_id"]], on=["ticker", "article_id"],
                         how="left", validate="many_to_one", indicator=True)
    if not matched._merge.eq("both").all():
        raise ValueError("A window contains an unaccepted article-company link")
    if args.calendar:
        dates = pd.to_datetime(pd.read_csv(args.calendar, usecols=["date"]).date, errors="raise")
        sessions = pd.Index(dates.sort_values().dt.strftime("%Y-%m-%d"))
        if not sessions.is_unique:
            raise ValueError("Trading calendar has duplicate sessions")
        prediction = sessions.get_indexer(refs.prediction_date)
        eligible = sessions.get_indexer(refs.eligible_trading_date)
        if ((prediction < 0) | (eligible < 0) | (prediction - eligible < 0)
                | (prediction - eligible > 4)).any():
            raise ValueError("An article falls outside its five trading session window")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    news = news.loc[news.prediction_date.between("2020-01-01", "2023-12-31")].copy()
    news["year"] = news.prediction_date.str[:4]
    usable = pd.MultiIndex.from_frame(refs.loc[refs.has_body, KEYS])
    news["has_usable_body"] = pd.MultiIndex.from_frame(news[KEYS]).isin(usable)
    news["news_count"] = news.article_ids.map(lambda ids: ids.count(",") + 1 if ids else 0)
    summary = news.groupby(["ticker", "year"]).agg(
        rows=("ticker", "size"),
        coverage_days=("has_usable_body", "sum"),
        days_with_articles=("news_count", lambda values: values.gt(0).sum()),
        total_article_links=("news_count", "sum"),
    )
    summary.to_csv(args.output.with_name("news_coverage_by_ticker_year.csv"))
    by_year = summary.groupby("year").sum()
    covered = summary.coverage_days.groupby(level="ticker").sum().gt(0)
    covered_2021 = summary.coverage_days.xs("2021", level="year").gt(0)
    accepted["year"] = accepted.Date.str[:4]
    accepted.groupby(["ticker", "year"]).size().rename("accepted_article_links").to_csv(
        args.output.with_name("accepted_news_links_by_ticker_year.csv")
    )
    report = {
        "news_table_sha256": sha256(args.news),
        "company_count": len(tickers),
        "exact_price_news_company_day_grid": True,
        "full_text_coverage_definition": "At least one eligible story with a usable body on the prediction date",
        "by_year": by_year.to_dict(orient="index"),
        "tickers_with_any_full_text_coverage_2020_2023": int(covered.sum()),
        "tickers_with_any_full_text_coverage_2021": int(covered_2021.sum()),
        "tickers_never_covered_2020_2023": sorted(covered.index[~covered]),
        "tickers_not_covered_in_2021": sorted(covered_2021.index[~covered_2021]),
        "article_link_check": {
            "links_sha256": sha256(args.links),
            "articles_sha256": sha256(args.articles),
            "accepted_article_company_pairs": len(accepted),
            "referenced_article_company_occurrences": len(refs),
            "all_references_accepted": True,
            "five_session_timing_verified": bool(args.calendar),
        },
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Exact grid for {len(tickers)} tickers; usable text for "
          f"{covered_2021.sum()} in 2021 and {covered.sum()} in 2020–2023")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--news", type=Path, default=NEWS_DIR / "company_day_news_window_5session.csv")
    parser.add_argument("--articles", type=Path, default=NEWS_DIR / "nasdaq_unique_articles_2020_2023.csv")
    parser.add_argument("--links", type=Path, default=NEWS_DIR / "nasdaq_article_company_links_2020_2023.csv")
    parser.add_argument("--price-grid", type=Path,
                        default=Path("data/quantitative_dataset/quant_dataset_30day.csv"))
    parser.add_argument("--summary", type=Path,
                        default=Path("data/quantitative_dataset/dataset_summary.csv"))
    parser.add_argument("--calendar", type=Path, help="Check the full five-session age against this calendar")
    parser.add_argument("--output", type=Path,
                        default=Path("data_local/news_audit/news_coverage_audit.json"))
    audit(parser.parse_args())


if __name__ == "__main__":
    main()
