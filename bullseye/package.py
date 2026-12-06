"""Package small frozen price snapshots and fitted models for reproduction."""
import gzip
import shutil
from pathlib import Path
from .common import ROOT,OUT,MODELS,digest,write_json,event


def package():
    dest=ROOT/'data/reproducibility';dest.mkdir(parents=True,exist_ok=True)
    hashes={}
    for name in ['yahoo_adjusted_current_2016_2024.csv','daily_prices_replay.csv']:
        source=ROOT/'data_local'/name;target=dest/(name+'.gz')
        with source.open('rb') as src,gzip.open(target,'wb',compresslevel=6) as out: shutil.copyfileobj(src,out)
        hashes[name]={'uncompressed_sha256':digest(source),'compressed_sha256':digest(target)}
        for manifest in [source.with_suffix('.manifest.json')]:
            if manifest.exists(): shutil.copyfile(manifest,dest/manifest.name)
    shutil.copyfile(ROOT/'data_local/price_current_50_2017_2023.manifest.json',dest/'price_current_50_2017_2023.manifest.json')
    model_dest=ROOT/'artifacts/final_system';model_dest.mkdir(parents=True,exist_ok=True)
    for source in MODELS.glob('*.joblib'):
        shutil.copyfile(source,model_dest/source.name)
        hashes[str(source.relative_to(ROOT))]={'sha256':digest(source)}
    write_json(dest/'manifest.json',hashes)
    event('package','Packaged frozen price sources and fitted model artifacts for local reproduction',files=len(hashes))


if __name__=='__main__': package()
