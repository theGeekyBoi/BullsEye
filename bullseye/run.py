"""Resume saved research or reproduce a new independent run directory."""
import argparse
import importlib
import json
import re
from . import common


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--study',default='final_system',help='New name for a fresh reproduction; existing final study is never overwritten')
    parser.add_argument('--stop-after',choices=['prepare','sentiment','validation','freeze','test','portfolio','analysis','verify'],default='verify')
    args=parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9_-]+',args.study): parser.error('Study name must contain only letters, digits, underscores, or hyphens')
    # Redirect before importing stage modules; original frozen results remain intact.
    common.OUT=common.ROOT/'results'/args.study
    common.CACHE=common.ROOT/'data_local'/args.study
    common.MODELS=common.ROOT/'models'/args.study
    stages=[
        ('prepare','bullseye.prepare','prepare',common.OUT/'data_manifest.json'),
        ('sentiment','bullseye.sentiment','score_headlines',common.OUT/'finbert_manifest.json'),
        ('validation','bullseye.train','validation',common.OUT/'selected_models.json'),
        ('freeze','bullseye.portfolio','freeze',common.OUT/'frozen_config.json'),
        ('test','bullseye.train','final_test',common.OUT/'test_metrics.csv'),
        ('portfolio','bullseye.portfolio','test',common.OUT/'portfolio_test_metrics.csv'),
        ('analysis','bullseye.analyze','analyze',common.OUT/'paired_rank_differences.csv'),
        ('verify','bullseye.verify','verify',None)]
    for name,module,function,done in stages:
        if done is not None and done.exists():
            print(f'{name}: retained saved stage',flush=True)
        else:
            try: getattr(importlib.import_module(module),function)()
            except Exception as exc:
                common.event('failure',f'{name} failed',error_type=type(exc).__name__,error=str(exc));raise
        if name==args.stop_after: break


if __name__=='__main__': main()
