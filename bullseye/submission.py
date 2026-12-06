"""Create a portable submission archive without API keys or local caches."""
from zipfile import ZipFile,ZIP_DEFLATED
from .common import ROOT


def build():
    folders=['bullseye','dashboard','simulator','price_only_v2','price_refinement','fusion','tests',
        'docs','reports','output/pdf','artifacts/final_system','data/reproducibility',
        'results/final_system','results/price_only_current','results/price_refinement','results/price_study']
    files=['README.md','RUN_FINAL_SYSTEM.md','Start-BullsEye.ps1','requirements-final.txt',
        'requirements-dashboard.txt','requirements-price-only-v2.txt','CURRENT_COMPANIES.csv',
        'EXPERIMENT_CONTRACT.md','evaluation.py']
    target=ROOT/'output/BullsEye_Submission.zip'
    with ZipFile(target,'w',ZIP_DEFLATED,compresslevel=6) as archive:
        for folder in folders:
            for path in sorted((ROOT/folder).rglob('*')):
                if path.is_file() and '__pycache__' not in path.parts and '.pytest_cache' not in path.parts:
                    archive.write(path,str(path.relative_to(ROOT)))
        for name in files: archive.write(ROOT/name,name)
        archive.writestr('SUBMISSION_NOTES.txt','BullsEye final research system. See RUN_FINAL_SYSTEM.md. The dashboard works from included saved assets. Training requires the prepared Git LFS news CSVs from https://github.com/theGeekyBoi/BullsEye/tree/completion/full-system . The final test did not establish predictive ranking skill.\n')
    with ZipFile(target) as archive:
        assert archive.testzip() is None
        print(f'Verified submission: {len(archive.namelist())} files; {target.stat().st_size/1e6:.1f} MB')


if __name__=='__main__': build()
