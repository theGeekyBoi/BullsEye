"""Build the complete report handoff from the narrative and actual saved evidence."""
from pathlib import Path
import json
import math
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]


def table(frame):
    def cell(x):
        if x is None or pd.isna(x): return ''
        if isinstance(x,float):
            if not math.isfinite(x): return ''
            return f'{x:.6g}'
        return str(x).replace('|','\\|').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(map(str,frame.columns))+' |',
                      '| '+' | '.join(['---']*len(frame.columns))+' |',
                      *['| '+' | '.join(cell(x) for x in row)+' |' for row in frame.itertuples(index=False,name=None)]])


def build():
    parts=[(ROOT/'reporting/final_guide_narrative.md').read_text(encoding='utf-8')]
    def csv(title,name,columns=None,query=None):
        frame=pd.read_csv(ROOT/name)
        if query is not None: frame=frame.query(query)
        if columns: frame=frame[[c for c in columns if c in frame.columns]]
        parts.extend(['\n## '+title, f'\nSource: [{name}]({name}). Rows: {len(frame)}. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.\n',table(frame)])
    csv('Appendix A — Current 50-company universe','CURRENT_COMPANIES.csv')
    summary=json.loads((ROOT/'results/submission_verification/summary.json').read_text())
    parts.extend(['\n## Appendix B — Fresh final-branch verification',
                  '\nSource: [verification summary](results/submission_verification/summary.json). These checks rerun saved inference/evaluation, not model selection. The initial dashboard timeout is retained separately and the completed rerun is recorded.\n',
                  '```json\n'+json.dumps(summary,indent=2)+'\n```'])
    for p in sorted((ROOT/'results/submission_verification').glob('*.txt')):
        parts.extend(['\n### '+p.stem, '\nSource: ['+p.name+']('+p.relative_to(ROOT).as_posix()+').\n',
                      '````text\n'+p.read_text(encoding='utf-8')+'\n````'])
    cols=['period','scope','model','rows','mean_daily_spearman','rank_ci_low','rank_ci_high','mae_percentage_points','sign_accuracy','median_companies_per_day']
    csv('Appendix C — Original validation comparisons','results/final_system/validation_metrics.csv',cols,query="period == 'all'")
    csv('Appendix D — Original frozen test comparisons','results/final_system/test_metrics.csv',cols)
    csv('Appendix E — All 191 historical/completion log rows','results/final_system/all_development_experiments.csv',
        ['model_name','year','experiment_source','family','train_rows','train_tickers','rows','mean_daily_spearman','mae_percentage_points','sign_accuracy','top5_minus_middle10_pp'])
    csv('Appendix F — Earlier quantitative refinement folds','results/price_refinement/fold_metrics.csv')
    csv('Appendix G — Larger-history quantitative experiment log','results/price_study/experiment_log.csv')
    csv('Appendix H — All 25 expanded price specifications by year','results/improvement/price_experiments.csv',
        ['name','family','horizon','year','seed','train_rows','rows','rank','top5_minus_middle10_pp','train_max_exit','refit'])
    csv('Appendix I — All 20 expanded news specifications by year','results/improvement/news_experiments.csv',
        ['name','kind','mode','horizon','year','train_rows','rows','rank','top5_minus_middle10_pp','train_max_exit','refit'])
    csv('Appendix J — Two early-fusion learners by year','results/improvement/joint_experiments.csv')
    csv('Appendix K — All 84 late-fusion variants by year','results/improvement/fusion_prediction_experiments.csv',
        ['model_name','year','kind','price_base','news_base','news_weight','correction','rank'])
    csv('Appendix L — Every portfolio attempt (558 configurations)','results/improvement/all_portfolio_attempts.csv',
        ['attempt_number','trial','stage','strength','every','cap','risk','cost_bps','seen_2022_2023_net_return','seen_2022_2023_max_drawdown','selection_score','confirmation_outcomes_used'])
    csv('Appendix M — Selected development candidates','results/improvement/selected_development_results.csv',
        ['role','model_name','seen_2022_2023_net_return','seen_2022_2023_max_drawdown','seen_2022_2023_total_costs','selection_score'])
    csv('Appendix N — Later confirmation portfolio results','results/improvement/confirmation_portfolio_metrics.csv',
        ['role','net_return','max_drawdown','total_costs','sessions','excess_equal_monthly_pp','excess_spy_pp','daily_excess_ci_low','daily_excess_ci_high'])
    csv('Appendix O — News contribution under identical allocation','results/improvement/news_incremental_contribution.csv')
    csv('Appendix P — Seen ranking and daily-excess uncertainty','results/improvement/selected_seen_uncertainty.csv')
    csv('Appendix Q — Later ranking uncertainty','results/improvement/confirmation_rank_metrics.csv')
    csv('Appendix R — All 40 shuffled-correction controls','results/improvement/news_correction_placebos.csv')
    for title,name in [('Appendix S — Original complete build log','docs/BUILD_LOG.md'),
                       ('Appendix T — Improvement plan written before confirmation','docs/IMPROVEMENT_PLAN.md'),
                       ('Appendix U — Complete improvement log','docs/IMPROVEMENT_LOG.md'),
                       ('Appendix V — Earlier current-50 price interpretation (historical)','results/price_only_current/README.md'),
                       ('Appendix W — Earlier price-refinement interpretation (historical)','results/price_refinement/README.md'),
                       ('Appendix X — Larger-history price-study interpretation (historical)','results/price_study/README.md')]:
        parts.extend(['\n## '+title,'\nSource: ['+name+']('+name+'). Historical reserved-test statements below describe that earlier stage, not current test status.\n',
                      '````markdown\n'+(ROOT/name).read_text(encoding='utf-8')+'\n````'])
    parts.append('\n## Appendix Y — IEEE reference lists from the report drafts\n\nCheck the final manuscript numbering after combining sources. These are the drafts\' recorded references, not newly verified citations.\n')
    for name in ['reports/BullsEye_Final_Report.md','reports/BullsEye_Improvement_Report.md']:
        text=(ROOT/name).read_text(encoding='utf-8')
        marker='## References'
        if marker in text: parts.extend(['\n### '+Path(name).stem+'\n',text.split(marker,1)[1]])
    path=ROOT/'FINAL_IMPLEMENTATION_AND_REPORT_GUIDE.md'
    path.write_text('\n\n'.join(parts).rstrip()+'\n',encoding='utf-8')
    print(f'Wrote {path.name}: {path.stat().st_size:,} bytes, {len(path.read_text(encoding="utf-8").splitlines())} lines')


if __name__=='__main__': build()
