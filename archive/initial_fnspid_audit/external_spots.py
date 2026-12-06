import csv
import io
import re
import urllib.request

url='https://huggingface.co/datasets/Zihan1004/FNSPID/resolve/main/Stock_news/All_external.csv?download=true'
size=5731397037
for pct in (0,.001,.005,.01,.02,.03,.04,.05,.06,.07,.08,.09,.1):
    start=int(size*pct)
    req=urllib.request.Request(url,headers={'Range':f'bytes={start}-{start+131071}'})
    raw=urllib.request.urlopen(req,timeout=40).read()
    matches=re.finditer(rb'(?m)^20[0-9]{2}-[0-9]{2}-[0-9]{2} ',raw)
    for m in matches:
        try:
            row=next(csv.reader(io.StringIO(raw[m.start():].decode('utf-8','replace'))))
            if len(row)>=3:
                print(pct, row[2],row[0],row[1][:60].encode('ascii','backslashreplace').decode())
                break
        except Exception:
            pass
