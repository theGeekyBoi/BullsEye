"""Restore frozen prices or explicitly fetch the large public training sources."""
import argparse
import gzip
import json
import shutil
from pathlib import Path
import requests
from .common import ROOT,OUT,digest,write_json,event

SOURCES={
    'All_external.csv':'https://huggingface.co/datasets/Zihan1004/FNSPID/resolve/main/Stock_news/All_external.csv',
    'headlines.parquet':'https://huggingface.co/datasets/ashraq/financial-news/resolve/refs%2Fconvert%2Fparquet/default/train/0000.parquet',
}


def record():
    records={}
    for name,url in SOURCES.items():
        path=ROOT/'data_local/news_backfill'/name
        records[name]={'url':url,'bytes':path.stat().st_size,'sha256':digest(path)}
    write_json(OUT/'raw_source_manifest.json',records)
    event('provenance','Recorded exact hashes and public download URLs for earlier raw news sources')


def restore(download_news=False):
    source=ROOT/'data/reproducibility/improvement'
    manifest=json.loads((source/'manifest.json').read_text())
    for name,record in manifest.items():
        target=ROOT/'data_local'/name;target.parent.mkdir(exist_ok=True)
        if not target.exists():
            compressed=source/(name+'.gz')
            if digest(compressed)!=record['compressed_sha256']: raise ValueError('Compressed source hash mismatch')
            with gzip.open(compressed,'rb') as a,target.open('wb') as b: shutil.copyfileobj(a,b)
        if digest(target)!=record['sha256']: raise ValueError('Existing local source differs from frozen run: '+name)
    if download_news:
        expected=json.loads((OUT/'raw_source_manifest.json').read_text())
        dest=ROOT/'data_local/news_backfill';dest.mkdir(parents=True,exist_ok=True)
        for name,record in expected.items():
            target=dest/name
            if not target.exists():
                temporary=dest/(name+'.download')
                with requests.get(record['url'],stream=True,timeout=(20,90)) as response:
                    response.raise_for_status()
                    with temporary.open('wb') as f:
                        for chunk in response.iter_content(2**20): f.write(chunk)
                if digest(temporary)!=record['sha256']: raise ValueError('Public source changed; retained download for audit: '+name)
                temporary.replace(target)
            elif digest(target)!=record['sha256']: raise ValueError('Local raw news source changed: '+name)
    event('restore','Restored hash-checked price sources',download_news=download_news)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--record',action='store_true');p.add_argument('--download-news',action='store_true');a=p.parse_args()
    record() if a.record else restore(a.download_news)
