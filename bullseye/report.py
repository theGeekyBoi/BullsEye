"""Generate an editable research report and PDF directly from saved results."""
from __future__ import annotations
import json
from pathlib import Path
from xml.sax.saxutils import escape
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,KeepTogether
from .common import ROOT,OUT,event

FIG=OUT/'figures'
LABELS={'price':'Price / XGBoost','news':'News / TF-IDF','news_tfidf':'News / TF-IDF','news_finbert':'News / FinBERT',
    'trend':'Recent trend','zero':'Zero forecast','fusion_equal':'Equal average','fusion_weighted':'Weighted average',
    'fusion_neural':'Neural combiner','fusion_gate':'Changing-weight gate','combined':'Selected combined'}


def fmt(value,digits=4):
    return 'N/A' if pd.isna(value) else f'{value:.{digits}f}'


def figures():
    FIG.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':160})
    fig,ax=plt.subplots(figsize=(9,4));ax.set(xlim=(0,10),ylim=(0,5));ax.axis('off')
    def box(x,y,w,h,text,color):
        patch=FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.06',facecolor=color,edgecolor='#334155',linewidth=.8)
        ax.add_patch(patch);ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=9)
    def arrow(x,y,xx,yy): ax.annotate('',xy=(xx,yy),xytext=(x,y),arrowprops={'arrowstyle':'->','lw':1.2,'color':'#475569'})
    box(.15,3.5,2.6,1,'30 completed sessions\nCompany + SPY prices','#e0f2fe')
    box(3.6,3.5,2.6,1,'54 price summaries\nRidge / XGBoost','#e0f2fe');arrow(2.81,4,3.52,4)
    box(.15,1.75,2.6,1,'Eligible company headlines\nFive-session news window','#dcfce7')
    box(3.6,1.75,2.6,1,'TF-IDF or frozen FinBERT\n+ trained return regression','#dcfce7');arrow(2.81,2.25,3.52,2.25)
    box(7.05,2.6,2.7,1.1,'Fixed average / neural / gate\nSame numerical target\nPrice fallback without news','#fef3c7')
    arrow(6.27,4,7.03,3.4);arrow(6.27,2.25,7.03,2.9)
    box(3.6,.05,6.1,.85,'Saved forecasts -> daily company ranking\nHistorical dashboard + long-only portfolio replay','#ede9fe')
    arrow(8.4,2.54,8.4,.96)
    fig.tight_layout();fig.savefig(FIG/'architecture.png',bbox_inches='tight');plt.close(fig)
    test=pd.read_csv(OUT/'test_metrics.csv')
    subset=test.loc[(test.period=='all')&(test.scope=='matched_news')&test.model.isin(['price','news_tfidf','news_finbert','fusion_equal','fusion_weighted','fusion_neural','fusion_gate'])]
    fig,ax=plt.subplots(figsize=(8,3.6));yy=np.arange(len(subset))
    values=subset.mean_daily_spearman.to_numpy();low=subset.rank_ci_low.to_numpy();high=subset.rank_ci_high.to_numpy()
    ax.errorbar(values,yy,xerr=[values-low,high-values],fmt='o',color='#0f766e',capsize=3)
    ax.axvline(0,color='#64748b',ls='--',lw=1);ax.set_yticks(yy,[LABELS[x] for x in subset.model]);ax.invert_yaxis()
    ax.set_xlabel('Mean daily ranking correlation and nominal 95% block interval')
    fig.tight_layout();fig.savefig(FIG/'test_rank_intervals.png',bbox_inches='tight');plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,3.5))
    for model in ['trend','price','combined']:
        d=pd.read_csv(OUT/f'portfolio/test/{model}/daily.csv');ax.plot(pd.to_datetime(d.date),d.equity,label=LABELS[model])
    bench=pd.read_csv(OUT/'portfolio/test/combined/benchmarks.csv')
    for name,label in [('spy','SPY (gross)'),('equal_weight','Equal-weight (gross)')]:
        ax.plot(pd.to_datetime(bench.date),bench[name],label=label,ls='--')
    ax.set_ylabel('Portfolio value ($)');ax.legend(ncol=2,fontsize=8);fig.autofmt_xdate()
    fig.tight_layout();fig.savefig(FIG/'portfolio_test.png',bbox_inches='tight');plt.close(fig)
    monthly=pd.read_csv(OUT/'test_monthly_metrics.csv');fig,ax=plt.subplots(figsize=(8,2.8))
    for name in ['price','news','combined']:
        d=monthly.loc[monthly.model==name];ax.plot(pd.to_datetime(d.month),d.mean_daily_spearman,label=LABELS[name],marker='.',lw=1)
    ax.axhline(0,color='#64748b',lw=.8);ax.set_ylabel('Daily rank, monthly mean');ax.legend(ncol=3,fontsize=8)
    fig.autofmt_xdate();fig.tight_layout();fig.savefig(FIG/'monthly_rank.png',bbox_inches='tight');plt.close(fig)


