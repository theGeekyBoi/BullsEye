import csv
import io
import zipfile

with zipfile.ZipFile('outputs/BullsEye_FNSPID_sample.zip') as z:
    rows=list(csv.DictReader(io.TextIOWrapper(z.open('nasdaq_news_sample.csv'),encoding='utf-8-sig',newline='')))

names={'AMD':['amd','advanced micro'],'WFC':['wells fargo'],'MRK':['merck'],'XOM':['exxon'],
       'WMT':['walmart'],'CAT':['caterpillar'],'DIS':['disney'],'NEE':['nextera']}
title_matches=0
body_matches=0
for row in rows:
    aliases=names[row['Stock_symbol']]
    title=any(alias in row['Article_title'].lower() for alias in aliases)
    body=any(alias in row['Article'].lower() for alias in aliases)
    title_matches+=title
    body_matches+=body
    if not body:
        print(row['Stock_symbol'],row['Date'][:10],row['Article_title'][:95].encode('ascii','backslashreplace').decode())
print('title matches',title_matches,'body matches',body_matches,'of',len(rows))
