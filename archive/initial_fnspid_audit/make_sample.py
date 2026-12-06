import csv
import io
import json
import zipfile
import urllib.request
from collections import Counter
from pathlib import Path

symbols=['AMD','WFC','MRK','XOM','WMT','CAT','DIS','NEE']
months={'2019':'2019-06','2021':'2021-06','2023':'2023-06'}
news_years=set(months)
price_zip=Path('work/fnspid_audit/full_history.zip')
news_audit={x['ticker']:x for x in json.loads(Path('work/fnspid_audit/news_audit.json').read_text(encoding='utf-8'))}
news_url='https://huggingface.co/datasets/Zihan1004/FNSPID/resolve/main/Stock_news/nasdaq_exteral_data.csv?download=true'
csv.field_size_limit(10000000)

price_rows=[]
with zipfile.ZipFile(price_zip) as z:
    for symbol in symbols+['SPY']:
        with z.open(f'full_history/{symbol}.csv') as f:
            text=f.read().decode('utf-8-sig','replace').replace('\r\r\n','\n')
        rows=list(csv.DictReader(io.StringIO(text)))
        for year,month in months.items():
            selected=sorted((r for r in rows if r['date'].startswith(month)),key=lambda r:r['date'])[:5]
            for row in selected:
                price_rows.append({'ticker':symbol,**row})

news_rows=[]
for symbol in symbols:
    item=news_audit[symbol]
    start=item['news_start_byte'];end=item['news_end_byte']-1
    req=urllib.request.Request(news_url,headers={'Range':f'bytes={start}-{end}','Accept-Encoding':'identity'})
    selected=Counter()
    with urllib.request.urlopen(req,timeout=90) as response:
        stream=io.TextIOWrapper(response,encoding='utf-8',errors='replace',newline='')
        for row in csv.reader(stream):
            if len(row)<8 or row[3]!=symbol:
                continue
            year=row[1][:4]
            if year in news_years and selected[year]<2:
                news_rows.append({'Date':row[1],'Article_title':row[2],'Stock_symbol':row[3],'Url':row[4],'Publisher':row[5],'Author':row[6],'Article':row[7]})
                selected[year]+=1
            if all(selected[y]>=2 for y in news_years):
                break
    print(symbol,dict(selected),flush=True)

def csv_bytes(rows,fields):
    buffer=io.StringIO(newline='')
    writer=csv.DictWriter(buffer,fields);writer.writeheader();writer.writerows(rows)
    return buffer.getvalue().encode('utf-8-sig')

readme='''BullsEye small FNSPID audit sample\n\nSource: https://huggingface.co/datasets/Zihan1004/FNSPID\nDownloaded: October 13, 2026\n\nThis deliberately small sample has eight companies from different business areas plus SPY benchmark prices. Price rows show five June trading sessions in 2019, 2021, and 2023. News rows include up to two full-text Nasdaq records for each company in those three years. The sample is for checking columns, timing, text availability, and parsing; it is not a training dataset.\n\nThe complete news files are large and publication times often appear as 00:00:00 UTC. Treat those times conservatively until verified. Do not publish the sample article text in the public GitHub repository without confirming redistribution rights.\n'''
out=Path('outputs/BullsEye_FNSPID_sample.zip')
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as z:
    z.writestr('README.txt',readme)
    z.writestr('prices_sample.csv',csv_bytes(price_rows,['ticker','date','volume','open','high','low','close','adj close']))
    z.writestr('nasdaq_news_sample.csv',csv_bytes(news_rows,['Date','Article_title','Stock_symbol','Url','Publisher','Author','Article']))
print(out,'price rows',len(price_rows),'news rows',len(news_rows),'bytes',out.stat().st_size)