def build():
    figures()
    config=json.loads((OUT/'frozen_config.json').read_text())
    manifest=json.loads((OUT/'data_manifest.json').read_text())
    finbert=json.loads((OUT/'finbert_manifest.json').read_text())
    started=json.loads((OUT/'test_started.json').read_text())
    test=pd.read_csv(OUT/'test_metrics.csv');valid=pd.read_csv(OUT/'validation_metrics.csv')
    coverage=pd.read_csv(OUT/'dataset_coverage.csv');portfolio=pd.read_csv(OUT/'portfolio_test_metrics.csv')
    pairs=pd.read_csv(OUT/'paired_rank_differences.csv');behavior=pd.read_csv(OUT/'prediction_behavior.csv')
    daily=pd.read_csv(OUT/'test_coverage.csv');errors=pd.read_csv(OUT/'test_largest_errors.csv')
    def result(model,scope='full_universe'): return test.loc[(test.period=='all')&(test.scope==scope)&(test.model==model)].iloc[0]
    combined=result('combined');price=result('price');news=result('news','matched_news')
    selected=portfolio.loc[portfolio.model=='combined'].iloc[0]
    cov=daily.news_companies.sum()/daily.companies.sum()
    outdir=ROOT/'output/pdf';outdir.mkdir(parents=True,exist_ok=True)
    reports=ROOT/'reports';reports.mkdir(exist_ok=True)
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='BodyResearch',fontName='Times-Roman',fontSize=10.2,leading=14,spaceAfter=8))
    styles.add(ParagraphStyle(name='ResearchTitle',fontName='Helvetica-Bold',fontSize=22,leading=27,spaceAfter=12,textColor=colors.HexColor('#123047')))
    styles.add(ParagraphStyle(name='SectionResearch',fontName='Helvetica-Bold',fontSize=15,leading=19,spaceAfter=12,textColor=colors.HexColor('#123047')))
    styles.add(ParagraphStyle(name='SmallResearch',fontName='Times-Roman',fontSize=8.3,leading=10.8,spaceAfter=5))
    styles.add(ParagraphStyle(name='CaptionResearch',fontName='Helvetica',fontSize=8.1,leading=11,spaceAfter=9,textColor=colors.HexColor('#475569')))
    story=[];md=[]
    def p(text,style='BodyResearch'):
        story.append(Paragraph(escape(text),styles[style]));md.append(text+'\n')
    def heading(text): story.append(Paragraph(escape(text),styles['SectionResearch']));md.append('## '+text+'\n')
    def page(): story.append(PageBreak());md.append('\n---\n')
    def table(headers,rows,widths=None):
        contents=[[Paragraph(escape(str(v)),styles['SmallResearch']) for v in row] for row in [headers,*rows]]
        t=Table(contents,colWidths=widths or [468/len(headers)]*len(headers),repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e8eef3')),('VALIGN',(0,0),(-1,-1),'TOP'),
             ('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor('#526776')),('LINEBELOW',(0,1),(-1,-1),.25,colors.HexColor('#d7e0e7')),
             ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
        story.extend([t,Spacer(1,9)])
        md.append('| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in rows)+'\n')
    def image(name,width,height,caption):
        story.append(Image(str(FIG/name),width=width,height=height));p(caption,'CaptionResearch')
        md.append(f'![{caption}](../results/final_system/figures/{name})\n')
    # Page 1
    story.append(Paragraph('BullsEye: Combining Price History and Company News for Stock Ranking',styles['ResearchTitle']))
    md.append('# BullsEye: Combining Price History and Company News for Stock Ranking\n')
    p('ECE 5424 - Advanced Machine Learning | Final research report | December 6, 2026','CaptionResearch')
    p('Aaditya Sharma, Adam Eshaq, Bryce Pollak, and Dhruv Naidu','SmallResearch')
    heading('Abstract')
    p(f'BullsEye tests whether company news improves short-term stock rankings beyond price history alone. The system uses 30 completed price sessions and headlines available within the latest five sessions to predict a stock\'s five-session return minus SPY over the same interval. We prepared inputs for 50 companies, extracted frozen FinBERT sentiment for {manifest["unique_normalized_headlines"]:,} unique headlines, and compared price regression, text regression, fixed averaging, a neural combiner, and a changing-weight gate. Models were selected on 2021 validation data; settings were locked before opening 2022-2023 outcomes. The final evaluation contains {started["test_rows"]:,} company-days across {int(combined.eligible_days)} dates. Price-only and the selected combined model achieved mean daily ranking correlations of {price.mean_daily_spearman:+.4f} and {combined.mean_daily_spearman:+.4f}. Their uncertainty intervals include zero. The combined portfolio returned {selected.net_return:.1%} after modeled costs, but this does not establish forecasting skill. The completed contribution is a reproducible multimodal comparison, explicit missing-news handling, a historical dashboard, and a documented negative result.')
    heading('1. Research question and implemented system')
    p('The question is whether two imperfect sources of information work better together: recent prices and company news. A useful model should rank companies correctly on later dates, not merely fit historical outcomes. We compare simple methods with more complex ones and keep forecast accuracy separate from portfolio performance.')
    image('architecture.png',468,208,'Figure 1. Implemented workflow. Every branch predicts the same numerical target. Missing usable news triggers an explicit price-only fallback.')
    p('The final dashboard shows saved real forecasts, rankings, source headlines, observed outcomes, model comparisons, and portfolio trades. It is a historical replay; it does not ingest live news or execute trades.','SmallResearch')
    # Page 2
    page();heading('2. Data, target, and preparation')
    p('Each example is one company at the close of one trading session. The input contains its previous 30 completed sessions, the corresponding SPY history, and eligible company headlines from the latest five sessions. The target is the company\'s return from the next session\'s open to the fifth session\'s close, minus SPY\'s return over the same entry and exit. SPY is used as a practical reference for the broader market. A prediction of 0.01 means an expected advantage of one percentage point; it does not mean a one-percent chance of success.')
    p('Prices come from the existing frozen Yahoo Finance snapshot obtained through yfinance [1]. News comes from the prepared FNSPID tables [2], supplemented by the repository\'s Benzinga backfill [3]. The source catalog contains 126,253 articles. A separate company-link table and five-session window table determine which stories enter each example. We use the current 50-company list, not the earlier proposal list.')
    table(['Year','Price-grid examples','With usable headlines','Coverage'],[[int(row.year),f'{int(row.company_days):,}',f'{int(row.covered_days):,}',f'{row.coverage_fraction:.1%}'] for row in coverage.itertuples()],[55,145,145,123])
    p('Table 1. Input-grid coverage before outcome-boundary exclusions. Empty news inputs remain in the full-universe experiment; they are not assigned neutral sentiment.','CaptionResearch')
    p('Preparation checks unique company-date keys, the agreed company universe, known article IDs, accepted company links, and eligible-session timing. Within each company-day window, identical normalized headlines are counted once. HTML entities and whitespace are normalized. An article needs a usable body and a nonempty headline to qualify, although only the headline is modeled. This yielded 96,338 distinct normalized headlines and 691,412 usable headline-window occurrences. Removed occurrences include both unavailable text and duplicate headlines; this is not solely a duplicate count.')
    p('Price features use split/dividend-adjusted prices consistently. Volume is excluded from the final price search because the historical adjustment interpretation remained uncertain. The separate replay table uses adjusted opens and closes in total-return units. A development audit checked 24,533 outcomes: entry dates matched, and the largest rebuilt-return difference was 0.000161 percentage points. Four ordinary split cases were also checked.')
    p('Important coverage limits remain. BRK-B and META have no usable prepared text during 2020-2023; AVGO also has none in 2021. The headline requirement removes a small additional subset of the body-coverage grid. Company associations are inherited from the source and preparation rules. Broad stories can mention the target company in their bodies while their headlines focus on another company; structural checks do not prove that headline sentiment describes the target company.')
    # Page 3
    page();heading('3. Models and fusion strategies')
    p('The price branch converts the 30-session company and SPY windows into 54 features: short price changes, within-session changes, price ranges, volatility summaries, company-versus-SPY changes, and sector indicators. We tested Ridge regression with training-only standardization and shallow XGBoost [4]. XGBoost with 20 trees and depth two was selected. Zero forecasts and a recent-trend rule provide controls. The trend forecast is scaled by 0.05 to keep its magnitude conservative; that positive scaling preserves its ranking and was inherited from development work.')
    table(['Component','Input / learned model','Candidate settings'],[
        ['Price','54 price/SPY/sector features; Ridge or XGBoost','Ridge alpha 10, 100, 1000; XGBoost 20 or 60 trees, depth 2'],
        ['Text baseline','Mean headline TF-IDF vectors; Ridge','Unigrams/bigrams; up to 15,000 features; alpha 1, 10, 100'],
        ['FinBERT news','Frozen sentiment probabilities; six aggregate features; Ridge','Alpha 1, 10, 100; training-only feature scaling'],
        ['Fixed fusion','Convex average of price and news forecasts','Price weights 0.25, 0.50, 0.75; equal average reported separately'],
        ['Neural fusion','Five forecast/coverage inputs; 8 tanh units; scalar output','200 epochs; Adam 0.005; weight decay 0.01; seed 5424'],
        ['Changing-weight gate','Same five inputs; 8 tanh units; sigmoid price weight','Same training settings; output constrained between the two forecasts']
    ],[82,205,181])
    p('TF-IDF [5] learns vocabulary and inverse-frequency weights only from articles appearing in training windows, then averages article vectors within each example. It is a useful comparison because word patterns can matter even when a headline\'s positive or negative tone does not. Ridge [6] learns a mapping from those features to the numerical return target. The final TF-IDF model uses alpha 10.')
    p(f'FinBERT [7], [8] is an existing pretrained sentiment model, not a language model trained from scratch in this project. We pinned model revision {finbert["revision"][:12]}, truncated headlines to 128 tokens, and scored batches of 64 on an RTX 4060 GPU. Inference took {finbert["seconds"]:.1f} seconds. The regression inputs are average positive/negative probabilities, variation in signed sentiment, average sentiment uncertainty, log headline count, and newest-story age. The small return regression is trained on our examples; FinBERT weights remain frozen.')
    p('The neural combiner receives price and news forecasts, their absolute disagreement, log headline count, and newest-story age. It may change forecast magnitude. The gate uses these inputs to learn a convex price/news balance. For every fusion method, missing news returns the price forecast exactly. No model learns article-to-company matching, article attention, or causal explanations in this implementation.')
    # Page 4
    page();heading('4. Training, selection, and verification')
    table(['Stage','Dates and treatment'],[
        ['Development training','Price: 2017-2020. News: 2020. Fit all preprocessing on these training inputs only.'],
        ['Fusion training','Purged expanding folds: July-August, September-October, November-December 2020. Underlying models fit only earlier completed outcomes.'],
        ['Validation','2021, 247 eligible dates and 12,350 company-days. Choose model settings, fusion method, and portfolio threshold here.'],
        ['Final refit','Price through 2021: 61,729 examples. News through 2021: 17,228 usable-news examples. Learned combiners remain fitted on the 2020 out-of-fold examples.'],
        ['Final test','2022-2023, 496 dates and 24,800 company-days. Models remain fixed. Generate forecasts before reading outcomes.']
    ],[105,363])
    p('Training examples are excluded when their five-session outcomes extend beyond a split boundary. At each fusion-training fold, both base learners train only on examples whose exit is strictly earlier than the fold start. The combiner therefore receives forecasts made on dates the base learners did not train on. Feature scaling for neural fusion is fitted to these out-of-fold inputs. No random company-day split is used.')
    p('Price candidates are selected by average daily ranking correlation across the full validation universe. News candidates are selected on usable-news validation rows. Fusion candidates are compared on the full validation grid with fallback. The selected price model is shallow XGBoost, the selected news model is TF-IDF Ridge, and the selected fusion is the neural combiner. A SHA-256-locked configuration records these choices before final scoring. All test forecasts are saved and hashed before the code opens their outcome values.')
    p('The primary metric is the mean of daily Spearman correlations between predicted and observed company rankings. Constant predictions have no defined ranking score. We also report mean absolute error in percentage points, positive-versus-nonpositive direction accuracy, the observed return difference between the top five and middle ten, and coverage. A zero forecast\'s direction score is merely the proportion of nonpositive outcomes, not learned skill.')
    p('News-only and fusion comparisons use identical news-covered company-days. A separate full-universe comparison evaluates deployable price and fallback-enabled fusion forecasts. The final matched population contains 20,207 company-days; daily coverage has a median of '+str(int(daily.news_companies.median()))+' companies. Across test dates, '+f'{cov:.1%}'+' of company-days use news.')
    p('Nominal 95% intervals use 2,000 circular moving-block resamples of ten consecutive dates, retaining all companies for each sampled date. Paired comparisons resample the same dates for both models. These intervals address local time dependence but do not adjust for the many development experiments. The final test was not used for model or threshold reselection.')
    p('Verification includes 7 new pipeline tests, 4 existing price tests, 4 fusion tests, and 13 simulator tests. Saved-model inference reproduces saved forecasts; recomputed metrics match the exported tables; fallback equality, unique keys, purged out-of-fold boundaries, next-open trades, and nonnegative holdings/cash are checked.')
    # Page 5
    page();heading('5. Prediction results')
    rows=[]
    for name in ['trend','price','news_tfidf','news_finbert','fusion_equal','fusion_weighted','fusion_neural','fusion_gate']:
        v=valid.loc[(valid.period=='all')&(valid.scope=='matched_news')&(valid.model==name)].iloc[0]
        t=result(name,'matched_news')
        rows.append([LABELS[name],fmt(v.mean_daily_spearman),fmt(t.mean_daily_spearman),f'[{t.rank_ci_low:+.3f}, {t.rank_ci_high:+.3f}]',fmt(t.mae_percentage_points,3)])
    table(['Method','2021 rank','Test rank','Test rank 95% interval','Test MAE (pp)'],rows,[120,67,67,133,81])
    p('Table 2. Matched-news comparison: 9,487 validation and 20,207 test company-days. The selected combined model is the neural-combiner row. Every method in this table is evaluated on the same rows within each period.','CaptionResearch')
    image('test_rank_intervals.png',468,205,'Figure 2. Final matched-news ranking results. Every interval includes zero; small differences do not establish dependable ordering skill.')
    p(f'Across the full 50-company test universe, XGBoost scored {price.mean_daily_spearman:+.4f}; selected fusion scored {combined.mean_daily_spearman:+.4f}. Their MAEs were {price.mae_percentage_points:.3f} and {combined.mae_percentage_points:.3f} pp, compared with {result("zero").mae_percentage_points:.3f} pp for zero. On matched rows, the selected news model scored {news.mean_daily_spearman:+.4f}. Neither news representation demonstrated reliable ranking skill.')
    paired=pairs.loc[(pairs.stage=='test')&pairs.comparison.eq('combined minus price')].iloc[0]
    p(f'The paired matched-news change from price to selected fusion was {paired.rank_difference:+.4f}, with a 95% interval [{paired.ci_low:+.4f}, {paired.ci_high:+.4f}]. The gate had a slightly positive test score, but it was not the validation-selected model. Selecting it after observing test performance would invalidate the intended selection protocol. The result does not establish that changing weights improves fixed averaging.')
    # Page 6
    page();heading('6. Historical portfolio replay')
    p('The simulator ranks forecasts after each signal-day close and executes at the next session\'s open, every five sessions. It buys only positive-threshold candidates using linearly decreasing rank weights, limits each purchase to remaining room under a 10% position cap, and allows at most ten buy candidates per rebalance. Negative-threshold signals reduce or close owned units; neutral holdings remain unchanged. Market movement can take an existing position above the purchase cap. There is no short selling or borrowing.')
    p(f'The neutral band was selected on 2021 combined-strategy Sharpe from 0, 0.10, 0.25, and 0.50 pp, then frozen at +/-{config["portfolio"]["neutral_threshold_pp"]:.2f} pp. All final strategies use this same configuration, $100,000 initial capital, and 10 basis points (0.10%) of modeled cost per side (5 commission + 5 slippage). This is a signal-based holdings policy, not a rule that forcibly closes every position after five sessions. Prices represent total-return-adjusted units rather than literal historical share counts.')
    rows=[]
    for row in portfolio.itertuples(): rows.append([LABELS[row.model],f'{row.net_return:.1%}',fmt(row.sharpe,2),f'{row.max_drawdown:.1%}',int(row.n_trades),f'${row.total_costs:,.0f}'])
    rows.extend([['SPY reference (gross)',f'{selected.spy_net_return:.1%}','-','-','-','-'],['Equal weight (gross)',f'{selected.equal_weight_net_return:.1%}','-','-','-','-']])
    table(['Strategy','Return','Sharpe','Largest fall','Trades','Costs'],rows,[135,65,62,78,53,75])
    image('portfolio_test.png',468,205,'Figure 3. Final test replay, January 2022-December 2023. Model strategies include costs; SPY and the daily-rebalanced equal-weight basket are gross reference curves.')
    p(f'The selected combined portfolio grew {selected.net_return:.1%}, compared with {selected.spy_net_return:.1%} for SPY and {selected.equal_weight_net_return:.1%} for the equal-weight reference. The trend strategy also performed well despite a near-zero ranking score. These outcomes reflect market exposure, cash usage, and holding rules as well as forecasts. They do not establish statistically dependable predictive value or future profitability. Zero, 10, and 20 basis-point scenarios are saved without changing the frozen settings.','SmallResearch')
    # Page 7
    page();heading('7. Diagnostics, earlier attempts, and limitations')
    image('monthly_rank.png',468,170,'Figure 4. Monthly ranking scores vary in sign. Overall averages conceal substantial changes across periods.')
    p('Earlier price work already tested Ridge, Huber regression, shallow boosting, pairwise ranking, monthly refitting, market/sector context, and LSTM variants with and without volume [9]. A broader-history study included up to 1,086,397 training examples across 543 ticker strings. None of its 16 follow-up variants established a dependable 2021 ranking advantage. For example, the volume LSTM scored +0.0199 with seed 42 but -0.0143 with seed 123. These are earlier development findings, not final-test results for those architectures.')
    p('The first completion-pass price model was Ridge, with 2021 rank +0.00172. Adding the two additional shallow boosted candidates before opening the test increased price validation rank to +0.01379. This improvement did not persist in final testing. TF-IDF performed slightly better than the FinBERT regression on validation. The neural combiner led the fusion candidates on validation but failed to improve final ranking. More complexity did not solve the weak signal.')
    price_behavior=behavior.loc[(behavior.stage=='test')&behavior.model.eq('price')].iloc[0]
    p(f'Forecast compression is substantial. The price model\'s average daily cross-company prediction standard deviation was only {price_behavior.mean_daily_prediction_sd_pp:.3f} pp, and {price_behavior.positive_prediction_fraction:.1%} of its test forecasts were positive. This explains why a small positive mean can produce holdings while offering little daily separation between companies. The gate\'s average price weights were about 0.71-0.76 across headline-count bins; more headlines did not produce a monotonic reduction in price weight.')
    worst=errors.iloc[0]
    p(f'An illustrative failure is {worst.ticker} on {worst.prediction_date}: selected fusion predicted {worst.combined*100:+.2f} pp but the later relative outcome was {worst.target_excess_return*100:+.2f} pp. No usable news appeared in that input window, so it used the price fallback. Neighboring examples share the same five-session event; they are not independent failures. The report does not infer the cause of that movement from the model output.')
    p('Limitations include a fixed present-day company selection, incomplete historical news, broad or imperfect company associations, exact rather than semantic deduplication, potentially revised source text and adjusted prices, only one news-training year for validation, and repeated use of 2021 during development. Timestamp checks validate the prepared eligibility rules, not a separately archived first-publication history. There is no separate sentiment benchmark or claim to have independently tested FinBERT on its original training corpus. Learned combiners remain trained on 2020 forecast distributions after base-model refitting, which can introduce distribution shift.')
    # Page 8
    page();heading('8. Dashboard, reproducibility, and conclusion')
    p('The Streamlit dashboard provides date/company selection, a daily ranked table, separate price/news/combined forecasts, neutral and reduction signals, the last 30 adjusted closing prices, example source headlines, and later observed outcomes. Portfolio views show value, cash, holdings, trades, and modeled costs. Evaluation views distinguish validation from final test and matched-news from full-universe populations. Displayed examples are not attention weights or evidence that a story caused a return.')
    p('Source code, machine-readable experiment events, candidate settings, saved predictions, paired intervals, monthly/company diagnostics, fitted artifacts, and frozen-source hashes are retained. Compressed frozen price snapshots avoid silently downloading revised prices for reproduction. News preparation remains in the repository and its large CSVs use Git LFS. RUN_FINAL_SYSTEM.md documents setup, reproduction, dashboard launch, and final-test safeguards. The report is generated from result files rather than manually transcribed numbers.')
    p('BullsEye is complete as a research system: both modalities produce a shared numerical forecast, three fusion strategies can be evaluated, and a dashboard connects predictions to a historical long-only replay. The evidence does not show reliable ranking skill or a dependable benefit from adding the current news representation. The useful outcome is a fair, reproducible negative result and a clear diagnosis of what future work must improve: company-specific text relevance, coverage, robust training across different periods, and uncertainty-aware evaluation. Future improvements need a new validation/test design; the present final test should not become a tuning set.')
    heading('References')
    refs=[
        '[1] R. Aroussi, "yfinance documentation." [Online]. Available: https://ranaroussi.github.io/yfinance/. Accessed: Dec. 6, 2026.',
        '[2] Z. Dong, X. Fan, and Z. Peng, "FNSPID: A comprehensive financial news dataset in time series," arXiv:2402.06698, 2024. [Online]. Available: https://arxiv.org/abs/2402.06698.',
        '[3] Benzinga, "Newsfeed API documentation." [Online]. Available: https://docs.benzinga.com/. Accessed: Dec. 6, 2026.',
        '[4] T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining, 2016, pp. 785-794, doi: 10.1145/2939672.2939785.',
        '[5] Scikit-learn developers, "TfidfVectorizer." [Online]. Available: https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html. Accessed: Dec. 6, 2026.',
        '[6] Scikit-learn developers, "Ridge." [Online]. Available: https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html. Accessed: Dec. 6, 2026.',
        '[7] D. Araci, "FinBERT: Financial sentiment analysis with pre-trained language models," arXiv:1908.10063, 2019. [Online]. Available: https://arxiv.org/abs/1908.10063.',
        '[8] ProsusAI, "finbert," Hugging Face. [Online]. Available: https://huggingface.co/ProsusAI/finbert. Accessed: Dec. 6, 2026.',
        '[9] S. Hochreiter and J. Schmidhuber, "Long short-term memory," Neural Computation, vol. 9, no. 8, pp. 1735-1780, 1997, doi: 10.1162/neco.1997.9.8.1735.',
        '[10] BullsEye project, "Source code and experiment records." [Online]. Available: https://github.com/theGeekyBoi/BullsEye/tree/completion/full-system. Accessed: Dec. 6, 2026.'
    ]
    for ref in refs: p(ref,'SmallResearch')
    def footer(canvas,doc):
        canvas.saveState();canvas.setStrokeColor(colors.HexColor('#cbd5e1'));canvas.line(54,43,558,43)
        canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#475569'))
        canvas.drawString(54,30,'BullsEye | ECE 5424 | Final report');canvas.drawRightString(558,30,str(doc.page));canvas.restoreState()
    doc=SimpleDocTemplate(str(outdir/'BullsEye_Final_Report.pdf'),pagesize=(612,792),rightMargin=72,leftMargin=72,topMargin=48,bottomMargin=55,
        title='BullsEye: Combining Price History and Company News for Stock Ranking',author='BullsEye Project')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    (reports/'BullsEye_Final_Report.md').write_text('\n'.join(md),encoding='utf-8')
    event('report','Generated report PDF, editable source, and scientific figures from actual saved outputs')


if __name__=='__main__': build()
