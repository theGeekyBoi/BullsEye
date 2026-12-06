import csv
import json
from pathlib import Path

root=Path('work/fnspid_audit')
prices=json.loads((root/'price_audit.json').read_text(encoding='utf-8'))
nas={x['ticker']:x for x in json.loads((root/'news_audit.json').read_text(encoding='utf-8'))}
ext=json.loads((root/'external_audit.json').read_text(encoding='utf-8'))['symbols']
rows=[]
for p in prices:
    if p.get('last_date','')<'2023-12-01' or p.get('first_date','')>'2017-01-03':
        continue
    symbol=p['ticker']
    n=nas.get(symbol,{})
    e=ext.get(symbol,{})
    ny=n.get('year_counts',{})
    ey=e.get('years',{})
    row={
        'ticker':symbol,
        'sector':p['sector'].replace(' extra',''),
        'price_rows_2017_2023':p.get('rows_2017_2023',0),
        'price_last_date':p.get('last_date',''),
        'nasdaq_news_2017_2020':sum(ny.get(str(y),0) for y in range(2017,2021)),
        'external_headlines_2017_2020':sum(ey.get(str(y),0) for y in range(2017,2021)),
        'all_news_2017_2020':sum(ny.get(str(y),0)+ey.get(str(y),0) for y in range(2017,2021)),
        'news_2021':ny.get('2021',0)+ey.get('2021',0),
        'news_2022_2023':sum(ny.get(str(y),0)+ey.get(str(y),0) for y in (2022,2023)),
        'nasdaq_total':n.get('parsed_rows',n.get('news_rows',0)),
        'nasdaq_body_rate': round(n.get('body_count',0)/max(1,n.get('parsed_rows',0)),3),
        'nasdaq_midnight_rate':round(n.get('midnight_count',0)/max(1,n.get('parsed_rows',0)),3),
    }
    rows.append(row)

fields=list(rows[0])
with (root/'candidate_coverage.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fields);w.writeheader();w.writerows(rows)
eligible=[r for r in rows if r['all_news_2017_2020']>=300 and r['news_2021']>=50 and r['news_2022_2023']>=100]
print('full price',len(rows),'news thresholds',len(eligible))
for r in rows:
    print(r['sector'][:9].ljust(9),r['ticker'].ljust(5),str(r['all_news_2017_2020']).rjust(5),str(r['nasdaq_news_2017_2020']).rjust(5),str(r['news_2021']).rjust(5),str(r['news_2022_2023']).rjust(5),r['nasdaq_body_rate'])
