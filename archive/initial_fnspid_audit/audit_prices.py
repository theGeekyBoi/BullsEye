import csv
import io
import json
import zipfile
from collections import Counter
from pathlib import Path

PRICE_ZIP = Path('work/fnspid_audit/full_history.zip')

CANDIDATES = {
    'Technology': 'AAPL MSFT NVDA AMD INTC CSCO ORCL ADBE CRM IBM QCOM TXN AMAT',
    'Financial services': 'JPM BAC WFC C GS MS V MA AXP BLK PNC USB',
    'Health care': 'JNJ PFE MRK ABBV UNH CVS AMGN GILD BMY LLY ABT MDT',
    'Energy': 'XOM CVX COP SLB EOG MPC PSX OXY HAL VLO',
    'Consumer': 'AMZN WMT COST HD MCD NKE SBUX TGT LOW PG KO PEP',
    'Industrial': 'CAT DE GE BA UPS HON MMM LMT UNP',
    'Communication': 'GOOGL DIS NFLX CMCSA VZ T TMUS',
    'Technology extra': 'MU PYPL INTU NOW HPQ',
    'Financial services extra': 'SCHW BK COF SPGI CME ICE AIG',
    'Health care extra': 'TMO DHR ISRG SYK REGN ZTS HUM CI',
    'Consumer extra': 'DG KR TJX F GM TSLA',
    'Industrial extra': 'GD FDX ETN EMR',
    'Communication extra': 'GOOG CHTR EA',
    'Utilities': 'NEE DUK SO EXC AEP D',
}

rows = []
with zipfile.ZipFile(PRICE_ZIP) as z:
    names = set(z.namelist())
    for sector, tickers in CANDIDATES.items():
        for ticker in tickers.split():
            name = f'full_history/{ticker}.csv'
            item = {'ticker': ticker, 'sector': sector, 'price_file': name in names}
            if item['price_file']:
                with z.open(name) as f:
                    raw = f.read().decode('utf-8-sig', 'replace').replace('\r\r\n','\n')
                recs = list(csv.DictReader(io.StringIO(raw)))
                years = Counter(r['date'][:4] for r in recs if 'date' in r)
                item.update({
                    'rows': len(recs),
                    'first_date': min((r['date'] for r in recs), default=''),
                    'last_date': max((r['date'] for r in recs), default=''),
                    'rows_2017_2023': sum(years[str(y)] for y in range(2017, 2024)),
                    'year_counts': {str(y): years[str(y)] for y in range(2017, 2024)},
                    'missing_open': sum(not r.get('open') for r in recs if '2017' <= r['date'][:4] <= '2023'),
                    'missing_close': sum(not r.get('close') for r in recs if '2017' <= r['date'][:4] <= '2023'),
                    'missing_adj_close': sum(not r.get('adj close') for r in recs if '2017' <= r['date'][:4] <= '2023'),
                })
            rows.append(item)

out = Path('work/fnspid_audit/price_audit.json')
out.write_text(json.dumps(rows, indent=2), encoding='utf-8')
for row in rows:
    print(row['sector'], row['ticker'], row.get('first_date','NO FILE'),row.get('last_date',''),row.get('rows_2017_2023',0),row.get('missing_open',0),row.get('missing_close',0),row.get('missing_adj_close',0))
