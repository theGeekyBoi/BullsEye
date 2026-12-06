"""Preserve report-relevant local work and unique earlier branch artifacts."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess

ROOT=Path(__file__).resolve().parents[1]
ARCHIVE=ROOT/'archive'


def tree(ref):
    rows=[]
    for entry in subprocess.check_output(['git','ls-tree','-rl',ref],cwd=ROOT,text=True).splitlines():
        info,name=entry.split('\t',1);mode,kind,oid,size=info.split()
        rows.append((name,oid,int(size)))
    return rows


def main():
    records=[]
    def preserve(content,destination,origin,**extra):
        target=ROOT/destination;target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(content)
        records.append({'path':destination,'origin':origin,'bytes':len(content),
                        'sha256':hashlib.sha256(content).hexdigest(),**extra})
    refs=['aaditya/fusion-evaluation','aaditya/news-gap-backfill','aaditya/price-refinement',
          'integration/current-50-price-news','price-only-v2-data-and-validation','price-only-first-models']
    seen={oid for _,oid,_ in tree('e72e685')}
    for ref in refs:
        commit=subprocess.check_output(['git','rev-parse',ref],cwd=ROOT,text=True).strip()
        for name,oid,size in tree(ref):
            if oid in seen or name.startswith(('data/','final_dataset/','Quantitative Data Prep/')): continue
            if size>30_000_000: continue
            seen.add(oid)
            content=subprocess.check_output(['git','cat-file','blob',oid],cwd=ROOT)
            preserve(content,'archive/historical_branches/'+ref.replace('/','__')+'/'+name,
                     'git:'+ref+':'+name,commit=commit,git_blob=oid)
    # Proposal PDFs, their generators, and the original architecture graphic.
    for path in ROOT.parent.iterdir():
        if path.is_file() and path.suffix in {'.py','.pdf','.png'}:
            preserve(path.read_bytes(),'archive/proposals_and_initial_audit/'+path.name,'local-work:'+path.name)
    # Earlier source investigation scripts and small inspection outputs.
    for path in (ROOT.parent/'fnspid_audit').iterdir():
        if path.is_file() and path.suffix in {'.py','.json','.csv'} and path.stat().st_size<5_000_000:
            preserve(path.read_bytes(),'archive/initial_fnspid_audit/'+path.name,'initial-audit:'+path.name)
    backfill=ROOT/'data_local/news_backfill'
    for path in backfill.iterdir():
        if path.is_file() and path.suffix in {'.py','.mjs','.png','.csv','.json'} and path.stat().st_size<2_000_000:
            preserve(path.read_bytes(),'archive/news_backfill/'+path.name,'local-backfill:'+path.name)
    for path in (backfill/'output').iterdir():
        if path.is_file():
            preserve(path.read_bytes(),'archive/news_backfill/output/'+path.name,'local-backfill-output:'+path.name)
    for name in ['check_price_study.py','download_price_study_early.py','experiment.patch','sp500_membership_revision.txt']:
        path=ROOT/'data_local'/name
        if path.exists(): preserve(path.read_bytes(),'archive/research_utilities/'+name,'local-research:'+name)
    for path in (ROOT/'models').rglob('*'):
        if not path.is_file() or path.relative_to(ROOT/'models').parts[0] in {'final_system','improvement'}:continue
        preserve(path.read_bytes(),'artifacts/historical_models/'+path.relative_to(ROOT/'models').as_posix(),
                 'local-model:'+path.relative_to(ROOT).as_posix())
    manifest=ARCHIVE/'provenance_manifest.json'
    manifest.write_text(json.dumps({'base_commit':'e72e685','records':records},indent=2)+'\n',encoding='utf-8')
    print(f'Preserved {len(records)} files, {sum(x["bytes"] for x in records):,} bytes')


if __name__=='__main__': main()
