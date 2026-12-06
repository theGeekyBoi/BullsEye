"""Restore frozen local inputs without downloading revised Yahoo prices."""
import gzip
import json
import shutil
from pathlib import Path
from .common import ROOT,MODELS,digest,event


def bootstrap():
    source=ROOT/'data/reproducibility';manifest=json.loads((source/'manifest.json').read_text())
    local=ROOT/'data_local';local.mkdir(exist_ok=True)
    for name in ['yahoo_adjusted_current_2016_2024.csv','daily_prices_replay.csv']:
        target=local/name;expected=manifest[name]['uncompressed_sha256']
        if not target.exists():
            compressed=source/(name+'.gz')
            if digest(compressed)!=manifest[name]['compressed_sha256']: raise ValueError('Compressed source changed')
            with gzip.open(compressed,'rb') as src,target.open('wb') as out: shutil.copyfileobj(src,out)
        if digest(target)!=expected: raise ValueError(f'Existing {name} differs; use a separate study directory')
        m=source/Path(name).with_suffix('.manifest.json')
        if m.exists(): shutil.copyfile(m,local/m.name)
    price=local/'price_current_50_2017_2023.csv'
    expected=json.loads((source/'price_current_50_2017_2023.manifest.json').read_text())['output_sha256']
    if not price.exists():
        from price_only_v2.build_dataset import build
        build(local/'yahoo_adjusted_current_2016_2024.csv',ROOT/'CURRENT_COMPANIES.csv',price)
    if digest(price)!=expected: raise ValueError('Rebuilt examples differ from frozen price run')
    shutil.copyfile(source/'price_current_50_2017_2023.manifest.json',price.with_suffix('.manifest.json'))
    MODELS.mkdir(parents=True,exist_ok=True)
    for model in (ROOT/'artifacts/final_system').glob('*.joblib'):
        target=MODELS/model.name
        if not target.exists(): shutil.copyfile(model,target)
    event('bootstrap','Restored hash-checked frozen price sources and fitted models')


if __name__=='__main__': bootstrap()
