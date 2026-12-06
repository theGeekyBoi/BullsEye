"""Create report-ready ledgers and honest progression/confirmation plots."""
import json
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from .common import ROOT,CACHE,OUT,event,write_json

FIG=OUT/'figures'


def summarize():
    FIG.mkdir(exist_ok=True)
    rows=[]
    for path in sorted((OUT/'trials').glob('*.json')):
        row=json.loads(path.read_text());row['recorded_utc']=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat()
        row['stage']='fusion' if (CACHE/f"fusion_{row['model_name']}.parquet").exists() else 'price'
        row['development_annual_returns']=json.dumps(row['development_annual_returns'])
        rows.append(row)
    ledger=pd.DataFrame(rows).sort_values('recorded_utc').reset_index(drop=True)
    ledger.insert(0,'attempt_number',np.arange(1,len(ledger)+1));ledger.to_csv(OUT/'all_portfolio_attempts.csv',index=False)
    frozen=json.loads((OUT/'frozen_shortlist.json').read_text())
    selected=[]
    for item in frozen['selected']:
        p=item['policy'];row=ledger.loc[ledger.model_name.eq(item['model_name'])&ledger.strength.eq(p['strength'])&ledger.every.eq(p['every'])&ledger.risk.eq(p['risk'])].iloc[0]
        selected.append({'role':item['role'],**row.to_dict()})
    pd.DataFrame(selected).to_csv(OUT/'selected_development_results.csv',index=False)
    write_json(OUT/'study_inventory.json',{'price_specifications':pd.read_csv(OUT/'price_experiments.csv').name.nunique(),
        'news_specifications':pd.read_csv(OUT/'news_experiments.csv').name.nunique(),
        'joint_specifications':pd.read_csv(OUT/'joint_experiments.csv').name.nunique(),
        'late_fusion_specifications':len(json.loads((OUT/'fusion_search.json').read_text())['configs']),
        'portfolio_configurations':len(ledger),'independent_trials':False,
        'recording_order':'trial-file creation order captured before publishing, not a trading chronology'})
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'figure.dpi':170,'axes.spines.top':False,'axes.spines.right':False})
    # Progress uses seen-development data only; the label prevents an out-of-sample interpretation.
    fig,ax=plt.subplots(figsize=(9,3.6))
    for kind,color in [('price','#94a3b8'),('fusion','#0f766e')]:
        part=ledger.loc[ledger.stage.eq(kind)]
        ax.scatter(part.attempt_number,part.seen_2022_2023_net_return*100,s=9,c=color,label=kind+' candidates',alpha=.6)
    ax.plot(ledger.attempt_number,ledger.seen_2022_2023_net_return.cummax()*100,color='#7c3aed',lw=1.5,label='Best seen replay so far')
    ax.axhline(17.42843061734971,color='#334155',ls='--',label='Original equal-weight gross reference')
    ax.axhline(8.606111466,color='#b45309',ls=':',label='Original combined replay')
    ax.set(xlabel='Configuration evaluation order (all seen development)',ylabel='2022-2023 net return (%)')
    ax.legend(fontsize=7,ncol=2);fig.tight_layout();fig.savefig(FIG/'attempt_progression.png',bbox_inches='tight');plt.close(fig)
    # Representation and price-family rankings stay separated by forecast horizon.
    for source,label in [('price_experiments.csv','price'),('news_experiments.csv','news')]:
        data=pd.read_csv(OUT/source);matrix=data.pivot_table(index='name',columns='year',values='rank')
        matrix=matrix.reindex(matrix.mean(axis=1).sort_values(ascending=False).index)
        fig,ax=plt.subplots(figsize=(9,max(4,len(matrix)*.24)))
        im=ax.imshow(matrix.to_numpy(),aspect='auto',cmap='RdYlGn',vmin=-.20,vmax=.20)
        ax.set_yticks(np.arange(len(matrix)),matrix.index,fontsize=7);ax.set_xticks(np.arange(len(matrix.columns)),matrix.columns)
        for i in range(len(matrix)):
            for j in range(len(matrix.columns)): ax.text(j,i,f'{matrix.iloc[i,j]:+.2f}',ha='center',va='center',fontsize=6.5)
        ax.set_title(label.title()+' models: annual daily ranking correlations\nH5 and H21 are different prediction tasks')
        fig.colorbar(im,ax=ax,label='Ranking correlation',fraction=.025,pad=.03)
        fig.tight_layout();fig.savefig(FIG/f'{label}_rank_heatmap.png',bbox_inches='tight');plt.close(fig)
    # Coverage normalized to available company-date rows, including old and new pipelines.
    cov=pd.read_csv(OUT/'news_coverage.csv');fig,ax=plt.subplots(figsize=(9,3.3))
    for col,label in [('all_covered','All eligible headlines'),('direct_covered','Explicit company in headline'),('context_covered','Company-specific context')]:
        ax.plot(cov.prediction_date,cov[col]/cov.rows*100,marker='.',label=label)
    ax.set(xlabel='Year',ylabel='Company-day coverage (%)',ylim=(0,100));ax.legend(fontsize=8)
    fig.tight_layout();fig.savefig(FIG/'coverage_history.png',bbox_inches='tight');plt.close(fig)
    # Same historical interval, clearly labeled as development after the first study.
    fig,ax=plt.subplots(figsize=(9,3.7))
    for row in selected:
        role=row['role'];name=row['trial'];curve=pd.read_parquet(OUT/'curves/fusion'/f'{name}_seen_2022_2023.parquet')
        ax.plot(curve.date,curve.equity,label='New robust primary' if role=='robust_primary' else 'New seen-period champion')
    old=pd.read_csv(ROOT/'results/final_system/portfolio/test/combined/daily.csv')
    ax.plot(pd.to_datetime(old.date),old.equity,label='Original combined',color='#b45309',alpha=.7)
    for filename,label in [('target_equal_monthly_net','Equal weight monthly (net)'),('target_original_equal_daily_gross','Old equal weight daily (gross)'),('target_spy_gross','SPY (gross)')]:
        d=pd.read_parquet(OUT/'benchmarks'/f'{filename}.parquet');ax.plot(d.date,d.equity,ls='--',label=label,lw=1)
    ax.set_ylabel('Portfolio value ($)');ax.set_title('2022-2023: seen development replay, not a new untouched test')
    ax.legend(fontsize=7,ncol=2);fig.autofmt_xdate();fig.tight_layout();fig.savefig(FIG/'seen_equity_comparison.png',bbox_inches='tight');plt.close(fig)
    # New confirmation population is never mixed with the two-year replay.
    fig,ax=plt.subplots(figsize=(9,3.7))
    for role,label in [('robust_primary','Frozen robust primary'),('seen_period_champion','Frozen seen-period champion'),('equal_monthly_net','Equal weight monthly (net)'),('equal_buyhold_net','Equal-dollar buy/hold (net)'),('spy_gross','SPY (gross)')]:
        d=pd.read_parquet(OUT/'confirmation'/f'{role}.parquet');ax.plot(d.date,d.equity,label=label,ls='--' if role.startswith(('equal','spy')) else '-')
    ax.set(ylabel='Portfolio value ($)',title='Later confirmation: May-September 2024 (fixed before outcome inspection)')
    ax.legend(fontsize=7,ncol=2);fig.autofmt_xdate();fig.tight_layout();fig.savefig(FIG/'confirmation_equity.png',bbox_inches='tight');plt.close(fig)
    contribution=pd.read_csv(OUT/'news_incremental_contribution.csv')
    fig,ax=plt.subplots(figsize=(9,3))
    labels=[('Robust' if r.role=='robust_primary' else 'Champion')+'\n'+('Seen 2022-23' if r.period=='seen_2022_2023' else 'Later confirmation') for r in contribution.itertuples()]
    ax.bar(np.arange(len(contribution)),contribution.news_increment_pp,color=['#0f766e' if v>=0 else '#b45309' for v in contribution.news_increment_pp])
    ax.axhline(0,color='#64748b',lw=.8);ax.set_xticks(np.arange(len(labels)),labels,fontsize=8)
    ax.set_ylabel('Fusion minus its price-only ablation (pp)');fig.tight_layout();fig.savefig(FIG/'news_contribution.png',bbox_inches='tight');plt.close(fig)
    controls=pd.read_csv(OUT/'news_correction_placebos.csv')
    if not controls.empty:
        fig,axes=plt.subplots(1,2,figsize=(9,3),squeeze=False)
        for ax,(role,g) in zip(axes.ravel(),controls.groupby('role')):
            ax.hist(g.net_return*100,bins=9,color='#94a3b8',edgecolor='white')
            ax.axvline(g.observed_fusion_return.iloc[0]*100,color='#0f766e',lw=2,label='Observed fusion')
            ax.set_title(role.replace('_',' '));ax.set_xlabel('Seen-period return, shuffled correction (%)');ax.legend(fontsize=7)
        fig.tight_layout();fig.savefig(FIG/'news_placebo.png',bbox_inches='tight');plt.close(fig)
    # Simple academic pipeline diagram.
    fig,ax=plt.subplots(figsize=(9,3.8));ax.set(xlim=(0,10),ylim=(0,5));ax.axis('off')
    def box(x,y,w,h,label,color):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.05',facecolor=color,edgecolor='#475569',lw=.8))
        ax.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=8)
    def arrow(x,y,xx,yy): ax.annotate('',xy=(xx,yy),xytext=(x,y),arrowprops={'arrowstyle':'->','color':'#475569'})
    box(.15,3.2,2.7,1,'Prices + market/peer context\nLonger histories, 5/21-day tasks','#e0f2fe')
    box(.15,1.3,2.7,1.2,'Dated company news\nEarlier headlines + local body text\nDirect/context relevance checks','#dcfce7')
    box(3.5,3.2,2.7,1,'Rules / Ridge / trees / ranker\nAnnual and quarterly refits','#e0f2fe')
    box(3.5,1.3,2.7,1.2,'MiniLM semantics / FinBERT tone\nTraining-only regression\nMissing-news indicators','#dcfce7')
    arrow(2.9,3.7,3.42,3.7);arrow(2.9,1.9,3.42,1.9)
    box(7,2.3,2.7,1.25,'Conservative rank fusion\nEarlier-only residual correction\nPrice fallback without news','#fef3c7')
    arrow(6.25,3.7,6.95,3.15);arrow(6.25,1.9,6.95,2.6)
    box(3.5,.05,6.2,.75,'Fully invested long-only rank tilts -> next-open replay\nSeen-period development -> frozen later confirmation','#ede9fe')
    arrow(8.35,2.25,8.35,.88)
    fig.tight_layout();fig.savefig(FIG/'architecture.png',bbox_inches='tight');plt.close(fig)
    event('summary','Created complete attempt ledger and report figures',portfolio_trials=len(ledger),figures=len(list(FIG.glob('*.png'))))


if __name__=='__main__': summarize()
