"""Package saved research outputs without raw corpora, credentials, or caches."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from .common import ROOT


def build():
    destination = ROOT / 'output/BullsEye_Improvement_Submission.zip'
    folders = ['improvement', 'bullseye', 'dashboard', 'tests', 'fusion',
               'price_only_v2', 'simulator', 'artifacts/improvement',
               'results/improvement', 'data/reproducibility/improvement']
    files = set()
    for folder in folders:
        for path in (ROOT / folder).rglob('*'):
            if path.is_file() and not any(x in path.parts for x in
                    ['__pycache__', '.pytest_cache', 'outputs', 'demo_data']):
                files.add(path)
    for name in ['RUN_IMPROVEMENT_STUDY.md', 'README.md', 'CURRENT_COMPANIES.csv',
                 'docs/IMPROVEMENT_PLAN.md', 'docs/IMPROVEMENT_LOG.md',
                 'reports/BullsEye_Improvement_Report.md',
                 'output/pdf/BullsEye_Improvement_Report.pdf']:
        files.add(ROOT / name)
    files.update(ROOT.glob('requirements*.txt'))
    with ZipFile(destination, 'w', ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(files):
            archive.write(path, path.relative_to(ROOT).as_posix())
    with ZipFile(destination) as archive:
        assert archive.testzip() is None
        assert not any(x.startswith(('data_local/', '.env')) for x in archive.namelist())
    print(f'{destination}: {len(files)} files; {destination.stat().st_size:,} bytes')


if __name__ == '__main__':
    build()
