import json
from datetime import datetime,timezone
from pathlib import Path
from bullseye.common import ROOT,clean,digest,write_json

CACHE=ROOT/'data_local/improvement'
OUT=ROOT/'results/improvement'
MODELS=ROOT/'models/improvement'
for path in [CACHE,OUT,MODELS]: path.mkdir(parents=True,exist_ok=True)


def event(stage,message,**extra):
    row={'utc':datetime.now(timezone.utc).isoformat(),'stage':stage,'message':message,**extra}
    with (OUT/'events.jsonl').open('a',encoding='utf-8') as f: f.write(json.dumps(clean(row),allow_nan=False)+'\n')
    print(f'[{stage}] {message}',flush=True)
