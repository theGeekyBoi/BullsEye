"""Fetch Benzinga full text for planned gaps and rebuild the BullsEye news artifacts."""

import argparse
import calendar
import csv
import hashlib
import json
import os
import shutil
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from html.parser import HTMLParser
from pathlib import Path
from time import sleep
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

import pandas as pd
import requests

from build_company_day_news_windows import build_windows
from prepare_nasdaq_article_links import verify_company_match

ROOT = Path(__file__).resolve().parents[2]
URL = "https://api.benzinga.com/api/v2/news"
GAP_STATES = {"none", "no_text", "tag_only"}

ARTICLES = "nasdaq_unique_articles_2020_2023.csv"
LINKS = "nasdaq_article_company_links_2020_2023.csv"
WINDOWS = "company_day_news_window_5session.csv"
LINK_COLUMNS = ["article_id", "ticker", "original_source_tag", "source_tag_match_type",
                "match_status", "match_reason", "review_queue"]
MATRIX = "benzinga_combined_coverage_matrix_2020_2023.csv"
MONTHLY = "benzinga_combined_coverage_monthly_2020_2023.csv"
ALIASES = {"META": ("META", "FB"), "BRK-B": ("BRK-B", "BRK.B", "BRK/B")}
PAGE_SIZE = 25
COMPANY_TOPICS = {"NVDA": "Nvidia", "LIN": "Linde", "RTX": "Raytheon"}


class BodyText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = False

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.hidden = True

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.hidden = False

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def url_key(value):
    parts = urlsplit(value)
    return (parts.hostname or "").lower().removeprefix("www.") + parts.path.lower().rstrip("/")


def body_text(value):
    parser = BodyText()
    parser.feed(value or "")
    return " ".join(" ".join(parser.parts).split())


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        yield from csv.DictReader(source)


def eligible_session(available_at, dates, closes):
    local = available_at.tz_convert("America/New_York")
    day = local.date().isoformat()
    if not (local.hour or local.minute or local.second):
        index, rule = bisect_right(dates, day), "midnight_next_session"
    elif day not in closes:
        index, rule = bisect_left(dates, day), "non_trading_day_next_session"
    elif available_at > closes[day]:
        index, rule = bisect_right(dates, day), "after_close_next_session"
    else:
        return day, "before_or_at_close"
    return (dates[index] if index < len(dates) else ""), rule


def fetch(session, key, intervals, output, max_requests, ticker_filter):
    output.mkdir(parents=True, exist_ok=True)
    calls = 0
    for interval in intervals:
        ticker, start, end = (interval[name] for name in ("ticker", "start", "end"))
        identity = hashlib.sha256(f"{ticker},{start},{end},{PAGE_SIZE},{ticker_filter},v3".encode()).hexdigest()[:16]
        legacy_identity = hashlib.sha256(f"{ticker},{start},{end},{PAGE_SIZE},v2".encode()).hexdigest()[:16]
        if ticker_filter == "tickers" and not (output / f"{identity}-00000.json").exists():
            if (output / f"{legacy_identity}-00000.json").exists():
                identity = legacy_identity
        page = 0
        previous_ids = None
        while True:
            cache = output / f"{identity}-{page:05d}.json"
            if cache.exists():
                payload = json.loads(cache.read_text(encoding="utf-8"))
            else:
                if calls >= max_requests:
                    print(f"Request budget reached after {calls} calls. Rerun to resume.")
                    return
                calls += 1
                sleep(0.15)
                try:
                    response = session.get(
                        URL, headers={"Accept": "application/json"}, timeout=25,
                        allow_redirects=False,
                        params={
                            "token": key, ticker_filter: (COMPANY_TOPICS[ticker] if ticker_filter == "topics"
                                                          else ",".join(ALIASES.get(ticker, (ticker,)))),
                            "dateFrom": start, "dateTo": end, "displayOutput": "full",
                            "sort": "created:asc", "pageSize": PAGE_SIZE, "page": page,
                        },
                    )
                    if response.status_code != 200:
                        print(f"Stopped at {ticker} {start} through {end}, page {page}, HTTP {response.status_code}.")
                        if "Retry-After" in response.headers:
                            print(f"Retry-After: {response.headers['Retry-After']}")
                        return
                    items = response.json()
                    if not isinstance(items, list) or any(not isinstance(item, dict) for item in items):
                        print(f"Unexpected API response for {ticker}, page {page}.")
                        return
                except (requests.RequestException, ValueError) as error:
                    print(f"Stopped at {ticker}, page {page}: {type(error).__name__}")
                    return
                payload = {"ticker": ticker, "start": start, "end": end, "items": items,
                           "cross_tag": ticker_filter == "topics"}
                partial = cache.with_suffix(".tmp")
                partial.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
                partial.replace(cache)
            ids = tuple(item.get("id") for item in payload["items"])
            if ids and ids == previous_ids:
                print(f"Repeated API page for {ticker}, page {page}; interval incomplete.")
                break
            yield payload
            if len(payload["items"]) < PAGE_SIZE:
                print(f"{ticker}: completed {start} through {end} in {page + 1} pages.")
                break
            previous_ids = ids
            page += 1
    print(f"Completed all request intervals using {calls} new calls.")


