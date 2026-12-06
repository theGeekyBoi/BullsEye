"""Bounded public Yahoo-news archive slice for later coverage, not outcomes."""
import csv
import json
import re
import sys
import time
import ast
import requests
import pandas as pd
from .common import ROOT,CACHE,OUT,event,write_json,digest

REVISION='321ec6a1673905bd2444c18992939ba1ab2e09b8'
URL=f'https://huggingface.co/datasets/edaschau/financial_news/resolve/{REVISION}/yfin.csv?download=true'
SIZE=24311796355
LIMIT=1024**3


def aliases():
    # Read the existing literal map without importing scripts with local-path assumptions.
    tree=ast.parse((ROOT/'processing/qualitative_prep/prepare_nasdaq_article_links.py').read_text())
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='COMPANY_ALIASES' for t in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError('Company alias map missing')


def patterns():
    result={}
    for ticker,names in aliases().items():
        names=[n for n in names if n not in ['meta','warren buffett','amex']]
        if ticker=='META': names=['facebook','meta platforms']
        tokens=[r'\b'+re.escape(n)+r'(?:s|\x27s)?\b' for n in names]
        tokens.append(r'\$'+re.escape(ticker)+r'\b')
        result[ticker]=re.compile('|'.join(tokens),re.I)
    return result


def collect():
    raw=CACHE/'later_news_tail.csv.part'
    if not raw.exists() or raw.stat().st_size!=LIMIT:
        start=SIZE-LIMIT;last=SIZE-1;started=time.monotonic();downloaded=0
        with requests.get(URL,headers={'Range':f'bytes={start}-{last}'},stream=True,timeout=(20,60)) as response:
            response.raise_for_status()
            if response.status_code!=206 or not response.headers.get('Content-Range','').startswith(f'bytes {start}-'):
                raise ValueError('Server did not honor the bounded archive range')
            with raw.open('wb') as f:
                for chunk in response.iter_content(1024*1024):
                    downloaded+=len(chunk)
                    if downloaded>LIMIT: raise ValueError('Download budget exceeded')
                    f.write(chunk)
                    if downloaded%(128*1024*1024)==0: print(f'Later archive {downloaded/1e6:.0f} MB ({time.monotonic()-started:.0f}s)',flush=True)
        event('data','Downloaded bounded public later-news slice',bytes=downloaded,seconds=time.monotonic()-started)
    # Range begins inside a record. Align to the next Yahoo URL at a physical line start.
    with raw.open('rb') as f:
        prefix=f.read(16*1024*1024)
    boundary=re.search(br'\nhttps://finance\.yahoo\.com/[^\r\n,]+,',prefix)
    if not boundary: raise ValueError('Cannot locate a complete CSV record boundary')
    offset=boundary.start()+1
    patterns_by_ticker=patterns();rows=[];total=0;malformed=0
    csv.field_size_limit(50_000_000)
    fields=['url','publication','tags','author','publisher','source_url','headline','body']
    with raw.open('rb') as binary:
        binary.seek(offset)
        import io
        reader=csv.reader(io.TextIOWrapper(binary,encoding='utf-8',errors='replace',newline=''))
        for row in reader:
            total+=1
            if len(row)!=8: malformed+=1;continue
            record=dict(zip(fields,row));date=record['publication']
            if not ('2024-01-01'<=date[:10]<='2025-12-31'): continue
            title=record['headline']
            matches=[t for t,pattern in patterns_by_ticker.items() if pattern.search(title)]
            if not matches: continue
            for ticker in matches:
                rows.append({'ticker':ticker,'publication':date,'headline':title,'url':record['url'],
                    'publisher':record['publisher'],'body':record['body'][:15000],'source':'public_yahoo_archive'})
    data=pd.DataFrame(rows).drop_duplicates(['ticker','url'])
    data.to_parquet(CACHE/'later_news.parquet',index=False)
    by_month=data.groupby(data.publication.str[:7]).agg(articles=('ticker','size'),companies=('ticker','nunique'))
    by_month.to_csv(OUT/'later_news_coverage.csv')
    write_json(OUT/'later_news_manifest.json',{'dataset':'edaschau/financial_news',
        'dataset_revision':REVISION,
        'url':'https://huggingface.co/datasets/edaschau/financial_news','slice_start':SIZE-LIMIT,
        'slice_bytes':LIMIT,'slice_sha256':digest(raw),'complete_records':total,'malformed_rows_skipped':malformed,
        'matched_company_articles':len(data),'headlines_require_explicit_company_name':True,
        'source_coverage_is_partial':True,'dates_selected_by_coverage_only':True})
    event('data','Extracted later company-specific news; no stock outcomes used',articles=len(data),coverage=by_month.to_dict('index'))


if __name__=='__main__': collect()
