import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

file = Path('work/fnspid_audit/external_linked_prefix.csv')
stats = defaultdict(lambda: {'total': 0, 'years': Counter(), 'body': 0, 'timed': 0, 'earliest': '9999', 'latest': ''})
all_rows=0
linked_rows=0
empty_at=None
with file.open('r',encoding='utf-8-sig',errors='replace',newline='') as f:
    reader=csv.DictReader(f)
    for row in reader:
        all_rows += 1
        sym=(row.get('Stock_symbol') or '').strip()
        if not sym:
            if empty_at is None:
                empty_at=all_rows
            continue
        linked_rows += 1
        s=stats[sym]
        date=(row.get('Date') or '')[:10]
        s['total'] += 1
        s['years'][date[:4]] += 1
        s['body'] += bool((row.get('Article') or '').strip())
        s['timed'] += bool(row.get('Date') and ' 00:00:00 ' not in row['Date'])
        s['earliest'] = min(s['earliest'], date)
        s['latest'] = max(s['latest'], date)

out={sym:{**s,'years':dict(s['years'])} for sym,s in stats.items()}
Path('work/fnspid_audit/external_audit.json').write_text(json.dumps({'file_bytes':file.stat().st_size,'rows_read':all_rows,'linked_rows':linked_rows,'first_empty_row':empty_at,'symbols':out},indent=2),encoding='utf-8')
print('rows',all_rows,'linked',linked_rows,'first_empty',empty_at,'symbols',len(out))
prices=json.loads(Path('work/fnspid_audit/price_audit.json').read_text(encoding='utf-8'))
for p in prices:
    if p.get('last_date','')<'2023-12-01' or p.get('first_date','')>'2017-01-03':
        continue
    s=out.get(p['ticker'],{})
    years=s.get('years',{})
    print(p['ticker'],s.get('total',0),sum(years.get(str(y),0) for y in range(2017,2021)),sum(years.get(str(y),0) for y in range(2021,2024)),s.get('body',0),s.get('earliest',''),s.get('latest',''))