def cached_cross_tags(folders, targets):
    for folder in folders:
        for path in sorted(folder.glob("*.json")):
            payload = json.loads(path.read_text(encoding="utf-8"))
            for target in targets:
                items = [item for item in payload["items"] if any(
                    tag.get("name", "").upper() == target for tag in (item.get("stocks") or [])
                )]
                if items:
                    yield dict(ticker=target, start="2020-01-01", end="2023-12-31",
                               items=items, cross_tag=True)


def collect(pages, dataset, matrix, dates, closes):
    # Read only the identification columns from the large existing article file.
    fields = ["Url", "article_id", "Date", "eligible_trading_date", "Publisher"]
    existing = pd.read_csv(dataset / ARTICLES, usecols=fields, dtype=str).fillna("")
    existing_urls = {url_key(row["Url"]): row for row in existing.to_dict("records") if row["Url"]}
    existing_ids = set(existing.article_id)
    previous_links = pd.read_csv(dataset / LINKS, usecols=["ticker", "article_id"], dtype=str)
    existing_pairs = set(zip(previous_links.article_id, previous_links.ticker))
    articles, links = {}, {}
    skipped = Counter()
    added_months = Counter()
    for page in pages:
        ticker = page["ticker"]
        accepted_tags = set(ALIASES.get(ticker, (ticker,)))
        for item in page["items"]:
            tags = {tag.get("name", "").upper() for tag in (item.get("stocks") or [])}
            matching_tags = sorted(tags & accepted_tags)
            created = pd.to_datetime(item.get("created"), utc=True, errors="coerce")
            updated = pd.to_datetime(item.get("updated"), utc=True, errors="coerce")
            if pd.isna(created) or not matching_tags:
                skipped["missing_date_or_matching_ticker_tag"] += 1
                continue
            published = created.tz_convert("America/New_York")
            day = published.date().isoformat()
            month = day[:7]
            if not page["start"] <= day <= page["end"] or matrix[ticker].get(month) not in GAP_STATES:
                skipped["outside_target_gap"] += 1
                continue
            url, title = (item.get("url") or "").strip(), (item.get("title") or "").strip()
            canonical = url_key(url)
            text = body_text(item.get("body"))
            if not url.startswith(("https://", "http://")) or not title or not text:
                skipped["missing_url_title_or_body"] += 1
                continue
            reason = "benzinga_api_stock_tag_with_body"
            if page.get("cross_tag"):
                status, reason, _ = verify_company_match(
                    {"ticker": ticker, "Article_title": title, "Article": text}
                )
                if status != "accepted":
                    skipped["cross_tag_without_text_match"] += 1
                    continue
                reason = f"benzinga_cross_tag_{reason}"
            # A body updated later may contain hindsight. Delay its use to the update time.
            effective = max(created, updated) if pd.notna(updated) else created
            eligible, rule = eligible_session(effective, dates, closes)
            if not eligible or eligible[:4] not in {"2020", "2021", "2022", "2023"}:
                skipped["outside_comparison_sessions"] += 1
                continue
            article_id = hashlib.sha256(f"benzinga:{canonical}".encode()).hexdigest()[:16]
            timestamp = published.isoformat()
            rule = f"benzinga_{'updated_' if effective > created else ''}{rule}"
            candidate = {
                "article_id": article_id, "Date": timestamp, "eligible_trading_date": eligible,
                "eligibility_rule": rule, "Article_title": title, "Url": url,
                "Publisher": "Benzinga", "Author": item.get("author") or "", "Article": text,
            }
            previous = existing_urls.get(canonical)
            if previous:
                if previous["article_id"] != article_id or previous["Publisher"] != "Benzinga":
                    skipped["existing_source_article"] += 1
                    continue
                article = previous
                if article["Date"][:7] != month or not article["eligible_trading_date"]:
                    skipped["existing_metadata_mismatch"] += 1
                    continue
            elif article_id in existing_ids:
                skipped["existing_article_id"] += 1
                continue
            else:
                article = articles.setdefault(article_id, candidate)
            if (article_id, ticker) in existing_pairs or (article_id, ticker) in links:
                continue
            links[article_id, ticker] = dict(
                article_id=article_id, ticker=ticker, original_source_tag=matching_tags[0],
                source_tag_match_type="benzinga_ticker", match_status="accepted",
                match_reason=reason, review_queue=False,
            )
            added_months[ticker, month] += 1
    article_tags = defaultdict(set)
    for row in links.values():
        article_tags[row["article_id"]].add(row["original_source_tag"])
    for article_id, article in articles.items():
        article["original_source_tags"] = "|".join(sorted(article_tags[article_id]))
    return list(articles.values()), list(links.values()), added_months, dict(skipped)


