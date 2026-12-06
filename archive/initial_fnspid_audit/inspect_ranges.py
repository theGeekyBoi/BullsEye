import csv
import io
import re
import urllib.request

FILES = {
    "external": ("https://huggingface.co/datasets/Zihan1004/FNSPID/resolve/main/Stock_news/All_external.csv?download=true", 5731397037),
    "nasdaq": ("https://huggingface.co/datasets/Zihan1004/FNSPID/resolve/main/Stock_news/nasdaq_exteral_data.csv?download=true", 23232979597),
}

for name, (url, size) in FILES.items():
    print("FILE", name)
    for fraction in (0, .1, .25, .5, .75, .9, .99):
        start = int(size * fraction)
        request = urllib.request.Request(url, headers={"Range": f"bytes={start}-{start + 131071}", "Accept-Encoding": "identity"})
        with urllib.request.urlopen(request, timeout=60) as response:
            raw = response.read()
            chunk = raw.decode("utf-8", "replace")
        match = re.search(r"(?:^|\n)(?:\d+\.0,)?20\d\d-\d\d-\d\d[^\n]*", chunk)
        if not match:
            print(fraction, "NO MATCH", len(raw), repr(raw[:80]))
            continue
        line = match.group().strip()
        row = next(csv.reader(io.StringIO(line)))
        symbol = row[3] if name == "nasdaq" else row[2]
        print(fraction, ascii(symbol), ascii(row[1] if name == "nasdaq" else row[0]), ascii(line[:150]))
