"""Stream selected FNSPID news byte ranges to count coverage; do not store article text."""

import csv
import io
import json
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

URL='https://huggingface.co/datasets/Zihan1004/FNSPID/resolve/main/Stock_news/nasdaq_exteral_data.csv?download=true'
csv.field_size_limit(10000000)
path=Path('work/fnspid_audit/news_audit.json')
items=json.loads(path.read_text(encoding='utf-8'))

def audit(item):
    sym=item['ticker']
    start=item['news_start_byte']
    end=item['news_end_byte']-1
    req=urllib.request.Request(URL,headers={'Range':f'bytes={start}-{end}','Accept-Encoding':'identity'})
    years=Counter()
    bodies=0
    midnight=0
    matched=0
    with urllib.request.urlopen(req,timeout=90) as response:
        stream=io.TextIOWrapper(response,encoding='utf-8',errors='replace',newline='')
        for row in csv.reader(stream):
            if len(row)<8 or row[3]!=sym:
                continue
            matched+=1
            years[row[1][:4]]+=1
            bodies+=bool(row[7].strip())
            midnight+=' 00:00:00 ' in row[1]
    return {'ticker':sym,'parsed_rows':matched,'year_counts':dict(years),'body_count':bodies,'midnight_count':midnight}

todo=[item for item in items if item.get('news_rows',0)>0 and 'year_counts' not in item]
with ThreadPoolExecutor(max_workers=5) as pool:
    fs={pool.submit(audit,item):item for item in todo}
    for f in as_completed(fs):
        item=fs[f]
        try:
            result=f.result()
            item.update({k:v for k,v in result.items() if k!='ticker'})
            print(item['ticker'],item['parsed_rows'],sum(item['year_counts'].get(str(y),0) for y in range(2017,2021)),item['body_count'],flush=True)
        except Exception as e:
            item['stream_error']=str(e)
            print(item['ticker'],'ERROR',str(e),flush=True)
    path.write_text(json.dumps(items,indent=2),encoding='utf-8')
