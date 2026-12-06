"""Eight-page academic improvement report generated from measured outputs."""
import json
from xml.sax.saxutils import escape
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Image,Spacer,PageBreak
from .common import ROOT,OUT,event


def build():
    figdir=OUT/'figures'
    frozen=json.loads((OUT/'frozen_shortlist.json').read_text())
    inventory=json.loads((OUT/'study_inventory.json').read_text())
    development=pd.read_csv(OUT/'selected_development_results.csv').set_index('role')
    confirm=pd.read_csv(OUT/'confirmation_portfolio_metrics.csv').set_index('role')
    news_manifest=json.loads((OUT/'news_manifest.json').read_text())
    benchmarks=json.loads((OUT/'benchmarks.json').read_text())
    contribution=pd.read_csv(OUT/'news_incremental_contribution.csv')
    uncertainty=pd.read_csv(OUT/'selected_seen_uncertainty.csv').set_index('role')
    later_rank=pd.read_csv(OUT/'confirmation_rank_metrics.csv').set_index('role')
    encoders=json.loads((OUT/'encoder_manifest.json').read_text())
    primary=development.loc['robust_primary'];champion=development.loc['seen_period_champion']
    c=confirm.loc['seen_period_champion'];p=confirm.loc['robust_primary']
    # A legible fixed set of representative comparisons, with all full grids retained.
    fig,axes=plt.subplots(1,2,figsize=(9,4.1))
    comparisons=[('price_experiments.csv',[('momentum63','3-month price rule'),('momentum126','6-month price rule'),('ridge_h21_a10000','Ridge, 21 sessions'),('xgb_h21_s42','Boosting, 21 sessions'),('ranker_h21','Grouped rank learner'),('rolling_price_rank21','Quarterly price ranker')]),
        ('news_experiments.csv',[('tfidf_direct_h21','TF-IDF, direct headline'),('semantic_direct_h21_a1000','Semantic, direct headline'),('semantic_context_h21_a1000','Semantic, company context'),('sentiment_context_h21_a100','FinBERT, company context'),('rolling_news_context21','Quarterly context model')])]
    for ax,(filename,pairs) in zip(axes,comparisons):
        d=pd.read_csv(OUT/filename).pivot(index='name',columns='year',values='rank').reindex([a for a,b in pairs])
        im=ax.imshow(d,aspect='auto',cmap='RdYlGn',vmin=-.2,vmax=.2)
        ax.set_yticks(np.arange(len(pairs)),[b for a,b in pairs],fontsize=8)
        ax.set_xticks(range(4),[2020,2021,2022,2023],fontsize=8)
        for i in range(len(d)):
            for j in range(4): ax.text(j,i,f'{d.iloc[i,j]:+.2f}',ha='center',va='center',fontsize=7)
        ax.set_title('Price' if filename.startswith('price') else 'News',fontsize=10)
    fig.tight_layout();fig.savefig(figdir/'representative_rank_grid.png',dpi=180,bbox_inches='tight');plt.close(fig)
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='RBody',fontName='Times-Roman',fontSize=10,leading=13.3,spaceAfter=8))
    styles.add(ParagraphStyle(name='RTitle',fontName='Helvetica-Bold',fontSize=20,leading=25,spaceAfter=12,textColor=colors.HexColor('#153549')))
    styles.add(ParagraphStyle(name='RHead',fontName='Helvetica-Bold',fontSize=14,leading=18,spaceAfter=11,textColor=colors.HexColor('#153549')))
    styles.add(ParagraphStyle(name='RSmall',fontName='Times-Roman',fontSize=8.1,leading=10.4,spaceAfter=5))
    styles.add(ParagraphStyle(name='RCaption',fontName='Helvetica',fontSize=8,leading=10.5,spaceAfter=9,textColor=colors.HexColor('#475569')))
    story=[];markdown=[]
    def para(value,style='RBody'):
        story.append(Paragraph(escape(str(value)),styles[style]));markdown.append(str(value)+'\n')
    def head(value): story.append(Paragraph(escape(value),styles['RHead']));markdown.append('## '+value+'\n')
    def page(): story.append(PageBreak());markdown.append('\n---\n')
    def table(headers,rows,widths):
        content=[[Paragraph(escape(str(v)),styles['RSmall']) for v in row] for row in [headers,*rows]]
        t=Table(content,colWidths=widths,repeatRows=1)
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e5eef2')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.6,colors.HexColor('#64748b')),('LINEBELOW',(0,1),(-1,-1),.25,colors.HexColor('#d6dfe6')),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
        story.extend([t,Spacer(1,8)]);markdown.append('| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)+'\n')
    def image(name,height,caption):
        story.append(Image(str(figdir/name),width=468,height=height));para(caption,'RCaption');markdown.append(f'![{caption}](../results/improvement/figures/{name})\n')
    def pct(x): return f'{x:.1%}'
    # 1
    story.append(Paragraph('BullsEye: Expanded News, Conservative Fusion, and Controlled Portfolio Experiments',styles['RTitle']))
    markdown.append('# BullsEye: Expanded News, Conservative Fusion, and Controlled Portfolio Experiments\n')
    para('ECE 5424 - Advanced Machine Learning | Research improvement study | December 6, 2026','RCaption')
    head('Abstract')
    para(f'The original BullsEye system showed little ranking skill and returned 8.6% in its 2022-2023 portfolio replay. We preserved that result and expanded the research with earlier company headlines, targeted article context, frozen semantic embeddings, alternative price learners, quarterly refits, and benchmark-relative allocations. The new search contains {inventory["price_specifications"]} price, {inventory["news_specifications"]} news, two early-fusion, and {inventory["late_fusion_specifications"]} late-fusion specifications, with {inventory["portfolio_configurations"]} model/allocation configurations. A selected historical fusion candidate returned {pct(champion.seen_2022_2023_net_return)} net in 2022-2023 versus 17.4% for the original gross daily equal-weight reference and 2.3% for SPY. Since those dates were already seen, we treated this as development and froze two candidates before evaluating a coverage-selected May-September 2024 interval. The historical champion then returned {pct(c.net_return)}, compared with {pct(confirm.loc["equal_monthly_net","net_return"])} for cost-matched monthly equal weight and {pct(confirm.loc["spy_gross","net_return"])} for gross SPY. News added a modest return relative to price-only ablations, but reliable ranking skill and dependable benchmark outperformance were not established.')
    head('1. Research objective and scope')
    para('We seek a long-only system that combines past prices and company news to rank companies and improve investment decisions. This study separates changes in forecasting from changes in allocation. It compares five-session and 21-session targets, then uses a 21-session ranking signal for the shortlisted strategies. These are dimensionless ranking scores, not calibrated percentage-return forecasts. The original five-session system and report remain unchanged.')
    image('architecture.png',190,'Figure 1. Expanded workflow. Representations, learning methods, fusion, and allocation are compared separately; missing news falls back to the price signal.')
    # 2
    page();head('2. Data expansion and information timing')
    para(f'The company universe remains the current 50-company list. Prices use frozen Yahoo-derived histories [1], with earlier observations extending to 2010 and longer lookbacks where available. The source overlap was checked before joining adjustment bases. We engineered 51 features; learned price fits exclude the volume-surprise field because of unresolved historical volume semantics. No 2024 confirmation outcome was used to select the shortlist.')
    table(['News source','Role and measured size'],[
        ['Prepared FNSPID/Benzinga tables [2]','146,663 article-company records after combined duplicate handling; current 2020-2023 company links and timing rules.'],
        ['FNSPID external archive [2]','81,220 extracted company-tagged rows before subsequent filtering/deduplication; many are headline-only and add earlier years.'],
        ['Earlier headline archive [3]','Previously downloaded financial headlines; 15,910 retained source records after combined cleaning.'],
        ['Public Yahoo-news archive [4]','Exactly 1 GiB of a pinned public file was downloaded by byte range. The combined corpus retained 19,117 later company records.']
    ],[137,331])
    para(f'Across sources, {news_manifest["articles_before_deduplication"]:,} article-company records became {news_manifest["articles_after_deduplication"]:,} after conservative URL/headline duplicate handling, producing {news_manifest["unique_texts"]:,} distinct headline or context texts. A valid dated headline is now usable even when an article body is absent. Direct-headline and context-only variants explicitly test whether broad source tags dilute company relevance.')
    image('coverage_history.png',160,'Figure 2. Usable company-day news coverage. Earlier years remain incomplete. The 2024 archive slice covers part of the year; it supplies no 2025 news.')
    para('Publication metadata is mapped to trading sessions using market closes. After-close stories enter the next session; date-only or timezone-ambiguous records use a conservative next-session rule. Windows contain at most five completed eligible sessions, with recency weighting and per-window headline deduplication. Later copied text is not assigned to an earlier source date. These checks cannot independently verify every website\'s original publication history.','RSmall')
    # 3
    page();head('3. Price, news, and fusion models')
    para('Price comparisons include relative-trend and volatility controls, regularized Ridge, shallow boosted regression, date-grouped pairwise ranking, histogram boosting, and extra trees [8]. Inputs cover short and long price changes, volatility, moving-average comparisons, market state, and sector peers. Date-centered outcomes and percentile targets reduce the old model\'s nearly always-positive common forecast. Annual fits are compared with scheduled quarterly refits and recency weighting.')
    para('News comparisons use training-only TF-IDF vocabulary, frozen MiniLM semantic embeddings [5], and frozen FinBERT sentiment [6], [7]. MiniLM retains a 384-number representation of headline or company context. FinBERT supplies tone probabilities. Company context is a local span around a verified name mention, rather than a generic introduction about a competitor. Regression layers are trained on the project outcomes. Encoder weights are not fine-tuned.')
    image('representative_rank_grid.png',220,'Figure 3. Fixed representative 21-session comparisons. Performance changes sign across years; richer representations and quarterly refits do not consistently solve the problem. Complete H5/H21 grids are retained separately.')
    table(['Fusion family','What is learned or combined'],[
        ['Fixed rank fusion','Price and news percentile ranks; news weights 5%, 15%, or 30%; exact price fallback without usable news.'],
        ['Earlier-only learned weight','Estimate a conservative correction toward news from earlier completed out-of-fold outcomes; constrain news weight to 5%-30%.'],
        ['Semantic residual correction','Ridge learns what an earlier price rank missed from company semantic features plus the price rank. Corrections are clipped and shrunk.'],
        ['Early fusion','Training-only PCA of semantic features is joined to price features; Ridge or shallow boosting learns the company rank directly.']
    ],[137,331])
    para('Most learned price models remained weaker than simple trend controls. Selecting a simple quantitative branch is an empirical result, not evidence that the more complex models were successful. The selected historical champion still contains a trained semantic correction and a trained fusion stage.','RSmall')
    # 4
    page();head('4. Experiment design and safeguards')
    table(['Stage','Procedure'],[
        ['Seen development: 2020-2023','Annual and quarterly earlier-to-later forecasts. Training excludes outcomes ending on or after each next forecast interval. These years are used for improvement selection.'],
        ['Fusion training','Learned fusion uses earlier out-of-fold forecasts and completed outcomes. The first development year can use a fixed or price-only warmup.'],
        ['Candidate selection','One candidate maximizes mean annual log excess over equal weight minus half its across-year variability. A second maximizes seen 2022-2023 return among nonnegative consistency scores.'],
        ['Locked later confirmation','May 1-September 30, 2024 was chosen from news coverage counts only. Final learners use completed pre-2024 outcomes. Both candidates are held fixed; neither is reselected afterward.'],
        ['Uncertainty','2,000 circular resamples of 21-session date blocks. Intervals are nominal and do not adjust for the development search.']
    ],[125,343])
    para('Because 2022-2023 outcomes had already been examined in the original project, further improvement on those dates cannot be called a new untouched test. We recorded the coverage-based confirmation interval, candidate settings, and input hashes before opening later outcomes. The frozen shortlist was committed at 9048c1c before confirmation. All later forecasts were saved and hashed before the confirmation evaluation began.')
    image('attempt_progression.png',185,'Figure 4. All allocation attempts and the best seen replay so far. This is a development-search progression, not a sequence of independent discoveries or a deployment history.')
    para('The search contains many related settings, overlapping outcomes, and correlated candidates. A best-so-far curve is therefore optimistic. Selection was bounded before later confirmation; a better later-performing candidate was not substituted afterward. Source-text versions, current-company selection, and pretrained encoder history remain limitations [9].')
    # 5
    page();head('5. Historical replay: substantial development improvement')
    table(['2022-2023 strategy','Total return','Interpretation'],[
        ['Original combined system','8.6% net','Original five-session forecast and cash/threshold holdings rule.'],
        ['Equal-dollar initial buy/hold',pct(benchmarks['target_equal_buyhold_net']['net_return']),'All available companies bought equally once; initial modeled costs.'],
        ['Original daily equal-weight reference',pct(benchmarks['target_original_equal_daily_gross_return']),'Gross daily-rebalanced benchmark used by the original report.'],
        ['Monthly equal-weight control',pct(benchmarks['target_equal']['net_return']),'Next-open rebalancing and costs, matched to the new engine.'],
        ['Frozen robust primary',pct(primary.seen_2022_2023_net_return),'95% three-month price rank + 5% context FinBERT rank.'],
        ['Frozen seen-period champion',pct(champion.seen_2022_2023_net_return),'Six-month price rank + shrunk learned semantic residual.'],
        ['SPY reference',pct(benchmarks['target_spy_return']),'Gross broad-market comparison over matching dates.']
    ],[190,70,208])
    image('seen_equity_comparison.png',218,'Figure 5. The new historical replay materially exceeds the original combined curve, but the horizon and allocation policy also changed. It is seen development data.')
    para('The new simulator remains long-only: sell only owned adjusted units, never borrow cash, and trade at the next session\'s open. Fully invested rank tilts replace the old neutral-band cash rule. Weights are capped at 10%, with weekly or monthly schedules and 10 basis points (0.10%) per side. Fractional total-return-adjusted units make controls comparable. No final liquidation cost is charged. Capital growth must not be attributed solely to forecasting: market exposure, concentration, and allocation also changed.')
    para(f'The champion\'s maximum decline was {champion.seen_2022_2023_max_drawdown:.1%}, with ${champion.seen_2022_2023_total_costs:,.0f} in modeled costs. Its average 21-session daily ranking correlation was {uncertainty.loc["seen_period_champion","rank"]:+.3f}; the 95% interval [{uncertainty.loc["seen_period_champion","rank_ci_low"]:+.3f}, {uncertainty.loc["seen_period_champion","rank_ci_high"]:+.3f}] includes zero. A large historical return gap is not a statistically established ranking advantage.','RSmall')
    # 6
    page();head('6. Later confirmation: the benchmark advantage did not persist')
    table(['May-September 2024','Return','Largest decline'],[
        ['Robust primary',pct(p.net_return),pct(p.max_drawdown)],
        ['Seen-period champion',pct(c.net_return),pct(c.max_drawdown)],
        ['Monthly equal weight, net',pct(confirm.loc['equal_monthly_net','net_return']),pct(confirm.loc['equal_monthly_net','max_drawdown'])],
        ['Equal-dollar buy/hold, net',pct(confirm.loc['equal_buyhold_net','net_return']),pct(confirm.loc['equal_buyhold_net','max_drawdown'])],
        ['SPY reference, gross',pct(confirm.loc['spy_gross','net_return']),'Not tabulated here']
    ],[250,95,123])
    image('confirmation_equity.png',225,'Figure 6. Fixed later confirmation over 104 replay sessions. Neither finalist beats cost-matched equal weight; the candidates were not reselected after this result.')
    para(f'The champion returned {pct(c.net_return)} versus {pct(confirm.loc["equal_monthly_net","net_return"])} for monthly equal weight, a difference of {c.excess_equal_monthly_pp:+.2f} percentage points. It exceeded gross SPY by {c.excess_spy_pp:+.2f} points. The robust primary exceeded SPY by only {p.excess_spy_pp:+.2f} points and also trailed equal weight. These short-period results do not support dependable benchmark outperformance.')
    para(f'For the champion, the nominal 95% interval for mean daily excess return over equal weight was [{c.daily_excess_ci_low:+.3f}, {c.daily_excess_ci_high:+.3f}] percentage points. This measures average arithmetic daily excess, not an interval for the terminal wealth difference. All finalist daily-excess and ranking intervals include zero. The champion\'s later 21-session ranking correlation was {later_rank.loc["seen_period_champion","mean_daily_rank"]:+.3f}; only outcomes completed inside the confirmation window were scored.')
    para('The confirmation interval is short and source-limited, and uses a different news archive from much of training. Its purpose is to test whether a seen-period improvement carries forward, not to establish universal profitability. Further tuning on this interval would turn it into additional development data.','RSmall')
    # 7
    page();head('7. Did news add value beyond the price strategy?')
    image('news_contribution.png',165,'Figure 7. News contribution relative to each candidate\'s own price-only ablation. Allocation, schedule, caps, and costs are identical within each comparison.')
    rows=[]
    for item in contribution.itertuples(): rows.append(['Robust primary' if item.role=='robust_primary' else 'Champion','Seen 2022-2023' if item.period=='seen_2022_2023' else 'Later confirmation',f'{item.news_increment_pp:+.3f} pp'])
    table(['Candidate','Period','Fusion minus price'],rows,[150,168,150])
    para('News improved the replay return of both selected candidates relative to their own price-only versions. The champion\'s improvement fell from about 5.35 percentage points on seen development dates to about 0.22 points later. The robust model\'s later increment was about 0.82 points. These are useful ablations, but small selected-sample differences do not prove a stable predictive effect.')
    image('news_placebo.png',145,'Figure 8. Twenty within-date shuffled-correction controls per finalist, on seen dates only. Shuffling the learned correction is an exploratory diagnostic, not a causal or search-adjusted significance test.')
    para('None of the champion\'s 20 shuffled corrections matched its observed seen-period return, whereas 30% did for the robust candidate. The finalist itself was selected after a large search, so this is not a valid independent p-value. The later failure to beat equal weight is the stronger practical limit. Full unsuccessful price/news grids, quarterly-refit results, per-candidate forecasts, all equity curves, and training dates are retained for inspection.','RSmall')
    # 8
    page();head('8. Interpretation, reproducibility, and conclusion')
    para('The improvement effort succeeded in producing a substantially stronger historical portfolio demonstration and in isolating a measurable news contribution under identical trading rules. It did not establish a reliable forecasting or index-beating system. The highest-return development candidate failed to beat equal weight later, and its ranking intervals remain wide. Reporting that distinction is essential: optimizing a replay can improve its curve without solving prediction.')
    para('Important limitations are the fixed present-day company universe, incomplete earlier news, imperfect company association, source and text-version uncertainty, a change from five-session return forecasts to 21-session ranking scores, and a short later confirmation interval. Pretrained encoders are applied retrospectively to older data; this is not a claim of historical deployability. The 558 related allocation configurations create selection optimism. Portfolio costs are estimates, adjusted units are a modeling convention, and positive returns can reflect market exposure rather than forecast skill.')
    para('The original system remains on completion/full-system at 910cdfe. New code, data manifests, frozen settings, all attempted forecasts, portfolio ledgers, daily curves, ablations, placebo controls, and report figures live on improvement/robust-multimodal [10]. The improvement dashboard separates seen development from later confirmation and labels ranking scores correctly. Raw 1 GiB news bytes and large embedding caches are local; exact source revision, byte range, source URLs, and hashes support regeneration. The final selected models and compact dashboard assets are preserved.')
    head('References')
    refs=[
        '[1] R. Aroussi, "yfinance documentation." [Online]. Available: https://ranaroussi.github.io/yfinance/. Accessed: Dec. 6, 2026.',
        '[2] Z. Dong, X. Fan, and Z. Peng, "FNSPID: A comprehensive financial news dataset in time series," arXiv:2402.06698, 2024. [Online]. Available: https://arxiv.org/abs/2402.06698.',
        '[3] ashraq, "financial-news," Hugging Face Datasets. [Online]. Available: https://huggingface.co/datasets/ashraq/financial-news. Accessed: Dec. 6, 2026.',
        '[4] edaschau, "financial_news," Hugging Face Datasets, rev. 321ec6a1673905bd2444c18992939ba1ab2e09b8. [Online]. Available: https://huggingface.co/datasets/edaschau/financial_news.',
        '[5] Sentence Transformers, "all-MiniLM-L6-v2," Hugging Face. [Online]. Available: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2. Accessed: Dec. 6, 2026.',
        '[6] D. Araci, "FinBERT: Financial sentiment analysis with pre-trained language models," arXiv:1908.10063, 2019. [Online]. Available: https://arxiv.org/abs/1908.10063.',
        '[7] ProsusAI, "finbert," Hugging Face. [Online]. Available: https://huggingface.co/ProsusAI/finbert. Accessed: Dec. 6, 2026.',
        '[8] T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in Proc. 22nd ACM SIGKDD, 2016, pp. 785-794, doi: 10.1145/2939672.2939785.',
        '[9] D. H. Bailey, J. M. Borwein, M. Lopez de Prado, and Q. J. Zhu, "The probability of backtest overfitting," working paper. [Online]. Available: https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf.',
        '[10] BullsEye project, "Improvement research and results." [Online]. Available: https://github.com/theGeekyBoi/BullsEye/tree/improvement/robust-multimodal. Accessed: Dec. 6, 2026.'
    ]
    for ref in refs: para(ref,'RSmall')
    destination=ROOT/'output/pdf/BullsEye_Improvement_Report.pdf';destination.parent.mkdir(parents=True,exist_ok=True)
    def footer(canvas,doc):
        canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#475569'))
        canvas.drawString(54,30,'BullsEye | ECE 5424 | Improvement study');canvas.drawRightString(558,30,str(doc.page))
        canvas.setStrokeColor(colors.HexColor('#cbd5e1'));canvas.line(54,43,558,43)
    document=SimpleDocTemplate(str(destination),pagesize=(612,792),leftMargin=72,rightMargin=72,topMargin=48,bottomMargin=55,
        title='BullsEye: Expanded News, Conservative Fusion, and Controlled Portfolio Experiments',author='BullsEye Project')
    document.build(story,onFirstPage=footer,onLaterPages=footer)
    (ROOT/'reports/BullsEye_Improvement_Report.md').write_text('\n'.join(markdown),encoding='utf-8')
    event('report','Generated improvement report and editable source from real saved results',pdf=str(destination))


if __name__=='__main__': build()
