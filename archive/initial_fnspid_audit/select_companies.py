import csv
from pathlib import Path

names = {
    'AMD': 'Advanced Micro Devices', 'INTC': 'Intel', 'ADBE': 'Adobe', 'CRM': 'Salesforce',
    'QCOM': 'Qualcomm', 'MU': 'Micron Technology', 'ORCL': 'Oracle', 'AMAT': 'Applied Materials',
    'WFC': 'Wells Fargo', 'GS': 'Goldman Sachs', 'MS': 'Morgan Stanley', 'V': 'Visa',
    'USB': 'U.S. Bancorp', 'BK': 'Bank of New York Mellon', 'CME': 'CME Group',
    'MRK': 'Merck & Co.', 'ABBV': 'AbbVie', 'AMGN': 'Amgen', 'GILD': 'Gilead Sciences',
    'ABT': 'Abbott Laboratories', 'DHR': 'Danaher', 'CI': 'The Cigna Group',
    'XOM': 'Exxon Mobil', 'CVX': 'Chevron', 'COP': 'ConocoPhillips', 'EOG': 'EOG Resources',
    'OXY': 'Occidental Petroleum', 'HAL': 'Halliburton', 'VLO': 'Valero Energy',
    'WMT': 'Walmart', 'COST': 'Costco Wholesale', 'NKE': 'Nike', 'KO': 'The Coca-Cola Company',
    'PEP': 'PepsiCo', 'TJX': 'TJX Companies',
    'CAT': 'Caterpillar', 'DE': 'Deere & Company', 'GE': 'General Electric', 'BA': 'Boeing',
    'UPS': 'United Parcel Service', 'FDX': 'FedEx',
    'DIS': 'The Walt Disney Company', 'CMCSA': 'Comcast', 'T': 'AT&T', 'TMUS': 'T-Mobile US',
    'GOOG': 'Alphabet (Class C)', 'EA': 'Electronic Arts',
    'NEE': 'NextEra Energy', 'DUK': 'Duke Energy', 'D': 'Dominion Energy',
}
groups = {
    'Technology': 'AMD INTC ADBE CRM QCOM MU ORCL AMAT',
    'Financial services': 'WFC GS MS V USB BK CME',
    'Health care': 'MRK ABBV AMGN GILD ABT DHR CI',
    'Energy': 'XOM CVX COP EOG OXY HAL VLO',
    'Consumer': 'WMT COST NKE KO PEP TJX',
    'Industrial': 'CAT DE GE BA UPS FDX',
    'Communication': 'DIS CMCSA T TMUS GOOG EA',
    'Utilities': 'NEE DUK D',
}
assert sum(len(t.split()) for t in groups.values()) == 50
assert set(' '.join(groups.values()).split()) == set(names)

with Path('work/fnspid_audit/candidate_coverage.csv').open(encoding='utf-8',newline='') as f:
    coverage={r['ticker']:r for r in csv.DictReader(f)}

out=Path('outputs/BullsEye/COMPANIES.csv')
with out.open('w',encoding='utf-8',newline='') as f:
    fields=['sector','ticker','company','price_days_2017_2023','news_train_2017_2020','news_validation_2021','news_test_2022_2023','full_text_train_2017_2020']
    writer=csv.DictWriter(f,fields);writer.writeheader()
    for sector,symbols in groups.items():
        for ticker in symbols.split():
            row=coverage[ticker]
            assert int(row['price_rows_2017_2023'])>=1759
            assert int(row['all_news_2017_2020'])>=300
            assert int(row['news_2021'])>=50
            assert int(row['news_2022_2023'])>=100
            writer.writerow({
                'sector':sector,'ticker':ticker,'company':names[ticker],
                'price_days_2017_2023':row['price_rows_2017_2023'],
                'news_train_2017_2020':row['all_news_2017_2020'],
                'news_validation_2021':row['news_2021'],
                'news_test_2022_2023':row['news_2022_2023'],
                'full_text_train_2017_2020':row['nasdaq_news_2017_2020'],
            })
print(out)
for sector,symbols in groups.items():
    print(sector,':',symbols)
