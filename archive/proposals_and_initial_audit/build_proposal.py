from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

OUT = Path(r'C:\Users\ado19\Documents\Codex\2026-10-11\rea\outputs\multimodal_stock_prediction_proposal.docx')
OUT.parent.mkdir(parents=True, exist_ok=True)

doc = Document()
sec = doc.sections[0]
sec.top_margin = Inches(.70)
sec.bottom_margin = Inches(.68)
sec.left_margin = Inches(.77)
sec.right_margin = Inches(.77)

styles = doc.styles
normal = styles['Normal']
normal.font.name = 'Aptos'
normal.font.size = Pt(10.3)
normal.font.color.rgb = RGBColor(0, 0, 0)
normal.paragraph_format.space_after = Pt(5)
normal.paragraph_format.line_spacing = 1.08

title = styles['Title']
title.font.name = 'Aptos Display'
title.font.size = Pt(16)
title.font.bold = True
title.font.color.rgb = RGBColor(0, 0, 0)
title.paragraph_format.space_before = Pt(0)
title.paragraph_format.space_after = Pt(5)
title.paragraph_format.keep_with_next = True
tp = title._element.get_or_add_pPr()
border = tp.find(qn('w:pBdr'))
if border is not None:
    tp.remove(border)

for name, size, before, after in [('Heading 1', 11.6, 10, 4), ('Heading 2', 10.5, 7, 2)]:
    s = styles[name]
    s.font.name = 'Aptos'
    s.font.size = Pt(size)
    s.font.bold = True
    s.font.color.rgb = RGBColor(0, 0, 0)
    s.paragraph_format.space_before = Pt(before)
    s.paragraph_format.space_after = Pt(after)
    s.paragraph_format.keep_with_next = True

small = styles.add_style('Small text', WD_STYLE_TYPE.PARAGRAPH)
small.base_style = normal
small.font.size = Pt(8.8)
small.paragraph_format.space_after = Pt(3)
small.paragraph_format.line_spacing = 1.02

def p(text='', boldlead=None, style=None):
    para = doc.add_paragraph(style=style)
    if boldlead and text.startswith(boldlead):
        para.add_run(boldlead).bold = True
        para.add_run(text[len(boldlead):])
    else:
        para.add_run(text)
    return para

def h(text, level=1):
    doc.add_paragraph(text, style=f'Heading {level}')

def bullet(text, boldlead=None):
    para = doc.add_paragraph(style='Normal')
    para.style = 'List Bullet'
    para.paragraph_format.left_indent = Inches(.22)
    para.paragraph_format.first_line_indent = Inches(-.12)
    para.paragraph_format.space_after = Pt(2)
    if boldlead and text.startswith(boldlead):
        para.add_run(boldlead).bold = True
        para.add_run(text[len(boldlead):])
    else:
        para.add_run(text)

def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), fill)
    tcPr.append(shd)

def cell_border(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.first_child_found_in('w:tcBorders')
    if borders is None:
        borders = OxmlElement('w:tcBorders')
        tcPr.append(borders)
    for edge in ('top', 'left', 'bottom', 'right'):
        tag = 'w:' + edge
        el = borders.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            borders.append(el)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), '4')
        el.set(qn('w:color'), 'D9D9D9')

def set_cell_margin(cell, top=70, start=85, bottom=70, end=85):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    mar = tcPr.first_child_found_in('w:tcMar')
    if mar is None:
        mar = OxmlElement('w:tcMar')
        tcPr.append(mar)
    for m, v in [('top', top), ('start', start), ('bottom', bottom), ('end', end)]:
        node = mar.find(qn('w:' + m))
        if node is None:
            node = OxmlElement('w:' + m)
            mar.append(node)
        node.set(qn('w:w'), str(v))
        node.set(qn('w:type'), 'dxa')

def table(headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, (head, width) in enumerate(zip(headers, widths)):
        t.columns[i].width = Inches(width)
        c = t.rows[0].cells[i]
        c.width = Inches(width)
        c.text = head
        shade(c, 'E9EDF2')
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].width = Inches(widths[i])
            cells[i].text = val
            if ri % 2:
                shade(cells[i], 'F8F9FA')
    for row in t.rows:
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            cell_border(cell)
            set_cell_margin(cell)
            for para in cell.paragraphs:
                para.style = small
    for cell in t.rows[0].cells:
        for run in cell.paragraphs[0].runs:
            run.bold = True
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t

h('A  Project Title')
doc.add_paragraph('Multimodal Stock Return Prediction from Financial News and Market History', style='Title')
p('Advanced Machine Learning Research Proposal  |  October 11–December 5, 2026', style='Small text')

h('B  Abstract')
p('This project will test whether financial news improves five-trading-day stock forecasts beyond historical market data. For 30–50 stocks across several sectors, we will predict each stock’s return relative to an S&P 500 benchmark using information available at a specified market-close cutoff. A quantitative branch will learn from recent prices and volume; a news branch will adapt a pretrained financial-language model to company-specific return prediction. We will compare these branches with fixed-weight, neural, and adaptive gated fusion. A chronological, purged holdout and a cost-aware backtest will evaluate forecast error, daily stock ranking, and simulated portfolio performance. The contribution is a reproducible comparison of when text adds value and whether a context-dependent gate improves on simpler combinations, rather than a claim that multimodal market prediction is new.')

