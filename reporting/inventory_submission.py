"""Inventory staged files, checking exact Git bytes for frozen evidence."""
from pathlib import Path
import csv
import hashlib
import json
import subprocess

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'results/submission_verification/file_inventory.csv'


def digest(path):
    result=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(2**20),b''): result.update(chunk)
    return result.hexdigest()


def main():
    rows=[]
    entries=subprocess.check_output(['git','ls-files','-s','-z'],cwd=ROOT).decode().split('\0')
    oids=[x.split('\t',1)[0].split()[1] for x in entries if x]
    sizes=subprocess.check_output(['git','cat-file','--batch-check=%(objectname) %(objectsize)'],
                                  cwd=ROOT,input=('\n'.join(oids)+'\n').encode()).decode()
    size_by_oid={oid:int(size) for oid,size in (x.split() for x in sizes.splitlines())}
    lfs_paths=set(subprocess.check_output(['git','lfs','ls-files','-n'],cwd=ROOT,text=True).splitlines())
    index_oid={}
    for record in entries:
        if not record:continue
        info,name=record.split('\t',1);mode,oid,stage=info.split()
        index_oid[name]=oid
        path=ROOT/name
        if path==DEST:continue
        blob_size=size_by_oid[oid]
        lfs=name in lfs_paths
        if blob_size<1024 and path.stat().st_size<1024:
            lfs=lfs or path.read_bytes().startswith(b'version https://git-lfs.github.com/spec/v1')
        rows.append({'path':name,'bytes':path.stat().st_size,'sha256':digest(path),
                     'category':path.relative_to(ROOT).parts[0],'git_blob':oid,'git_lfs':lfs})
    with DEST.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print('Inventoried',len(rows),'files,',sum(x['bytes'] for x in rows),'bytes')
    for area,stem in [('final_system','frozen_config'),('improvement','frozen_shortlist')]:
        name=f'results/{area}/{stem}.json'
        blob=subprocess.check_output(['git','show',':'+name],cwd=ROOT)
        assert hashlib.sha256(blob).hexdigest()==(ROOT/name).with_suffix('.sha256').read_text().strip()
    manifest=json.loads((ROOT/'archive/provenance_manifest.json').read_text())
    for row in manifest['records']:
        blob=(ROOT/row['path']).read_bytes()
        assert hashlib.sha256(blob).hexdigest()==row['sha256']
        git_sha=hashlib.sha1(f'blob {len(blob)}\0'.encode()+blob).hexdigest()
        assert index_oid[row['path']]==git_sha, 'Index changed archival bytes: '+row['path']
    print('Frozen settings and all archived blobs preserve exact committed bytes')


if __name__=='__main__':main()
