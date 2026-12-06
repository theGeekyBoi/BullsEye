"""Cache as-of inputs without loading reserved-test target values."""
from __future__ import annotations
import argparse
import html
import re
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from scipy import sparse
from price_only_v2.features import feature_matrix, windows
from .common import ROOT, CACHE, OUT, KEYS, digest, event, write_json

PRICE = ROOT / 'data_local/price_current_50_2017_2023.csv'
NEWS = ROOT / 'data/qualitative_dataset'


def normalize_title(text):
    return re.sub(r'\s+', ' ', html.unescape(str(text))).strip()


def prepare():
    CACHE.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    source_manifest = PRICE.with_suffix('.manifest.json')
    manifest = __import__('json').loads(source_manifest.read_text())
    if digest(PRICE) != manifest['output_sha256']:
        raise ValueError('Rebuilt price snapshot differs from its recorded hash')
    columns = pd.read_csv(PRICE, nrows=0).columns
    frame = pd.read_csv(PRICE, usecols=[c for c in columns if not c.startswith('target_')])
    frame = frame.sort_values(['prediction_date', 'ticker']).reset_index(drop=True)
    companies = set(pd.read_csv(ROOT/'CURRENT_COMPANIES.csv').ticker)
    if set(frame.ticker) != companies or frame.duplicated(KEYS).any():
        raise ValueError('Price universe or keys invalid')
    company, market = windows(frame)
    x, names = feature_matrix(company, market, frame.sector, 30, True, False)
    trend = .05 * (company[:, -1, 3]/company[:, -5, 0] - market[:, -1, 3]/market[:, -5, 0])
    meta = frame[['ticker', 'prediction_date', 'entry_date', 'exit_date', 'sector']].copy()
    joblib.dump({'meta': meta, 'x': x, 'names': names, 'trend': trend}, CACHE/'price_inputs.joblib')
    # nrows prevents even parsing reserved 2022-23 outcomes during development.
    ndev = sum(manifest['rows_by_year'][str(y)] for y in range(2017, 2022))
    dev = pd.read_csv(PRICE, nrows=ndev, usecols=KEYS+['target_excess_return'])
    if dev.prediction_date.str[:4].astype(int).max() != 2021:
        raise ValueError('Development target read crossed the test boundary')
    dev.to_parquet(CACHE/'development_targets.parquet', index=False)
    grid = meta.loc[meta.prediction_date.between('2020-01-01','2023-12-31')].reset_index(drop=True)
    grid['row_id'] = np.arange(len(grid))
    news = pd.read_csv(NEWS/'company_day_news_window_5session.csv', dtype=str, keep_default_na=False)
    if news.duplicated(KEYS).any(): raise ValueError('Duplicate news keys')
    grid = grid.merge(news, on=KEYS, how='left', validate='one_to_one')
    grid['article_ids'] = grid.article_ids.fillna('')
    cols = ['article_id','Date','eligible_trading_date','Article_title','Article','Url','Publisher']
    catalog = []
    for chunk in pd.read_csv(NEWS/'nasdaq_unique_articles_2020_2023.csv', usecols=cols,
                             dtype=str, keep_default_na=False, chunksize=4096):
        chunk['has_body'] = ~chunk.Article.str.strip().str.casefold().isin(['','nan','none','null','0'])
        chunk['headline'] = chunk.Article_title.map(normalize_title)
        catalog.append(chunk.drop(columns=['Article','Article_title']))
    catalog = pd.concat(catalog, ignore_index=True)
    if catalog.article_id.duplicated().any(): raise ValueError('Duplicate article IDs')
    refs = grid.loc[grid.article_ids.ne(''), KEYS+['row_id','article_ids']].copy()
    refs['article_id'] = refs.pop('article_ids').str.split(',')
    refs = refs.explode('article_id').merge(catalog, on='article_id', how='left', validate='many_to_one')
    if refs.eligible_trading_date.isna().any() or (refs.eligible_trading_date > refs.prediction_date).any():
        raise ValueError('Unknown article or future article in input')
    # Five-session ages are based on the existing price calendar, never calendar days.
    sessions = pd.Index(meta.prediction_date.unique()).sort_values()
    refs['age'] = sessions.get_indexer(refs.prediction_date) - sessions.get_indexer(refs.eligible_trading_date)
    if refs.age.lt(0).any() or refs.age.gt(4).any(): raise ValueError('Article outside five-session input')
    before = len(refs)
    refs = refs.loc[refs.has_body & refs.headline.str.len().ge(6)].copy()
    refs['normalized'] = refs.headline.str.casefold()
    refs = refs.drop_duplicates(['row_id','normalized'])
    docs = refs[['normalized','headline']].drop_duplicates('normalized').sort_values('normalized').reset_index(drop=True)
    docs['doc_id'] = np.arange(len(docs))
    refs = refs.merge(docs[['normalized','doc_id']], on='normalized', validate='many_to_one')
    counts = np.bincount(refs.row_id, minlength=len(grid))
    weights = 1.0 / counts[refs.row_id.to_numpy()]
    aggregation = sparse.csr_matrix((weights,(refs.row_id,refs.doc_id)),shape=(len(grid),len(docs)))
    sparse.save_npz(CACHE/'article_aggregation.npz', aggregation)
    docs[['doc_id','headline']].to_parquet(CACHE/'headlines.parquet', index=False)
    refs[['row_id','doc_id','age','article_id','Date','eligible_trading_date','headline','Url','Publisher']].to_parquet(CACHE/'article_references.parquet',index=False)
    grid.drop(columns=['article_ids']).assign(news_count=counts, news_eligible=counts>0).to_parquet(CACHE/'news_grid.parquet',index=False)
    refs.groupby('row_id').age.min().reindex(range(len(grid))).fillna(5).to_numpy().astype('float32').tofile(CACHE/'latest_news_age.f32')
    coverage = grid[KEYS].assign(news_count=counts,news_eligible=counts>0)
    coverage.to_csv(OUT/'news_eligibility.csv',index=False)
    coverage['year'] = coverage.prediction_date.str[:4]
    by_year = coverage.groupby('year').agg(company_days=('ticker','size'),covered_days=('news_eligible','sum'),companies=('ticker','nunique'))
    by_year['coverage_fraction'] = by_year.covered_days/by_year.company_days
    by_year.to_csv(OUT/'dataset_coverage.csv')
    write_json(OUT/'data_manifest.json', {'price_sha256':digest(PRICE),'news_sha256':digest(NEWS/'company_day_news_window_5session.csv'),
        'articles_sha256':digest(NEWS/'nasdaq_unique_articles_2020_2023.csv'), 'price_input_rows':len(frame),
        'news_grid_rows':len(grid),'unique_normalized_headlines':len(docs), 'article_window_occurrences_before_filter':before,
        'usable_deduplicated_occurrences':len(refs),'duplicate_or_unusable_occurrences_removed':before-len(refs),
        'article_catalog_rows':len(catalog),'price_feature_count':x.shape[1], 'volume_used':False,
        'news_definition':'usable body and nonempty headline; exact normalized headline deduplication inside each window',
        'test_targets_loaded':False, 'source_price_manifest':manifest})
    event('prepare','Cached audited inputs; reserved-test targets not loaded', headlines=len(docs),news_rows=len(grid),price_features=x.shape[1])


if __name__ == '__main__': prepare()