h('C  Specific Aims')
bullet('Aim 1. Train market-only baselines and a compact LSTM on historical stock and benchmark data to predict five-day market-relative returns.', 'Aim 1.')
bullet('Aim 2. Adapt a pretrained financial transformer to represent relevant company and sector news, and train a news-only return predictor that separates linguistic sentiment from stock-specific impact.', 'Aim 2.')
bullet('Aim 3. Build and compare fixed-weight, small MLP, and adaptive gated fusion using the two branches’ aligned predictions.', 'Aim 3.')
bullet('Aim 4. Test predictive quality, ranking, robustness, and hypothetical trading results on unseen chronological data.', 'Aim 4.')
p('The prespecified hypotheses are: H1, fusion improves daily stock ranking over the stronger standalone branch; H2, adaptive gating improves ranking over fixed-weight fusion; and H3, company- and sector-aware news features improve on generic sentiment alone. Null or negative results will be reported.')

h('D  Background')
p('Market history contains momentum, volume, and volatility signals, but it may not represent an earnings surprise or policy announcement before the event affects prices. News provides another view of the information set, although its tone does not determine its effect on every company: higher oil prices, for example, can affect producers and airlines differently. LSTMs model sequences [1], while XGBoost offers a strong structured-data benchmark [2]. FinBERT shows the value of financial-domain language representations [3], and Financial PhraseBank supplies labeled sentiment examples [4]. Prior work combines text with market series [5]; FNSPID supplies large-scale aligned news and price data [6]. This study focuses on the incremental value of news and on a fair comparison of fusion rules under one target, universe, and evaluation protocol.')

h('E  Research Design and Method')
h('Prediction task and system output', 2)
p('Each example is a stock i at the close of session t. Inputs are roughly 30 preceding trading sessions of stock and market features, eligible news published before the cutoff, a stock identifier, and sector information. The target is the stock’s adjusted return from the next session’s open to the close of the fifth subsequent session minus the benchmark return over identical timestamps. We will use an S&P 500 tracking instrument with compatible open and close prices when constructing executable returns. The system outputs a real-valued excess-return forecast per stock; a daily ranking and demonstration-only buy/sell/hold labels are derived from those forecasts. Predictions from both branches always refer to the same stock, date, and horizon.')
h('Data alignment and feature construction', 2)
p('Prices, corporate actions, ticker histories, article timestamps, and entity matches will be audited before labels are created. Market features include returns, price ranges, relative volume, moving averages, momentum, RSI, and rolling volatility. Training-period statistics alone determine normalization. News will be deduplicated and linked to companies and sectors. Articles without reliable intraday timing will enter only after availability can be established conservatively. No-news days receive an explicit missing-news indicator, not a neutral sentiment score. The precise news lookback window and stock universe will be frozen after the feasibility audit and before test-period evaluation.')
h('Quantitative and news branches', 2)
p('The quantitative branch is a modest one- or two-layer LSTM with a regression head, trained with Huber loss. We will also fit XGBoost to comparable lagged and aggregated market features, alongside simple momentum and zero-excess-return baselines. The news branch starts from a pretrained financial transformer rather than training a language model from random weights. It will encode eligible headlines and available text; a compact aggregation layer combines embeddings, sentiment probabilities, company/sector relevance, and article frequency. A return-prediction head produces the same excess-return target. Financial PhraseBank may support sentiment adaptation, but evaluation of a checkpoint previously trained on PhraseBank will not be presented as an independent sentiment test.')
h('Fusion and training protocol', 2)
p('Fixed fusion takes a validation-selected weighted average of the market and news forecasts. A small MLP learns a nonlinear combination of those forecasts and selected intermediate features. The gated model uses news activity, sentiment consistency, recent volatility, and branch disagreement to produce a news weight between 0 and 1. Its final forecast is the weighted average of the two branch forecasts. It will explicitly fall back toward the market branch when no relevant news exists. The gate’s learned behavior will be measured rather than assumed. Fusion training will use expanding-window, out-of-fold branch predictions within the training period, with five-session label purges at fold boundaries, so the fusion models never train solely on base models’ in-sample forecasts. All tuning occurs before final test evaluation.')

