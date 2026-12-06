import requests
from pathlib import Path
p=Path("data_local/news_backfill")
sources={
 "headlines.parquet":"https://huggingface.co/datasets/ashraq/financial-news/resolve/refs%2Fconvert%2Fparquet/default/train/0000.parquet",
 "sc454k.parquet":"https://huggingface.co/datasets/nbettencourt/SC454k/resolve/main/SC454k_cleaned.parquet",
}
from concurrent.futures import ThreadPoolExecutor
def download(item):
 name,url=item
 with requests.get(url,stream=True,timeout=(15,60)) as r:
  r.raise_for_status()
  with (p/(name+".part")).open("wb") as f:
   for b in r.iter_content(1024*1024): f.write(b)
 (p/(name+".part")).replace(p/name)
 print(name,(p/name).stat().st_size,flush=True)
with ThreadPoolExecutor(max_workers=2) as ex: list(ex.map(download,sources.items()))
