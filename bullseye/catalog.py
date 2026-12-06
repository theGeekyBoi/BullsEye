"""Preserve comparable fields from historical and final experiments."""
import pandas as pd
from .common import ROOT,OUT,event


def catalog():
    sources=[('original_tabular','results/price_only_current/tabular/metrics_2021.csv'),
        ('original_lstm','results/price_only_current/lstm/metrics_2021.csv'),
        ('price_refinement','results/price_refinement/fold_metrics.csv'),
        ('broader_price_study','results/price_study/experiment_log.csv'),
        ('completion_round1','results/final_system/development_round1/validation_experiments.csv'),
        ('completion_final','results/final_system/validation_experiments.csv')]
    frames=[]
    for source,path in sources:
        d=pd.read_csv(ROOT/path)
        if 'model_name' not in d: d['model_name']=d.family
        if 'year' not in d: d['year']=2021
        d['experiment_source']=source;d['source_file']=path
        frames.append(d)
    pd.concat(frames,ignore_index=True).to_csv(OUT/'all_development_experiments.csv',index=False)
    event('catalog','Consolidated earlier and final development attempts; rows are not independent replications',records=sum(map(len,frames)))


if __name__=='__main__': catalog()