h('F  Datasets and Experiments')
p('FNSPID [6], [7] is the planned source of historical news and prices. Its published release is large and has missing or inconsistent fields, so the first milestone is a stock-by-year coverage audit of dates, timestamps, text availability, identifiers, and price completeness. Financial PhraseBank [4] supports sentiment development. If FNSPID prices are insufficient, a free historical source will supply compatible adjusted open/close and benchmark data. GDELT may support recent-news discovery; SEC EDGAR is an optional later extension. Neither is required for the core experiment. FNSPID’s noncommercial license [7] and original publisher terms will govern use and redistribution.')
p('The candidate split is 2017–2020 for training, 2021 for validation, and 2022–2023 as an untouched test set; it will be changed only if the audit shows inadequate coverage. All stocks use common date boundaries. We will compare: (1) zero-return and momentum baselines; (2) XGBoost; (3) LSTM; (4) news-only model; (5) fixed fusion; (6) MLP fusion; and (7) gated fusion. A sentiment-only news baseline will test whether contextual company and sector representations add value. Ablations remove sentiment and sector news, compare company-specific with broad sector aggregation, and stratify performance by news coverage and market volatility. Rolling-origin evaluation will be added if the usable history permits.')
p('The primary measure is mean daily cross-sectional Spearman rank correlation, computed across the eligible stocks on each decision date. Secondary measures are MAE, RMSE, and sign accuracy for market-relative returns. Paired, date-blocked confidence intervals for differences in daily rank correlation will show the uncertainty in H1–H3 without treating correlated stock-days as independent. We will also report results by sector and news-activity level. Model and hyperparameter choices will be finalized on validation data before the held-out test is inspected.')
p('A weekly backtest will select the five highest-ranked stocks at each cutoff, enter at the next open, and hold through the defined fifth close. It will compare an equal-weight selected portfolio against the benchmark and an equal-weight universe portfolio. We will report cumulative and annualized return, Sharpe ratio, maximum drawdown, turnover, and results under multiple transaction-cost assumptions. This backtest is a diagnostic of the rankings, not evidence of guaranteed profitability. Timestamp checks, split-boundary purging, point-in-time features, and disclosure of residual survivorship and coverage bias are required for a valid result. A lightweight Streamlit dashboard will display forecasts, rankings, relevant news, and historical comparisons after the core experiments are complete.')

h('G  Timeline and Milestones')
table(['Dates', 'Milestone', 'Deliverable'], [
    ('Oct 11–16', 'Feasibility and protocol', 'Coverage audit; fixed universe, cutoff, target, and splits'),
    ('Oct 17–23', 'Data pipeline', 'Cleaned, time-aligned stock-date examples and leakage checks'),
    ('Oct 24–Nov 6', 'Standalone models', 'Baselines, LSTM, news branch, and validation results'),
    ('Nov 7–20', 'Fusion experiments', 'Fixed, MLP, and gated models with ablations'),
    ('Nov 21–27', 'Final evaluation', 'Held-out metrics, uncertainty analysis, cost-aware backtest'),
    ('Nov 28–Dec 5', 'Presentation', 'Research paper, reproducible code, and dashboard demo'),
], [1.18, 1.65, 4.12])
p('The minimum viable research result is a reproducible data pipeline, the two trained branches, at least one trained fusion model, and an untouched chronological comparison. Dashboard and optional data extensions will be reduced first if time is constrained.')

h('H  Key References')
refs = [
    '[1] S. Hochreiter and J. Schmidhuber, “Long short-term memory,” Neural Computation, vol. 9, no. 8, pp. 1735–1780, 1997, doi: 10.1162/neco.1997.9.8.1735.',
    '[2] T. Chen and C. Guestrin, “XGBoost: A scalable tree boosting system,” in Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining, 2016, pp. 785–794, doi: 10.1145/2939672.2939785.',
    '[3] D. Araci, “FinBERT: Financial sentiment analysis with pre-trained language models,” arXiv:1908.10063, 2019. [Online]. Available: https://arxiv.org/abs/1908.10063',
    '[4] P. Malo, A. Sinha, P. Korhonen, J. Wallenius, and P. Takala, “Good debt or bad debt: Detecting semantic orientations in economic texts,” J. Assoc. Inf. Sci. Technol., vol. 65, no. 4, pp. 782–796, 2014, doi: 10.1002/asi.23062.',
    '[5] Y. Xu and S. B. Cohen, “Stock movement prediction from tweets and historical prices,” in Proc. 56th Annu. Meeting Assoc. Comput. Linguistics, 2018, pp. 1970–1979, doi: 10.18653/v1/P18-1183.',
    '[6] Z. Dong, X. Fan, and Z. Peng, “FNSPID: A comprehensive financial news dataset in time series,” arXiv:2402.06698, 2024. [Online]. Available: https://arxiv.org/abs/2402.06698',
    '[7] Zihan1004, “FNSPID,” Hugging Face Datasets. [Online]. Available: https://huggingface.co/datasets/Zihan1004/FNSPID. Accessed: Oct. 11, 2026.',
]
for ref in refs:
    para = p(ref, style='Small text')
    para.paragraph_format.left_indent = Inches(.22)
    para.paragraph_format.first_line_indent = Inches(-.22)
    para.paragraph_format.space_after = Pt(3)

core = doc.core_properties
core.title = 'Multimodal Stock Return Prediction from Financial News and Market History'
core.subject = 'Advanced Machine Learning Research Proposal'
core.author = ''
doc.save(OUT)
print(OUT)