def append_csv(source, destination, rows, expected_columns=None):
    with source.open(encoding="utf-8-sig", newline="") as stream:
        fields = next(csv.reader(stream))
    if expected_columns is not None and fields != expected_columns:
        raise ValueError(f"{source}: rebuild the baseline with the current article-company links schema")
    shutil.copyfile(source, destination)
    with destination.open("a", encoding="utf-8", newline="") as stream:
        csv.DictWriter(stream, fieldnames=fields, lineterminator="\n").writerows(rows)


def rebuild(args, months, matrix, articles, links, counts, dates, skipped, intervals, processed):
    args.output.mkdir(parents=True, exist_ok=True)
    monthly = pd.read_csv(args.monthly)
    coverage = monthly.set_index(["ticker", "coverage_month"])
    if not coverage.index.is_unique or set(coverage.index) != {(ticker, month) for ticker in matrix for month in months}:
        raise ValueError("Matrix and monthly audit have different keys")
    for (ticker, month), row in coverage.iterrows():
        status = "full_text" if row.full_text_records else "tag_only" if row.source_records else "none"
        original = matrix[ticker][month]
        if original != status and not (original == "no_text" and status in GAP_STATES):
            raise ValueError(f"Matrix and monthly audit disagree for {ticker} {month}")
    for key, count in counts.items():
        coverage.loc[key, ["source_records", "full_text_records"]] += count
    coverage["benzinga_full_text_added"] = coverage.get("benzinga_full_text_added", 0) + pd.Series(
        [counts[key] for key in coverage.index], index=coverage.index
    )
    coverage["has_source_records"] = coverage.source_records.gt(0)
    coverage["has_full_text_records"] = coverage.full_text_records.gt(0)
    coverage = coverage.reset_index()
    coverage.to_csv(args.output / MONTHLY, index=False)
    combined = {ticker: dict(states) for ticker, states in matrix.items()}
    for ticker, month in counts:
        combined[ticker][month] = "full_text"
    write_csv(args.output / MATRIX, ("ticker", *months), (
        dict(ticker=ticker, **states) for ticker, states in combined.items()
    ))
    before = pd.read_csv(args.dataset / WINDOWS, usecols=["ticker", "prediction_date", "article_ids"],
                         dtype=str, keep_default_na=False)
    if before.duplicated(["ticker", "prediction_date"]).any() or set(before.ticker) != set(matrix):
        raise ValueError("Company-day grid keys are invalid or use a different universe")
    append_csv(args.dataset / ARTICLES, args.output / ARTICLES, articles)
    append_csv(args.dataset / LINKS, args.output / LINKS, links, LINK_COLUMNS)
    base = build_windows(before, args.output / LINKS, args.output / ARTICLES, dates)
    base.to_csv(args.output / WINDOWS, index=False)

    # Report coverage separately from the model-facing window.
    added_pairs = {(link["ticker"], link["article_id"]) for link in links}
    article_days = sum(
        any((row.ticker, article_id) in added_pairs for article_id in row.article_ids.split(","))
        for row in base.itertuples(index=False)
    )
    newly_covered = sum(
        bool(counts[row.ticker, row.prediction_date[:7]])
        for row in base.itertuples(index=False)
    )
    write_csv(args.output / "filled_gap_months.csv", ("ticker", "month", "old_status", "new_full_text_links"), (
        dict(ticker=ticker, month=month, old_status=matrix[ticker][month], new_full_text_links=value)
        for (ticker, month), value in sorted(counts.items())
    ))
    status = dict(
        total_intervals=len(intervals), completed_intervals=processed,
        added_articles=len(articles), added_links=len(links), filled_gap_months=len(counts),
        company_days_with_added_articles=article_days,
        company_days_newly_covered=newly_covered,
        company_days_first_article=int((base.article_ids.ne("") & before.article_ids.eq("")).sum()),
        skipped=skipped,
    )
    (args.output / "summary.json").write_text(json.dumps(status, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(status, indent=2))


def apply_tables(args):
    target = args.apply_to or args.dataset
    # Fail before replacing anything if another program has a destination file open.
    for name in (ARTICLES, LINKS, WINDOWS, MATRIX, MONTHLY):
        original = target / name
        if original.exists():
            with original.open("r+b"):
                pass
    backup = args.output / "original_tables"
    backup.mkdir()
    replaced = []
    staged = []
    try:
        names = (ARTICLES, LINKS, WINDOWS, MATRIX, MONTHLY)
        for name in names:
            original = target / name
            if original.exists():
                shutil.copyfile(original, backup / name)
            candidate = target / f".{name}.benzinga.tmp"
            staged.append(candidate)
            shutil.copyfile(args.output / name, candidate)
        for candidate, name in zip(staged, names):
            os.replace(candidate, target / name)
            replaced.append(name)
    except OSError:
        for name in replaced:
            original = backup / name
            if original.exists():
                shutil.copyfile(original, target / name)
            else:
                (target / name).unlink()
        raise
    finally:
        for candidate in staged:
            candidate.unlink(missing_ok=True)


def backfill_main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("matrix", "monthly", "intervals", "calendar", "output"):
        parser.add_argument(f"--{flag}", type=Path, required=True)
    parser.add_argument("--dataset", type=Path, default=ROOT / "data/qualitative_dataset")
    parser.add_argument("--max-requests", type=int, default=200)
    parser.add_argument("--ticker-filter", choices=("tickers", "primaryTickers", "topics"), default="tickers")
    parser.add_argument("--cross-tag", action="append", default=[], metavar="TICKER")
    parser.add_argument("--cached-pages", action="append", default=[], type=Path)
    parser.add_argument("--page-cache", type=Path, help="Use a saved primary request cache instead of output/pages")
    parser.add_argument("--apply", action="store_true", help="Back up and replace all three model-facing CSVs")
    parser.add_argument("--apply-to", type=Path, help="Publish to this dataset directory instead of --dataset")
    args = parser.parse_args(argv)
    targets = {args.dataset.resolve(), (args.apply_to or args.dataset).resolve()}
    if args.output.resolve() in targets or args.max_requests < 0:
        parser.error("Use a separate output directory and a nonnegative request budget")
    if args.apply_to and not args.apply:
        parser.error("--apply-to requires --apply")
    if args.apply and (args.output / "original_tables").exists():
        parser.error("This run has already been applied. Use a new run directory for a subsequent update.")
    key = read_key() if args.max_requests else ""
    if args.max_requests and not key:
        parser.error("Set BENZINGA_API_KEY in .env")
    if args.page_cache and not args.page_cache.is_dir():
        parser.error("--page-cache must be an existing directory")
    page_cache = args.page_cache or args.output / "pages"
    months, matrix = read_matrix(args.matrix)
    if set(args.cross_tag) - matrix.keys() or any(not folder.is_dir() for folder in args.cached_pages):
        parser.error("Cross-tag targets must be matrix tickers and cached page directories must exist")
    intervals = list(read_rows(args.intervals))
    for row in intervals:
        if row["ticker"] not in matrix or date.fromisoformat(row["start"]) > date.fromisoformat(row["end"]):
            parser.error("Invalid ticker or dates in the request intervals")
        if args.ticker_filter == "topics" and row["ticker"] not in COMPANY_TOPICS:
            parser.error("Topic searches are configured for NVDA, LIN, and RTX")
    calendar = pd.read_csv(args.calendar, usecols=["date", "close_et"])
    calendar["date"] = pd.to_datetime(calendar.date, errors="raise").dt.strftime("%Y-%m-%d")
    calendar["close_et"] = pd.to_datetime(calendar.close_et, utc=True, errors="raise")
    if calendar.date.duplicated().any():
        raise ValueError("Duplicate calendar dates")
    closes = calendar.set_index("date")["close_et"].to_dict()
    dates = sorted(closes)
    finished = set()
    returned_by_interval = Counter()

    def pages(session):
        for page in fetch(session, key, intervals, page_cache, args.max_requests, args.ticker_filter):
            identity = (page["ticker"], page["start"], page["end"])
            returned_by_interval[identity] += len(page["items"])
            if len(page["items"]) < PAGE_SIZE:
                finished.add(identity)
            yield page
        yield from cached_cross_tags([*args.cached_pages, page_cache], args.cross_tag)

    with requests.Session() as session:
        articles, links, added_months, skipped = collect(pages(session), args.dataset, matrix, dates, closes)
    if args.page_cache and args.max_requests == 0 and len(finished) != len(intervals):
        parser.error("Saved pages do not cover all requested intervals")
    rebuild(args, months, matrix, articles, links, added_months, dates, skipped, intervals, len(finished))
    write_csv(
        args.output / "interval_results.csv",
        ("ticker", "start", "end", "request_complete", "articles_returned", "new_full_text_links"),
        (
            dict(ticker=ticker, start=start, end=end, request_complete=(ticker, start, end) in finished,
                 articles_returned=returned_by_interval[ticker, start, end],
                 new_full_text_links=sum(added_months[ticker, month] for month in months
                                         if start[:7] <= month <= end[:7]))
            for ticker, start, end in ((row["ticker"], row["start"], row["end"]) for row in intervals)
        ),
    )
    if args.apply and links:
        apply_tables(args)
        print(f"Updated the three qualitative tables. Originals: {args.output / 'original_tables'}")


def read_matrix(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames or reader.fieldnames[0] != "ticker":
            raise ValueError("Expected a ticker column followed by YYYY-MM columns")
        months = reader.fieldnames[1:]
        parsed = [date.fromisoformat(f"{month}-01") for month in months]
        serial = [day.year * 12 + day.month for day in parsed]
        if not serial or serial != list(range(serial[0], serial[0] + len(serial))):
            raise ValueError("Expected unique, consecutive months in chronological order")
        rows = {}
        for record in reader:
            ticker = record.pop("ticker").strip().upper()
            if not ticker or ticker in rows:
                raise ValueError(f"Blank or duplicate ticker: {ticker!r}")
            normalized = {month: str(record[month]).strip().lower() for month in months}
            if set(normalized.values()) - (GAP_STATES | {"full_text"}):
                raise ValueError(f"Unknown coverage status for {ticker}")
            rows[ticker] = normalized
    return months, rows


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def plan(months, matrix):
    gaps, intervals = [], []
    for ticker, coverage in sorted(matrix.items()):
        run = []
        for month in [*months, ""]:
            status = coverage.get(month)
            if status in GAP_STATES:
                gaps.append(dict(ticker=ticker, month=month, status=status))
                run.append(month)
                continue
            if run:
                year, number = map(int, run[-1].split("-"))
                intervals.append(dict(
                    ticker=ticker, start=f"{run[0]}-01",
                    end=f"{run[-1]}-{calendar.monthrange(year, number)[1]:02d}",
                    months=len(run), statuses="|".join(sorted({coverage[m] for m in run})),
                ))
                run.clear()
    return gaps, intervals


def plan_main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrix", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    gaps, intervals = plan(*read_matrix(args.matrix))
    write_csv(args.output / "gap_months.csv", ("ticker", "month", "status"), gaps)
    write_csv(args.output / "gap_intervals.csv", ("ticker", "start", "end", "months", "statuses"), intervals)
    print(f"{len(gaps)} gap months across {len({row['ticker'] for row in gaps})} tickers in {len(intervals)} intervals")


def read_key():
    key = os.getenv("BENZINGA_API_KEY", "").strip()
    if key:
        return key
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "BENZINGA_API_KEY":
                return value.strip().strip("\"'").strip()
    return ""


def probe(session, key, ticker, start, end, limit):
    result = {"ticker": ticker, "from": str(start), "to": str(end), "page_size": limit}
    try:
        response = session.get(
            URL,
            params={
                "token": key, "tickers": ticker, "dateFrom": str(start),
                "dateTo": str(end), "displayOutput": "full", "pageSize": limit,
            },
            headers={"Accept": "application/json"},
            timeout=20,
            allow_redirects=False,
        )
    except requests.RequestException as error:
        return {**result, "request_error": type(error).__name__}

    result["http_status"] = response.status_code
    result["limit_headers"] = {
        name: response.headers[name]
        for name in ("Retry-After", "X-RateLimit-Limit", "X-RateLimit-Remaining",
                     "X-RateLimit-Reset", "RateLimit-Policy", "RateLimit")
        if name in response.headers
    }
    if response.status_code != 200:
        return result
    try:
        items = response.json()
    except ValueError:
        return {**result, "response_error": "Expected JSON"}
    if not isinstance(items, list) or any(not isinstance(item, dict) for item in items):
        return {**result, "response_error": "Expected a list of articles"}
    return {
        **result,
        "articles_on_first_page": len(items),
        "with_body": sum(bool(str(item.get("body") or "").strip()) for item in items),
        "with_headline": sum(bool(item.get("title")) for item in items),
        "with_created_timestamp": sum(bool(item.get("created")) for item in items),
        "with_url": sum(bool(item.get("url")) for item in items),
        "with_stock_tags": sum(bool(item.get("stocks")) for item in items),
    }


def probe_main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ticker", default="NVDA")
    parser.add_argument("--start", type=date.fromisoformat, default=date(2020, 7, 1))
    parser.add_argument("--end", type=date.fromisoformat, default=date(2020, 7, 31))
    parser.add_argument("--limit", type=int, choices=range(1, 21), default=10,
                        metavar="1-20")
    args = parser.parse_args(argv)
    if args.start > args.end:
        parser.error("--start must be on or before --end")
    key = read_key()
    if not key:
        parser.exit(2, "Set BENZINGA_API_KEY in the checkout's .env file first.\n")

    yesterday = datetime.now(ZoneInfo("America/New_York")).date() - timedelta(days=1)
    with requests.Session() as session:
        recent = probe(session, key, args.ticker, yesterday - timedelta(days=6),
                       yesterday, args.limit)
        print(json.dumps({"query": "recent_control", **recent}, indent=2))
        if recent.get("http_status") in {401, 403, 429} or "request_error" in recent:
            return 1
        historical = probe(session, key, args.ticker, args.start, args.end, args.limit)
        print(json.dumps({"query": "historical_gap", **historical}, indent=2))
    return int(any(result.get("http_status") not in {200, 404} or "response_error" in result
                   for result in (recent, historical)))

def inspect_main(argv):
    parser = argparse.ArgumentParser(description="Show Benzinga articles used for one forecast.")
    parser.add_argument("--ticker", required=True)
    parser.add_argument("--date", required=True, type=date.fromisoformat)
    parser.add_argument("--limit", default=3, type=int, choices=range(1, 11), metavar="1-10")
    parser.add_argument("--full-text", action="store_true")
    args = parser.parse_args(argv)
    dataset = ROOT / "data/qualitative_dataset"
    ticker, day = args.ticker.upper(), args.date.isoformat()
    # Full article bodies may exceed the default parser field limit.
    csv.field_size_limit(10_000_000)
    window = next((r for r in read_rows(dataset / WINDOWS)
                   if r["ticker"] == ticker and r["prediction_date"] == day), None)
    if window is None:
        parser.exit(1, f"No company-day for {ticker} on {day}.\n")
    ids = set(filter(None, window["article_ids"].split(",")))
    benzinga_links = {
        r["article_id"]: r for r in read_rows(dataset / LINKS)
        if r["ticker"] == ticker and r["article_id"] in ids and
        r["source_tag_match_type"] == "benzinga_ticker" and r["match_status"] == "accepted"
    }
    print(f"{ticker} {day}: {len(ids)} eligible articles, {len(benzinga_links)} Benzinga")
    if not benzinga_links:
        return
    remaining = min(args.limit, len(benzinga_links))
    for article in read_rows(dataset / ARTICLES):
        if article["article_id"] not in benzinga_links:
            continue
        body = article["Article"]
        print(f"\n{article['article_id']}  {article['Article_title']}")
        print(f"Published {article['Date']} | Eligible {article['eligible_trading_date']}")
        print(article["Url"])
        print(body if args.full_text else body[:400] + ("…" if len(body) > 400 else ""))
        remaining -= 1
        if remaining == 0:
            break
    if remaining:
        parser.exit(1, "One or more selected article IDs have no article row.\n")


def main():
    args = sys.argv[1:]
    if not args or args == ["--help"] or args == ["-h"]:
        print("Commands: plan (list coverage gaps), probe (sample access), backfill (fetch and rebuild), inspect (read a saved window).")
        print("Use the command followed by --help for its arguments.")
        return
    command = {"plan": plan_main, "probe": probe_main, "backfill": backfill_main,
               "inspect": inspect_main}.get(args[0])
    if command:
        return command(args[1:])
    # Also accept the original backfill invocation with flags directly.
    return backfill_main(args)


if __name__ == "__main__":
    raise SystemExit(main())
