from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT = Path(r'C:\Users\ado19\Documents\Codex\2026-10-11\rea')
OUT = ROOT / 'outputs' / 'multimodal_stock_prediction_proposal_expanded.docx'
FLOW = ROOT / 'work' / 'model_flow.png'
OUT.parent.mkdir(parents=True, exist_ok=True)
FLOW.parent.mkdir(parents=True, exist_ok=True)

def flowchart():
    im = Image.new('RGB', (2000, 840), 'white')
    d = ImageDraw.Draw(im)
    regular = ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 32)
    bold = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', 34)
    small = ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 29)
    def box(x0,y0,x1,y1,lines,fill='#F2F4F6',font=regular):
        d.rounded_rectangle((x0,y0,x1,y1), radius=18, fill=fill, outline='#303840', width=3)
        sizes=[d.textbbox((0,0),s,font=font)[2] for s in lines]
        line_h=44
        top=(y0+y1-len(lines)*line_h)//2
        for j,s in enumerate(lines): d.text(((x0+x1-sizes[j])//2,top+j*line_h),s,font=font,fill='#111111')
    def arrow(x0,y0,x1,y1):
        d.line((x0,y0,x1,y1),fill='#303840',width=5)
        if y1>y0 and abs(x1-x0)<10:
            d.polygon([(x1-12,y1-14),(x1+12,y1-14),(x1,y1+5)],fill='#303840')
        else:
            import math
            a=math.atan2(y1-y0,x1-x0)
            p1=(x1-20*math.cos(a-.48),y1-20*math.sin(a-.48))
            p2=(x1-20*math.cos(a+.48),y1-20*math.sin(a+.48))
            d.polygon([p1,p2,(x1,y1)],fill='#303840')
    box(50,35,900,150,['Historical stock and benchmark prices'],font=bold)
    box(1100,35,1950,150,['Timestamped company and sector news'],font=bold)
    arrow(475,150,475,200); arrow(1525,150,1525,200)
    box(50,205,900,340,['30-session market features','As-of close cutoff'],font=regular)
    box(1100,205,1950,340,['Entity matching and article window','FinBERT embeddings plus sentiment'],font=regular)
    arrow(475,340,475,395); arrow(1525,340,1525,395)
    box(50,400,900,535,['Quantitative LSTM','Market-only forecast'],fill='#E8EEF4',font=regular)
    box(1100,400,1950,535,['Article aggregation and return head','News-only forecast'],fill='#E8EEF4',font=regular)
    arrow(475,535,800,610); arrow(1525,535,1200,610)
    box(630,610,1370,710,['Fixed weight  |  Small MLP  |  Adaptive gate'],fill='#DFE9F2',font=bold)
    arrow(1000,710,1000,745)
    box(360,750,1640,830,['Five-day excess-return forecast  →  stock ranking  →  evaluation'],font=small)
    im.save(FLOW, dpi=(300,300))
flowchart()

doc=Document()
sec=doc.sections[0]
sec.top_margin=Inches(.77); sec.bottom_margin=Inches(.72)
sec.left_margin=Inches(.79); sec.right_margin=Inches(.79)
sec.header_distance=Inches(.32); sec.footer_distance=Inches(.35)

styles=doc.styles
normal=styles['Normal']; normal.font.name='Times New Roman'; normal.font.size=Pt(10.5); normal.font.color.rgb=RGBColor(0,0,0)
normal.paragraph_format.space_after=Pt(5); normal.paragraph_format.line_spacing=1.13
for name,size,before,after in [('Title',15.5,0,7),('Heading 1',11.8,12,5),('Heading 2',10.6,8,3)]:
    s=styles[name]; s.font.name='Times New Roman'; s.font.size=Pt(size); s.font.bold=True; s.font.color.rgb=RGBColor(0,0,0)
    s.paragraph_format.space_before=Pt(before); s.paragraph_format.space_after=Pt(after); s.paragraph_format.keep_with_next=True
    pr=s._element.get_or_add_pPr(); bd=pr.find(qn('w:pBdr'))
    if bd is not None: pr.remove(bd)
styles['Title'].paragraph_format.line_spacing=1.0
sm=styles.add_style('Small Academic',WD_STYLE_TYPE.PARAGRAPH); sm.base_style=normal; sm.font.size=Pt(9.2)
sm.paragraph_format.space_after=Pt(3); sm.paragraph_format.line_spacing=1.05
cap=styles.add_style('Figure Caption',WD_STYLE_TYPE.PARAGRAPH); cap.base_style=normal; cap.font.size=Pt(9.2)
cap.paragraph_format.space_before=Pt(3); cap.paragraph_format.space_after=Pt(6)

def H(t,level=1): doc.add_paragraph(t,style=f'Heading {level}')
def P(t='',style=None): return doc.add_paragraph(t,style=style)
def B(t):
    p=doc.add_paragraph(style='Normal'); p.style='List Bullet'; p.paragraph_format.left_indent=Inches(.27)
    p.paragraph_format.first_line_indent=Inches(-.12); p.paragraph_format.space_after=Pt(3); p.add_run(t); return p
def boldlead(lead,rest):
    p=doc.add_paragraph(); p.add_run(lead).bold=True; p.add_run(rest); return p
def hyperlink(paragraph,text,url):
    part=paragraph.part; rid=part.relate_to(url,RT.HYPERLINK,is_external=True)
    h=OxmlElement('w:hyperlink'); h.set(qn('r:id'),rid)
    r=OxmlElement('w:r'); pr=OxmlElement('w:rPr')
    col=OxmlElement('w:color'); col.set(qn('w:val'),'000000'); pr.append(col)
    under=OxmlElement('w:u'); under.set(qn('w:val'),'single'); pr.append(under)
    r.append(pr); t=OxmlElement('w:t'); t.text=text; r.append(t); h.append(r); paragraph._p.append(h)
def borders(cell):
    tcPr=cell._tc.get_or_add_tcPr(); b=tcPr.first_child_found_in('w:tcBorders')
    if b is None: b=OxmlElement('w:tcBorders'); tcPr.append(b)
    for side in ('top','left','bottom','right'):
        n=b.find(qn('w:'+side))
        if n is None: n=OxmlElement('w:'+side); b.append(n)
        n.set(qn('w:val'),'single'); n.set(qn('w:sz'),'4'); n.set(qn('w:color'),'D9D9D9')
def shade(cell,fill):
    x=OxmlElement('w:shd'); x.set(qn('w:fill'),fill); cell._tc.get_or_add_tcPr().append(x)
def margins(cell):
    pr=cell._tc.get_or_add_tcPr(); m=pr.first_child_found_in('w:tcMar')
    if m is None: m=OxmlElement('w:tcMar'); pr.append(m)
    for edge in ('top','start','bottom','end'):
        x=OxmlElement('w:'+edge); x.set(qn('w:w'),'75'); x.set(qn('w:type'),'dxa'); m.append(x)
def table(headers,rows,widths,link_col=None):
    t=doc.add_table(rows=1,cols=len(headers)); t.autofit=False; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for j,w in enumerate(widths): t.columns[j].width=Inches(w)
    for j,head in enumerate(headers):
        c=t.rows[0].cells[j]; c.width=Inches(widths[j]); c.text=head; shade(c,'E8ECEF')
    for ri,row in enumerate(rows):
        cells=t.add_row().cells
        for j,val in enumerate(row):
            c=cells[j]; c.width=Inches(widths[j])
            if link_col is not None and j==link_col and isinstance(val,tuple):
                c.text=''; hyperlink(c.paragraphs[0],val[0],val[1])
            else: c.text=str(val)
            if ri%2: shade(c,'F8F9FA')
    for row in t.rows:
        for c in row.cells:
            c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; borders(c); margins(c)
            for p in c.paragraphs:
                p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.05
                for r in p.runs: r.font.size=Pt(9.1)
    for c in t.rows[0].cells:
        for r in c.paragraphs[0].runs: r.bold=True
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
    for row in t.rows:
        row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
    doc.add_paragraph().paragraph_format.space_after=Pt(0)
    return t

title=doc.add_paragraph('Multimodal Prediction of Market Relative Stock Returns from Financial News and Price History',style='Title')
P('Advanced Machine Learning Research Proposal  |  Research period October 11–December 5, 2026',style='Small Academic')

H('A  Abstract')
P('This project will build and evaluate a multimodal system that predicts whether a stock will outperform the S&P 500 over the next five trading sessions. A quantitative branch will learn from recent prices, volume, volatility, and market conditions; a qualitative branch will use a pretrained financial-language encoder to represent timestamped company and sector news. Both branches will predict the same forward market-relative return. We will compare standalone models with a fixed weighted average, a small neural fusion model, and a context-dependent gate. The study will use approximately 30–50 stocks, a chronological training/validation/test design, purged label windows, and a final held-out evaluation of forecast accuracy, daily stock rankings, and a transaction-cost-aware backtest. The primary deliverable is a reproducible analysis of when news contributes information beyond market history, accompanied by documented code and a demonstration dashboard.')

H('B  Specific Aims')
B('Build a market-only forecasting branch: simple baselines, XGBoost, and a compact LSTM trained on thirty-session sequences.')
B('Build a news-only branch that turns company-specific and industry-wide articles into stock-date representations and a five-session return forecast.')
B('Compare fixed-weight, learned nonlinear, and adaptive gated fusion under identical data splits and targets.')
B('Measure forecasting, ranking, robustness, and hypothetical portfolio outcomes on untouched future dates; publish the full protocol and negative as well as positive results.')

H('C  Background and Rationale')
P('Historical market data can encode trend, liquidity, and volatility, but prices may not fully express newly released information at the time a prediction is made. Financial text offers another signal, yet general sentiment does not equal stock impact. A rise in oil prices may be favorable to a producer and unfavorable to an airline. Financial-domain language models are therefore useful starting points [3], [4], while the relationship between an article and a particular company’s later return must be learned separately. LSTMs support sequential market modeling [1]; XGBoost is a strong benchmark on engineered tabular features [2]. Earlier text-and-price research establishes the multimodal setting [6], and FNSPID supplies a large paired data source [7]. The proposed contribution is a controlled comparison of information sources and fusion mechanisms, with special attention to timing, coverage, and leakage.')

H('D  Research Design and Method')
H('Prediction task and point in time information',2)
P('The observation unit is one stock i at the close of trading session t. The primary target is the stock’s split/dividend-consistent return from the open of t+1 through the close of t+5 minus the return of an S&P 500 tracking benchmark over the same entry and exit times. A single market calendar, entry convention, and corporate-action treatment will be fixed before training. The input snapshot contains the stock identifier and sector, approximately thirty completed sessions of market features, and news verifiably available by the t close. The output is a real-valued expected excess return for every eligible stock; sorted outputs form a daily ranking. Buy/sell/hold indicators, if shown, will be derived from predeclared forecast thresholds and will not be an independently trained target.')

pic=doc.add_paragraph(); pic.alignment=WD_ALIGN_PARAGRAPH.CENTER
pic.add_run().add_picture(str(FLOW),width=Inches(6.75))
P('Figure 1. Point in time market and news inputs feed separate return predictors; three fusion rules are compared before ranking and evaluation.',style='Figure Caption')

H('Data processing and safeguards',2)
B('Freeze the stock universe using sector diversity, historical price completeness, and training-period news coverage. Record historical ticker changes and S&P 500 membership where available; disclose any surviving universe bias.')
B('Audit news timestamp timezone and precision. Deduplicate syndicated or repeated articles. Associate articles with companies and sectors by ticker/name matching and manual spot checks of ambiguous names.')
B('Build market features only from completed sessions: returns, high–low range, volume changes, moving averages, momentum, RSI, and rolling volatility. Fit imputers and scaling parameters on training data only.')
B('Define a fixed recent-news window and cap the number of articles per stock-date for reproducible training. Retain article count and a missing-news mask; never encode absent coverage as neutral sentiment.')
B('Reconcile adjusted prices, splits, dividends, missing sessions, and benchmark timestamps before label creation. If complete matching open/close histories cannot be obtained under the data budget, revise the return convention before any test results are seen and apply it consistently to all models.')

H('Quantitative branch',2)
P('The principal quantitative model is a one- or two-layer LSTM that reads thirty ordered sessions and maps its final temporal state through a small regression head. It will be trained with Huber loss, early stopping, weight decay, and training-period feature scaling. A stock identifier embedding may be included if validation shows benefit, but the model must not memorize individual stock means in place of learning temporal patterns. XGBoost will use comparable lagged returns and summary features. Zero excess return and simple momentum rules provide essential lower-complexity baselines. Quantitative model selection will be based on the validation period, not the final test period.')

H('Qualitative branch',2)
P('The article encoder will start from the open financial-domain checkpoint finbert-pretrain [4], [10], rather than random initialization. Headlines and legally available article text will be tokenized with a fixed length cap. A compact article-level attention or weighted pooling module will aggregate up to a predefined maximum of eligible articles. The pooled representation will include article count, relevance, sentiment probabilities, and company-versus-sector coverage. Stock and sector identifiers allow the same broad event to have different learned effects across companies. A regression head will output the five-session excess return. A sentiment-only aggregation model will serve as a simpler comparator; linguistic sentiment is treated as an intermediate feature, not as the return target.')
P('Financial PhraseBank [5], [9] may be used to adapt a sentiment head on a pretrained encoder. To avoid circular evaluation, any checkpoint already trained on PhraseBank, such as ProsusAI/finbert [11], will not be scored on reused PhraseBank examples as though they were unseen. Return prediction itself is supervised with FNSPID stock-date examples. The training plan begins with a frozen encoder and a trainable aggregation/head, then tests limited upper-layer fine-tuning if validation data and compute permit. For sparse coverage, a documented headline-only fallback keeps the news branch feasible.')

H('Fusion architecture',2)
P('Each branch generates an out-of-sample prediction for the same stock-date. Fixed fusion uses one validation-selected global weight on the two forecasts. A small MLP receives the forecasts and a limited set of branch representations to learn nonlinear interactions. The adaptive gate outputs a news weight from article count, sentiment agreement, recent volatility, and disagreement between branches. The final gated forecast is a weighted average of the branch forecasts; its no-news path favors the market branch. We will inspect gate weights by news activity and volatility to see whether learned behavior matches the data. The MLP and gate will be regularized and kept small to limit capacity-driven overfitting.')
H('Training sequence and implementation',2)
P('The data pipeline will first materialize dated stock snapshots and immutable train, validation, and test manifests. Market baselines and the LSTM will then be fitted without news inputs. Separately, the news encoder and aggregation head will be trained on the same stock-date labels. The two branches will be evaluated alone before fusion is attempted. Each expanding training fold will refit the branches using only earlier observations and issue predictions for the next fold; a five-session purge separates a fold’s training labels from its prediction dates. The resulting aligned predictions train the MLP and gate. Validation data choose the fixed weight, learning rates, regularization, article cap, and stopping points. After these choices are frozen, the final models will issue test-period forecasts once. Model versions, random seeds, feature definitions, dataset hashes, and excluded records will be logged so the comparison can be reproduced.')

H('E  Datasets and Experimental Protocol')
H('Planned data resources',2)
P('The data audit will establish whether the proposed period and universe are feasible before model fitting. The source names in Table 1 link directly to each database or service; its role is stated beside it. FNSPID and PhraseBank are core sources; other sources are conditional or optional. No paid subscription is assumed. The current Alpha Vantage documentation lists its full adjusted daily endpoint as premium [12], so that endpoint is not treated as guaranteed free historical coverage.')
table(['Data source and link','Planned use','Status'],[
    (('FNSPID [8]','https://huggingface.co/datasets/Zihan1004/FNSPID'),'Primary historical financial news, stock prices, timestamps, and ticker associations; filter to the chosen universe and audit each field.','Core'),
    (('Financial PhraseBank [9]','https://huggingface.co/datasets/takala/financial_phrasebank'),'Labeled positive/neutral/negative financial sentences for optional sentiment-head adaptation and a sentiment-only comparator.','Core'),
    (('Alpha Vantage daily data [12]','https://www.alphavantage.co/documentation/'),'Possible supplemental market and benchmark OHLCV or cross-check, only if the needed history is available under permitted access.','Conditional'),
    (('GDELT data [13]','https://gdeltproject.org/data.html'),'Recent article discovery and metadata for a demonstration; not assumed to supply full historical article text.','Optional'),
    (('SEC EDGAR APIs [14]','https://www.sec.gov/search-filings/edgar-application-programming-interfaces'),'Possible filing dates and public company context for later extension; not part of the initial return model.','Optional'),
], [1.9,3.9,.82],link_col=0)
P('Table 1. Linked data sources and intended roles. Access, article text rights, and price completeness will be recorded in the feasibility audit.',style='Figure Caption')

H('Dataset assembly and splits',2)
P('The candidate universe contains 30–50 stocks from technology, financials, health care, energy, industrials, consumer, and communications sectors. Selection rules and ticker mappings will be documented before the held-out period is inspected. Each processed record will retain the stock, decision date/cutoff, market sequence, eligible article identifiers, news masks and features, stock and benchmark forward returns, and the final relative-return label. We will store provenance for every feature and label so its availability at the cutoff can be checked.')
P('The candidate date split is 2017–2020 training, 2021 validation, and 2022–2023 test, adjusted only if coverage audits require it. All companies share the same boundaries. At least five sessions near each boundary will be purged where labels overlap the next period. Hyperparameters and architecture choices are selected on validation data. To train fusion fairly, base branches will generate expanding-window out-of-fold predictions within the training period; those predictions, rather than their in-sample fitted outputs, form the fusion training set. The final test remains untouched until all comparisons, backtest rules, and transaction-cost assumptions are locked.')

H('Model comparisons and ablations',2)
B('Market-only: zero-return, momentum, XGBoost, and LSTM. News-only: sentiment aggregation and contextual transformer-based predictor.')
B('Fusion: fixed-weight average, small MLP, and adaptive gate, trained on the same aligned stock-date observations.')
B('News ablations: remove sentiment; remove sector coverage; use company-only versus company-plus-sector articles; vary article cap and news availability.')
B('Robustness slices: sector, company news volume, volatility level, and distinct historical market periods. Use rolling-origin repeats if the audited sample supports them.')

H('F  Testing, Validation, and Verification')
H('Predictive evaluation',2)
P('The primary endpoint is mean daily cross-sectional Spearman rank correlation between predicted and realized market-relative returns. Ranking is primary because the system’s actionable output is a stock order, not an exact price. Secondary metrics are MAE, RMSE, and the share of correctly predicted positive/negative excess-return signs. Metrics will be computed over common eligible stock-date sets so a model cannot appear stronger merely because it covered easier cases. We will report sample counts and missing-news rates for every split, as well as mean and dispersion across dates. Paired date-blocked bootstrap intervals on differences in daily rank correlation will express uncertainty without treating highly correlated stock-days as independent.')
P('The five-session target creates overlapping outcomes on adjacent decision dates. Confidence intervals will therefore resample contiguous blocks of dates at least as long as the target horizon, with all stocks for a date kept together. We will show the paired difference between each fusion method and the stronger standalone branch, and between the gate and fixed fusion, rather than comparing separately rounded summary scores. Directional accuracy will also be compared with a zero-excess-return predictor, since a seemingly high sign score can arise from an imbalanced test period. Validation performance will be reported separately from final test performance so the reader can see any deterioration after model selection.')

H('Historical portfolio simulation',2)
P('At a fixed weekly close, the simulation ranks the eligible stocks, selects the five highest forecasts, enters equal-weight positions at the next opening price, and exits at the close of the fifth subsequent session. It will compare this portfolio with the S&P 500 benchmark and an equal-weight portfolio of the selected universe. The simulation will report cumulative and annualized return, Sharpe ratio, maximum drawdown, turnover, and results under multiple prespecified transaction-cost assumptions. Corporate actions, unavailable openings, and delistings will be handled by documented rules. Results are hypothetical and will be interpreted as a diagnostic of ranking quality, not a profitability guarantee.')
P('The main simulation will be long-only with no leverage or shorting. We will specify the weekly decision weekday and keep it fixed across all models; positions will be rebalanced only when the prior five-session hold ends. Turnover will be measured from actual portfolio weight changes, and transaction costs will be applied on entry and exit rather than deducted once from gross returns. At minimum, a zero-cost view and two positive per-side cost scenarios will be shown. The benchmark will follow the same decision dates, avoiding a favorable comparison caused by a different holding calendar. If an eligible stock lacks a valid next opening price, a preset missing-price rule will be applied to every strategy and documented in the result counts.')

H('Verification gates and failure analysis',2)
B('Run automated checks that each article timestamp and every numerical feature precede the decision cutoff, and that no forward label overlaps a training/validation/test boundary.')
B('Check that train-only preprocessing, article deduplication, and out-of-fold fusion predictions prevent direct or indirect leakage. Review a sample of company and sector article assignments by hand.')
B('Compare the fused system with the strongest standalone branch and simple baselines on the same dates; report paired uncertainty and the size of any improvement or degradation.')
B('Inspect errors around high-impact news, low-coverage days, sector shifts, and the 2022 market regime. Report coverage bias, remaining survivorship bias, sensitivity to price source, and any failed data-quality assumptions.')
P('A final audit will trace a sample of forecasts back to the exact market rows and article identifiers used to create them. We will verify that a repeated or syndicated article cannot appear in a test prediction through a training-only aggregate, and that benchmark prices were aligned to the stock’s tradable sessions. Acceptance for the research deliverable means every model has an executable training recipe, every reported metric can be regenerated from saved predictions and labels, and every limitation that could change the conclusion is stated in the paper. The dashboard will consume saved model outputs so its numbers match the evaluation tables.')
P('A lightweight Streamlit dashboard will present historical prices and news, the two branch forecasts, fusion output, ranking, and realized outcomes for selected dates. It is an interpretability and demonstration interface; displayed article weights describe the model’s associations and are not causal explanations.')
H('Research products and interpretation',2)
P('The final research package will include the source-selection rules, stock universe and ticker map, point in time feature definitions, dated split manifests, preprocessing and training scripts, selected hyperparameters, saved stock-date predictions, and metric calculations. Article text will be redistributed only where source terms permit; otherwise the reproducibility package will retain identifiers and instructions for authorized retrieval. The paper will show both aggregate tables and representative failure cases, including news that appears positive but precedes underperformance, and periods when the gate assigns little weight to text. We will separate a change in statistical ranking from an economically meaningful change after costs. If the news branch or gate does not improve on simpler methods, the conclusion will describe the measured limitation and the coverage or regime conditions under which it occurred. Any change to the stock universe, label convention, or test dates prompted by the feasibility audit will be dated and justified before test evaluation.')

doc.add_page_break()
H('G  Timeline and Milestones')
table(['Period','Work','Completion evidence'],[
    ('Oct 11–16','Feasibility audit and protocol','Universe, source coverage, timing convention, labels, and splits frozen'),
    ('Oct 17–23','Data engineering','Reproducible stock-date table, article joins, and leakage checks'),
    ('Oct 24–Nov 6','Standalone models','Baselines, LSTM, news model, and validation report'),
    ('Nov 7–20','Fusion and ablations','Fixed, MLP, and gated results; news-component comparisons'),
    ('Nov 21–27','Test and backtest','Held-out metrics, uncertainty intervals, robustness, and cost sensitivity'),
    ('Nov 28–Dec 5','Research deliverables','Final paper, reproducible code, and dashboard demonstration'),
],[1.05,1.8,3.77])
P('If time or data coverage is limited, the dashboard and optional GDELT/EDGAR work will be reduced first. The essential deliverable remains a valid stock-date dataset, two independently evaluated predictive branches, at least one trained fusion model, and a documented held-out comparison.')

H('H  Key References')
refs=[
'[1] S. Hochreiter and J. Schmidhuber, “Long short-term memory,” Neural Computation, vol. 9, no. 8, pp. 1735–1780, 1997, doi: 10.1162/neco.1997.9.8.1735.',
'[2] T. Chen and C. Guestrin, “XGBoost: A scalable tree boosting system,” in Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining, 2016, pp. 785–794, doi: 10.1145/2939672.2939785.',
'[3] D. Araci, “FinBERT: Financial sentiment analysis with pre-trained language models,” arXiv:1908.10063, 2019. [Online]. Available: https://arxiv.org/abs/1908.10063',
'[4] Y. Yang, M. C. S. Uy, and A. Huang, “FinBERT: A pretrained language model for financial communications,” arXiv:2006.08097, 2020. [Online]. Available: https://arxiv.org/abs/2006.08097',
'[5] P. Malo, A. Sinha, P. Korhonen, J. Wallenius, and P. Takala, “Good debt or bad debt: Detecting semantic orientations in economic texts,” J. Assoc. Inf. Sci. Technol., vol. 65, no. 4, pp. 782–796, 2014, doi: 10.1002/asi.23062.',
'[6] Y. Xu and S. B. Cohen, “Stock movement prediction from tweets and historical prices,” in Proc. 56th Annu. Meeting Assoc. Comput. Linguistics, 2018, pp. 1970–1979, doi: 10.18653/v1/P18-1183.',
'[7] Z. Dong, X. Fan, and Z. Peng, “FNSPID: A comprehensive financial news dataset in time series,” arXiv:2402.06698, 2024. [Online]. Available: https://arxiv.org/abs/2402.06698',
'[8] Zihan1004, “FNSPID,” Hugging Face Datasets. [Online]. Available: https://huggingface.co/datasets/Zihan1004/FNSPID. Accessed: Oct. 11, 2026.',
'[9] P. Takala, “Financial PhraseBank,” Hugging Face Datasets. [Online]. Available: https://huggingface.co/datasets/takala/financial_phrasebank. Accessed: Oct. 11, 2026.',
'[10] Y. Yang, “finbert-pretrain,” Hugging Face. [Online]. Available: https://huggingface.co/yiyanghkust/finbert-pretrain. Accessed: Oct. 11, 2026.',
'[11] ProsusAI, “finbert,” Hugging Face. [Online]. Available: https://huggingface.co/ProsusAI/finbert. Accessed: Oct. 11, 2026.',
'[12] Alpha Vantage, “API documentation.” [Online]. Available: https://www.alphavantage.co/documentation/. Accessed: Oct. 11, 2026.',
'[13] The GDELT Project, “Data: Querying, analyzing and downloading.” [Online]. Available: https://gdeltproject.org/data.html. Accessed: Oct. 11, 2026.',
'[14] U.S. Securities and Exchange Commission, “EDGAR application programming interfaces.” [Online]. Available: https://www.sec.gov/search-filings/edgar-application-programming-interfaces. Accessed: Oct. 11, 2026.',
]
for r in refs:
    p=P(r,style='Small Academic'); p.paragraph_format.left_indent=Inches(.22); p.paragraph_format.first_line_indent=Inches(-.22)

footer=sec.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
footer.add_run('Research Proposal  •  ')
fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); footer._p.append(fld)
for r in footer.runs: r.font.name='Times New Roman'; r.font.size=Pt(8.5)

doc.core_properties.title='Multimodal Prediction of Market Relative Stock Returns from Financial News and Price History'
doc.core_properties.subject='Advanced Machine Learning Research Proposal'
doc.core_properties.author=''
doc.save(OUT)
print(OUT)
