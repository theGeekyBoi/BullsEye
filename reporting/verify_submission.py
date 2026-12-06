"""Record fresh final-branch checks without training, selecting, or reopening tests."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import time
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/submission_verification'


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    resume='--resume' in sys.argv
    prior=json.loads((OUT/'summary.json').read_text()) if resume and (OUT/'summary.json').exists() else {}
    prior_checks={r['check']:r for r in prior.get('commands',[])}
    commands=[
        ('pipeline_tests',ROOT,[sys.executable,'-m','pytest','tests/test_improvement.py','tests/test_final_system.py',
          'fusion/tests','price_only_v2/tests','--import-mode=importlib','-q','--junitxml',str(OUT/'pipeline_tests.xml')]),
        ('simulator_tests',ROOT/'simulator',[sys.executable,'-m','pytest','tests','-q','--junitxml',str(OUT/'simulator_tests.xml')]),
        ('original_saved_output_verification',ROOT,[sys.executable,'-m','bullseye.verify']),
        ('improvement_saved_output_verification',ROOT,[sys.executable,'-m','improvement.verify']),
        ('dashboard_smoke',ROOT,[sys.executable,'reporting/dashboard_smoke.py']),
    ]
    records=[]
    for name,cwd,command in commands:
        if name in prior_checks and prior_checks[name]['exit_code']==0:
            records.append(prior_checks[name]);print(name,'PASS (retained completed check)',flush=True);continue
        started=datetime.now(timezone.utc).isoformat();clock=time.monotonic()
        result=subprocess.run(command,cwd=cwd,capture_output=True,text=True,encoding='utf-8',errors='replace')
        (OUT/(name+'.txt')).write_text((result.stdout+'\n'+result.stderr).rstrip()+'\n',encoding='utf-8')
        records.append({'check':name,'utc_started':started,'command':command,'cwd':str(cwd.relative_to(ROOT)),
                        'exit_code':result.returncode,'seconds':time.monotonic()-clock})
        print(name,'PASS' if result.returncode==0 else 'FAIL',flush=True)
    manifest=json.loads((ROOT/'archive/provenance_manifest.json').read_text())
    for row in manifest['records']:
        assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
    for name in ['BullsEye_Submission.zip','BullsEye_Improvement_Submission.zip']:
        with ZipFile(ROOT/'output'/name) as archive: assert archive.testzip() is None
    frozen=[]
    for area,stem in [('final_system','frozen_config'),('improvement','frozen_shortlist')]:
        path=ROOT/'results'/area/(stem+'.json')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==path.with_suffix('.sha256').read_text().strip()
        frozen.append(area)
    summary={'utc_completed':datetime.now(timezone.utc).isoformat(),'commands':records,
             'historical_artifacts_hash_verified':len(manifest['records']),
             'portable_archives_integrity':True,'frozen_working_hash_checks':frozen,
             'all_passed':all(r['exit_code']==0 for r in records),
             'no_training_or_selection_performed':True}
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    assert summary['all_passed'], 'See individual check logs'
    print('Archive integrity, provenance, and frozen hash checks PASS')


if __name__=='__main__': main()
