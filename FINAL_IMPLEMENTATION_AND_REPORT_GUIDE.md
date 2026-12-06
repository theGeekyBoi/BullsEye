# BullsEye: complete implementation record and final-report guide

**Final consolidation branch:** [`Final-Bullseye-Implementation`](https://github.com/theGeekyBoi/BullsEye/tree/Final-Bullseye-Implementation)

**Prepared:** December 6, 2026

**Scope:** the implemented system, its earlier development, the expanded improvement study, saved evidence, tests, limitations, and everything needed to write the final submission.

This is the main handoff document. It preserves unsuccessful attempts as well as the strongest results. Its appendices reproduce the actual experiment tables and development notes. Do not read the highest historical return as proof that the model works on new data.

## Contents

1. [Start here: what to use](#1-start-here-what-to-use)
2. [What we built and the result](#2-what-we-built-and-the-result)
3. [Two experiments, two output contracts](#3-two-experiments-two-output-contracts)
4. [Project history and why the design changed](#4-project-history-and-why-the-design-changed)
5. [Data sources, preparation, and timing](#5-data-sources-preparation-and-timing)
6. [Quantitative models](#6-quantitative-models)
7. [Qualitative models](#7-qualitative-models)
8. [Fusion models](#8-fusion-models)
9. [Training and evaluation](#9-training-and-evaluation)
10. [Portfolio simulation and benchmarks](#10-portfolio-simulation-and-benchmarks)
11. [Measured outcomes and interpretation](#11-measured-outcomes-and-interpretation)
12. [Every attempted improvement](#12-every-attempted-improvement)
13. [Dashboard and handoff files](#13-dashboard-and-handoff-files)
14. [Plots and report-writing instructions](#14-plots-and-report-writing-instructions)
15. [Tests and verification](#15-tests-and-verification)
16. [Run, reproduce, and preserve the evidence](#16-run-reproduce-and-preserve-the-evidence)
17. [Repository inventory and archival policy](#17-repository-inventory-and-archival-policy)
18. [Limitations and appropriate conclusions](#18-limitations-and-appropriate-conclusions)
19. [Final submission checklist](#19-final-submission-checklist)
20. [Team message](#20-team-message)
21. Automatically generated appendices: company list, all experiment tables, verification evidence, full development logs, and references.

## 1. Start here: what to use

Read this document first, then the two report drafts. Both drafts describe real completed experiments. The improvement report extends the original report; it does not turn the already examined original test years into a new independent test.

| Material | Location | Use |
| --- | --- | --- |
| Original eight-page report | [PDF](output/pdf/BullsEye_Final_Report.pdf), [editable Markdown](reports/BullsEye_Final_Report.md) | Original five-session system, honest first final evaluation, neural/gated fusion, dashboard, failure analysis |
| Improvement eight-page report | [PDF](output/pdf/BullsEye_Improvement_Report.pdf), [editable Markdown](reports/BullsEye_Improvement_Report.md) | Expanded data, 21-session ranking study, 558 allocation trials, news ablations, later confirmation |
| Original implementation guide | [RUN_FINAL_SYSTEM.md](RUN_FINAL_SYSTEM.md) | Start/reproduce the first complete system |
| Improvement implementation guide | [RUN_IMPROVEMENT_STUDY.md](RUN_IMPROVEMENT_STUDY.md) | Start/reproduce the expanded study |
| Complete improvement ledger | [all_portfolio_attempts.csv](results/improvement/all_portfolio_attempts.csv) | All 558 related model/allocation trials, not just winners |
| Earlier and original candidate ledger | [all_development_experiments.csv](results/final_system/all_development_experiments.csv) | 191 historical/final log rows, including repeated specifications and folds |
| Research logs | [completion](docs/BUILD_LOG.md), [improvement](docs/IMPROVEMENT_LOG.md), [initial improvement plan](docs/IMPROVEMENT_PLAN.md) | Decisions, problems, fixes, attempts, and negative findings |
| Fresh consolidation checks | [summary](results/submission_verification/summary.json), [logs](results/submission_verification) | Tests and saved-output verification rerun for this branch |
| All figures | [original](results/final_system/figures), [improvement](results/improvement/figures) | Publication figures and the arrays/tables used to generate them |
| Portable copies | [original ZIP](output/BullsEye_Submission.zip), [improvement ZIP](output/BullsEye_Improvement_Submission.zip) | The two previously verified saved-output packages; the full branch additionally includes this guide and historical archives |
| Historical material | [archive](archive/README.md), [provenance manifest](archive/provenance_manifest.json) | Earlier proposals, team handoffs, price runs, gap investigation, and source snapshots |

The PDFs are drafts for writing the submission, not an instruction to submit two separate papers. Combine the material into the course's required format and page limit. Check course requirements for authors, team names, references, and any disclosure requirements before submitting.

## 2. What we built and the result

BullsEye uses past prices and company news to rank 50 companies. A historical simulator turns those rankings into purchases, holdings, and reductions of positions. It does not short stocks or borrow money. A dashboard displays the rankings, available news, portfolio performance, and validation results.

The first complete combined system returned **8.61% after modeled costs in 2022–2023**. Its gross daily-rebalanced equal-weight reference returned **17.43%**. Its average daily ranking correlation was slightly negative. That prompted a much broader improvement effort.

The expanded study produced a historical champion returning **33.51% after costs on those already seen 2022–2023 dates**. The same allocation without the news adjustment returned **28.16%**. However, on the later May–September 2024 confirmation, the champion returned **15.84%**, versus **16.47%** for monthly equal weight, **15.91%** for initial equal-dollar buy-and-hold, and **14.52%** for SPY before costs. Neither frozen finalist established a reliable advantage over equal weight. Confidence intervals do not establish statistically dependable ranking or benchmark superiority.

The defensible project contribution is an end-to-end, reproducible comparison of price, news, and fusion approaches, including a documented attempt to improve a weak result. It is not a proven market-beating trading system.

```mermaid
flowchart TD
    A[Historical company prices and SPY] --> B[As-of price features]
    C[Dated company news and article links] --> D[Clean, deduplicate, assign eligible session]
    D --> E[TF-IDF or frozen FinBERT / MiniLM]
    B --> F[Price baseline or trained price model]
    E --> G[Trained news regression]
    F --> H[Fixed, neural, gated, or residual fusion]
    G --> H
    F --> I[Price fallback when news unavailable]
    H --> J[Saved company-date forecast or ranking score]
    I --> J
    J --> K[Same-key ranking and error evaluation]
    J --> L[Long-only next-open historical simulator]
    L --> M[Costs, holdings, equity, benchmark comparison]
    K --> N[Dashboard, tables, report figures]
    M --> N
```

## 3. Two experiments, two output contracts

Keep these experiments separate when writing. Changing the horizon and the allocation rule means the improvement is not solely an improvement in the original predictor.

| Item | Original complete system | Expanded improvement study |
| --- | --- | --- |
| Main implementation | `bullseye/` | `improvement/` |
| Result directory | `results/final_system/` | `results/improvement/` |
| Prediction horizon | Five trading sessions | 21 trading sessions for finalists; five-session alternatives also tested |
| Target | Company return minus SPY return | Company excess return or within-day target rank, depending on model |
| Final exported model number | Expected excess return, decimal units | Dimensionless ranking score |
| Selected combined method | Small neural combiner | Two frozen finalists: conservative sentiment blend and semantic residual correction |
| Main trading rule | Buy/neutral/reduce-if-owned thresholds, cash allowed | Fully invested rank tilts, with risk/cash alternatives tested in development |
| Model-selection dates | Earlier data and repeatedly examined 2021 validation | Already seen development years 2020–2023 |
| Independent evaluation status | 2022–2023 frozen before the original final evaluation | May–September 2024 evaluated after freezing the later shortlist |
| Dashboard | `dashboard/app.py`, default port 8501 | `dashboard/improvement.py`, port 8502 |

Original shared CSV schema:

```text
ticker,prediction_date,model_name,predicted_excess_return
```

`0.01` means a forecast of one percentage point more return than SPY. It is not a forecast that the stock itself gains exactly 1%. In the original experiment, the outcome starts at the next trading session's open and ends at the fifth session's close.

Expanded final export, `results/improvement/selected_ranking_predictions.csv`:

```text
ticker,prediction_date,model_name,ranking_score,forecast_horizon_sessions,news_available
```

A ranking score is only an ordering signal. Do not add a percent sign, call it a calibrated return, or feed it into the old simulator's expected-return thresholds. The new replay consumes `score` through `improvement.portfolio.simulate` and the exact frozen policy. The legacy four-column interface remains intact for the original experiment.

## 4. Project history and why the design changed

1. **Proposal and data investigation.** Established the machine-learning question, news/price sources, company-day keys, timing rules, a trading calendar, and a long-only demonstration. Earlier proposal PDFs and their generators are preserved under `archive/proposals_and_initial_audit/`.
2. **Initial price-only models.** Built chronological 30-session loading, zero/trend baselines, XGBoost, and LSTMs with and without volume. Trained and checked on early development splits. These did not show dependable ranking skill.
3. **Company-list mismatch and rebuild.** The original proposed company list and available prepared data differed. The project ultimately adopted the 50 companies represented by the qualitative preparation. `CURRENT_COMPANIES.csv` is authoritative. Older lists are historical, even if an archived document calls them final.
4. **Earlier history and price validation.** Rebuilt adjusted company/SPY inputs, used earlier-to-later folds, checked targets and splits, and produced a clean daily-price export. Price summaries, regularization, ranking objectives, seed comparisons, and monthly refits were tried.
5. **Broader price study.** Tested 16 follow-up variants, including a much larger historical universe. That expansion added about 1.018 million examples across 498 additional tickers, subject to source/membership limitations. It did not establish dependable 2021 ranking improvement.
6. **News preparation and missing-month investigation.** Created article, article-company, and company-day tables; audited gaps; investigated additional sources and issuer archives; prepared handoffs and eligibility keys. Metadata recovery was kept distinct from actual usable text.
7. **First complete real-data system.** Implemented headline models, fixed/neural/gated fusion, chronological out-of-fold fusion training, frozen 2022–2023 evaluation, simulator, dashboard, report, and saved model artifacts. This is the original completed research run.
8. **Expanded improvement study.** Added earlier headlines and later public news, target-company body context, frozen semantic representations, broader price methods, 21-session targets, conservative fusion, and alternative allocation rules. Logged all 558 allocation trials.
9. **Later confirmation.** Selected two finalists, committed the shortlist before examining later outcomes, generated and hashed predictions before scoring, then evaluated the coverage-selected May–September 2024 interval. Neither finalist was reselected afterward.
10. **Final consolidation.** Created this branch from improvement commit `e72e685`, added earlier report-relevant documents and saved models, preserved original artifacts, reran verification, and assembled this guide.

Useful source checkpoints: `2f07a07` initial price work; `e02de8c` current-50 price rebuild; `db7ec90` refinement and replay data; `f6e5613` larger price study; `a6870e9` fusion adapter; `0dcfef5` news handoff; `51dceba` first complete real-data system; `910cdfe` original portable package; `9048c1c` improvement shortlist before confirmation; `e72e685` published improvement report and confirmation. See `archive/provenance_manifest.json` for exact origins of archived files.

## 5. Data sources, preparation, and timing

### 5.1 Company list and price inputs

- Use [CURRENT_COMPANIES.csv](CURRENT_COMPANIES.csv), not a proposal-era list. The appendix lists all 50.
- The original rebuild contains **87,029 company-day examples** from 2017–2023. Earlier years contain 49 companies until PLTR becomes available in 2020. Do not invent pre-listing prices.
- Original model windows use 30 completed sessions, ordered oldest to newest. Shared price preprocessing also adds the corresponding SPY window and derived summaries.
- Price retrieval uses [Yahoo-derived history through yfinance](https://ranaroussi.github.io/yfinance/). Exact frozen source snapshots, not a fresh download, should be used to reproduce the reported numbers.
- Split/dividend-adjusted OHLC values support consistent returns. Reported volume is retained in source tables but its adjustment interpretation was not universally settled. Volume/no-volume LSTMs were compared; the expanded learned price fits exclude volume.
- `data/reproducibility/` contains compressed daily sources and manifests. `data/reproducibility/improvement/` contains earlier and later replay snapshots used by the expanded study.
- `price_refinement/daily_prices.py` exports daily prices for replay. Adjusted open/close represent fractional total-return units. Do not add dividends or apply splits again when using this mode.

### 5.2 News sources and what each supplied

| Source | What was used | Provenance and use |
| --- | --- | --- |
| [FNSPID](https://huggingface.co/datasets/Zihan1004/FNSPID) | Company-tagged financial news, headlines, available bodies, publication metadata | Main prepared 2020–2023 corpus; a separate raw archive scan recovered earlier records |
| Benzinga prepared data | Additional dated articles already integrated into the repository's prepared corpus | Existing preparation/backfill tools and coverage tables; original API access is separate from viewing saved results |
| [ashraq/financial-news](https://huggingface.co/datasets/ashraq/financial-news) | Earlier company-tagged headlines | Used as headline-only inputs in expanded training; conservative timing for date-only timestamps |
| [edaschau/financial_news](https://huggingface.co/datasets/edaschau/financial_news) | Later Yahoo news records | Exactly a 1 GiB tail of a pinned archive, not a full 24.3 GB download; source revision and range are recorded |
| Issuer archives and other recovery probes | Supplemental records, URLs, and missing-month diagnostics | Preserved under `archive/news_backfill/`; not every recovered metadata record became a trained-model input |

Expanded merged preparation retained **240,344 article-company associations** after deduplication and encoded **368,163 distinct text strings**. Those are not counts of unique companies or unique complete articles. The sources overlap, and association quality varies.

The exact earlier raw source URLs/hashes are in [raw_source_manifest.json](results/improvement/raw_source_manifest.json). The later archive revision is `321ec6a1673905bd2444c18992939ba1ab2e09b8`; see [later_news_manifest.json](results/improvement/later_news_manifest.json). Source/timing/coverage summaries are saved alongside model outputs.

### 5.3 The three news tables

1. **Article table:** one source article record, with article identifier, publication information, headline, URL, available body, and eligible session.
2. **Article-company link table:** connects an article to a ticker and records match status/evidence. One article can concern more than one company.
3. **Company-day window table:** one `ticker` + `prediction_date` row, listing articles available in the eligible five-session window and news coverage fields.

Prepared inputs are under [data/qualitative_dataset](data/qualitative_dataset). The original headline experiment required usable-body eligibility but fed the headline to the text model. The expanded study deliberately allowed usable headline-only sources and extracted local body context around company-name mentions. These are different inclusion policies and should be stated.

### 5.4 How articles are assigned to companies

The project does **not** train a new entity-linking model. It starts with dataset ticker links and explicit company aliases. The expanded preparation checks headline names and extracts nearby body text for the target company. Broad market stories and ambiguous names remain limitations. Link acceptance does not guarantee that the sentiment of the entire article is about the target company.

### 5.5 Information timing and cleaning

- Assign an article to a session when it was available before that session's prediction close.
- After-close publication moves to a later eligible session.
- Date-only or midnight timestamps use a conservative next-session convention when needed.
- Use the market calendar for weekends and holidays; do not assume every calendar day is a prediction day.
- Normalize whitespace/markup, filter unusably short inputs, canonicalize URLs, and deduplicate article/headline contributions.
- For duplicated URLs in expanded preparation, retain the latest eligible version rather than backdating later copied content.
- Aggregate only eligible articles from the five-session window, with recency weighting in the expanded study.
- Keep missing news explicitly missing. A price fallback is a system rule, not evidence of neutral news.

Concrete manual cases are in [docs/REVIEW_EXAMPLES.md](docs/REVIEW_EXAMPLES.md) and [review_examples.json](results/final_system/review_examples.json). They include ordinary sessions, holidays, after-close and midnight stories, duplicates, no-news cases, stock splits, target calculations, and chronological boundaries.

## 6. Quantitative models

### 6.1 Initial and refined price branch

- **Zero forecast:** predicts no excess return. It is a necessary error baseline; a constant score cannot provide a meaningful ranking.
- **Recent relative trend:** compares a company's recent movement with SPY. Shrinking its magnitude changes thresholds/error but does not improve its ordering.
- **Ridge and Huber regression:** regularized simple models on historical summaries.
- **XGBoost regression:** boosted trees using price changes, ranges, volatility, SPY context, and related summaries. Shallow settings and two seeds were compared.
- **XGBoost pairwise ranking:** trains on within-date company ordering rather than only numerical return error.
- **LSTM:** recurrent price encoder over a 30-by-5 OHLCV sequence, plus a no-volume alternative. Scaling uses training data only. Seed sensitivity was measured.
- **Price follow-ups:** company ranks, sector-relative changes, recency weighting, calibrated rankings, monthly refits, simple trend/reversal/volatility rules, longer price history, and expanded training companies.

The early current-50 results showed daily ranking scores near zero. For example, XGBoost seed 42 scored about +0.010 in 2021; volume LSTM seed 42 scored about +0.020 but seed 123 scored about -0.014. All relevant uncertainty intervals included zero. One attractive 2021 replay from one LSTM seed was not treated as evidence of reliability.

### 6.2 First complete system's selected price model

The bounded completion search selected a depth-two XGBoost model with 20 trees on 2021 validation. It achieved about **+0.01379** average daily ranking correlation in validation, then **-0.003165** on the original full-universe 2022–2023 test. Earlier models are retained as historical comparisons, not substituted after seeing test performance.

### 6.3 Expanded price study: 25 specifications

- Six simple controls: three-month momentum, six-month momentum, 12-month momentum skipping the last month, short reversal, low volatility, and a trend blend.
- Six Ridge specifications: five/21-session targets and three regularization strengths.
- Four XGBoost regressors: five/21-session targets and seeds 42/123.
- Two pairwise rankers, two histogram-boosting models, and two Extra Trees models.
- Three additional adaptive methods: quarterly price ranker, quarterly price Ridge, and a regime/factor rule.

Engineered fields include company/SPY-relative returns over multiple horizons, volatility, drawdowns, moving-average comparisons, overnight/intraday behavior, ranges, momentum, beta/residual momentum, sector-peer comparisons, and market conditions. There are 51 engineered fields; expanded learned fits exclude the volume field. Training-only scaling and completed-outcome boundaries are enforced.

**Outcome:** simple longer-horizon relative-price trends remained stronger controls than most learned price alternatives. Quarterly refitting repaired some individual-year failures but did not produce consistently dependable ranking. The selected expanded fusion finalists use those simple trend controls; do not describe them as LSTM winners.

## 7. Qualitative models

### 7.1 What is pretrained and what we train

- **TF-IDF:** fit vocabulary and term statistics on training text only; train a Ridge model from the resulting features to the project target.
- **FinBERT:** use existing pretrained ProsusAI sentiment weights to extract positive/negative/neutral probabilities. Train a separate downstream regression to the project target. We did not train FinBERT from scratch or fine-tune it.
- **MiniLM:** use an existing frozen sentence representation, mean-pool and normalize its token embeddings, then train downstream models. We did not train the transformer from scratch.
- **Company assignment:** use existing links and aliases; no learned entity linker was implemented.

The original completed run scored 96,338 distinct usable headlines with frozen FinBERT. The expanded run encoded 368,163 texts: approximately 263 seconds for MiniLM and 1,060 seconds for FinBERT on the recorded GPU. Those are recorded run times, not portable performance guarantees.

Pinned encoder revisions:

```text
sentence-transformers/all-MiniLM-L6-v2
1110a243fdf4706b3f48f1d95db1a4f5529b4d41

ProsusAI/finbert
0bc2ac10dda6929bcb1f77ccc43c7ec5c424f031
```

### 7.2 Twenty expanded news specifications

- Twelve semantic regressions: all tagged headlines, direct company-name headlines, or local company context; five/21-session targets; Ridge strengths 100/1000.
- Four company-context sentiment regressions: five/21-session targets and two regularization strengths.
- Two direct-headline TF-IDF regressions: five/21-session targets.
- Two quarterly-refit semantic regressions: direct or company-context inputs.

Recent eligible stories are aggregated over five sessions. Missing-news count/age features are explicit. Earlier headline-only sources expand the training population; source coverage and text quality remain uneven.

**Outcome:** richer representations and context did not establish dependable standalone news ranking. Their incremental contribution is best judged against each finalist's identical price-only allocation, not against an unrelated old trading rule. The semantic correction helped strongly on seen dates but only slightly later.

## 8. Fusion models

### 8.1 Original fixed, neural, and changing-weight fusion

- **Fixed blending:** validation grid of price/news weights.
- **Neural combiner:** small eight-unit tanh network, trained with Adam for 200 epochs on earlier-to-later out-of-fold price/news forecasts.
- **Changing-weight gate:** small eight-unit network learning how to combine the branches, with missing-news fallback.
- **Training protection:** 4,200 out-of-fold examples from July–December 2020, with outcomes completed before each fold's start. It does not train on in-sample component predictions.

The neural combiner was selected on validation and frozen. The gate had a small positive original test score, but switching to it after seeing test results would be a new development choice. The first report reports the selected neural model honestly.

### 8.2 Expanded early and late fusion

- **Two early-fusion learners:** training-only PCA reduces semantic inputs to 24 dimensions; combine with price/metadata features and train Ridge or XGBoost.
- **72 fixed-rank blends:** four price bases × six news choices × three news weights (5%, 15%, 30%).
- **Four learned-weight variants:** earlier-only statistical correction toward a semantic news ranking, constrained to a 5%–30% news range.
- **Eight residual variants:** learn what the price rank misses from semantic context and price rank; clip the correction and apply 25% or 50% of it.
- Total: **84 late-fusion variants**, in addition to the two early-fusion learners.

For unavailable news, the ranking stays at the price component. Fusion candidates are evaluated on the same date/company grids under stated missingness rules. All candidate forecasts are retained.

### 8.3 The two frozen finalists

**Robust primary** — `momentum63__sentiment_context_h21_a100__news5`:

1. Rank companies by their roughly three-month relative price trend.
2. Produce a company-context FinBERT regression ranking where news is available.
3. Blend 95% price rank with 5% news rank; use price alone when news is absent.
4. Selected by mean annual log excess over monthly equal weight minus half the across-year standard deviation, over development years 2020–2023.

**Historical champion** — `momentum126__semantic_residual50`:

1. Rank companies by roughly six-month relative price trend.
2. Train a regularized semantic model on earlier completed outcomes to estimate the price rank's residual error.
3. Clip the correction to [-0.5, 0.5] and add half of it where news is available.
4. Chosen for strongest seen-2022–2023 return among candidates with a nonnegative four-year consistency score. This deliberately optimistic selection rule is disclosed.

Both use rank strength 2, rebalance every five sessions, cap purchase weights at 10%, and charge 10 basis points per side. Both were frozen before the later confirmation. The shortlist commit is `9048c1c`; the exact configuration hash is in `frozen_shortlist.sha256`.

## 9. Training and evaluation

### 9.1 Chronological splits

**Original completed experiment:** price training can use 2017–2020, news training begins in 2020, 2021 is validation, and final models refit on completed outcomes through 2021 before evaluating 2022–2023. Component training histories differ; comparison predictions share eligible keys.

**Expanded experiment:** earlier-to-later development folds score 2020, 2021, 2022, and 2023. These years are development data because earlier work already examined 2022–2023. Model settings and portfolio policies can be explored there, but those improvements are not an independent test result.

**Later confirmation:** May 1–September 30, 2024 was chosen from news coverage before examining outcomes. All 50 companies had coverage in each selected full month. Final base-model fits use completed pre-2024 outcomes. The two candidates and uncertainty method were frozen; predictions were saved and hashed before outcomes were scored. No finalist was reselected afterward.

At every boundary, exclude training examples whose future outcome has not finished before the next evaluation period. Never shuffle dates for a conventional random train/test split. Train-only scalers, vocabularies, PCA, and calibration fit only on the allowed training rows.

### 9.2 What the metrics mean

- **Average daily ranking score:** calculate Spearman correlation between predicted and actual company ordering on each eligible date, then average across dates. Zero suggests no useful ordering; constant predictions yield an undefined correlation.
- **Prediction error:** compare numerical excess-return forecasts with actual excess returns, using MAE/RMSE where appropriate. Original errors can be displayed in percentage points.
- **Sign accuracy:** check whether the predicted excess-return direction matches the actual direction. The zero baseline's direction score is not evidence of skill.
- **Coverage:** count eligible company-days, usable-news rows, companies per day, and exact price fallbacks. A larger covered sample is not automatically a better model.
- **Top versus middle:** compare future outcomes of highest-ranked companies with a middle group.
- **Portfolio return:** compound the simulator's daily equity change, after costs. This is a decision demonstration, not a substitute for predictive validation.
- **Largest decline, turnover, costs, monthly/company/sector breakdowns:** inspect concentration, stability, and practical behavior.

Compare price, news, and fusion on the same eligible company-day intersection for fair news comparisons, and also report the full universe with price fallback. Do not compare a sparse-news score on a small subset with a price score on all 50 without noting the different population.

### 9.3 Uncertainty and search effects

Overlapping multi-session outcomes and adjacent daily returns are dependent. The original study used block resampling; the expanded finalists use 2,000 circular 21-session block resamples. Expanded ranking and mean daily arithmetic excess intervals all include zero. The intervals are nominal and are not corrected for the large development search.

Daily-excess intervals concern average daily arithmetic excess, **not an interval around terminal compounded wealth**. Do not infer a significant terminal-return advantage because one displayed percentage is larger. The 558 configurations are correlated combinations of models and policies, not 558 independent discoveries.

## 10. Portfolio simulation and benchmarks

### 10.1 Common execution rules

- Predictions are made after session t closes.
- Orders execute at the next session's open; holdings are valued using the agreed daily-price convention.
- Selling only reduces or closes a position already held. No negative positions, borrowed cash, shorts, or options.
- Use fractional adjusted units to model total returns consistently. Cash dividends and splits are already embedded in the adjusted series.
- Include estimated costs on buys and sells. The main comparison assumes 10 bps per side; this is 0.1% of traded value on each side.
- Trade eligibility depends on the known opening quote, not a future closing quote. Missing/unlisted assets with zero holdings must not poison portfolio valuation.

### 10.2 Original threshold/cash demonstration

Validation selected a ±0.10 percentage-point neutral threshold, up to ten buy candidates, a 10% purchase cap, and a $100,000 starting balance. Low-ranked negative signals reduce existing holdings; neutral signals can retain positions. Cash constraints and existing positions affect actual trades. Thresholds and allocation were fixed before the original final test.

### 10.3 Expanded rank allocation

Convert within-day ranks to positive exponential weights, apply the cap, sell reductions before buying increases, and scale purchases to available cash. Finalists are fully invested under ordinary eligibility. Development tested strengths 0.5/1/2, five/21-session rebalancing, market-trend exposure reductions, and volatility-based exposure. Six ordinary strength/schedule policies plus six risk/schedule alternatives give 12 price policies; three fixed policies were used for fusion.

This changes market exposure and cash drag relative to the old strategy. Compare a fusion model with its own price-only ablation using the exact same policy to isolate news's contribution.

### 10.4 What “equal weight” means

1. **Initial equal-dollar buy-and-hold:** buy the same dollar amount in each company initially, then let weights drift. This most directly matches “buy equal amounts in all 50 and hold.”
2. **Monthly equal weight:** reset to equal weights every 21 sessions, charging costs. This is the main cost-matched development reference.
3. **Daily equal weight:** reset every day. The original published 17.43% reference was a gross daily-rebalanced series, not buy-and-hold.
4. **SPY:** the S&P 500 tracking reference. Main displayed SPY returns are gross; label them accordingly.

Keep dates, execution convention, adjusted-price basis, and cost treatment visible. Do not combine the original experiment's 496 scored prediction dates with the expanded replay's 500 market sessions as if they were the same observation count.

## 11. Measured outcomes and interpretation

### 11.1 Original complete system

| Method / reference | Original 2022–2023 portfolio return | Interpretation |
| --- | ---: | --- |
| Selected neural fusion | 8.6061% net | Failed to beat equal weight |
| Selected price model | 8.1057% net | Slightly below fusion's portfolio return |
| Recent trend control | 15.0140% net | Stronger replay than the selected learned branches |
| Zero control | 0% | No-signal/cash control under that policy |
| Daily-rebalanced equal weight | 17.4284% gross | Original benchmark definition |
| SPY | 2.3251% gross | Market reference over the original dates |

Original full-universe mean ranking correlations: price **-0.003165**, selected neural fusion **-0.007467**. News-only matched correlations: TF-IDF **-0.000177**, FinBERT regression **-0.015049**. All intervals include zero. Matched-news test rows: **20,207**, or about **81.5%** of 24,800 full-grid prediction rows, with a median 41 companies per date.

The combined-minus-price matched ranking change is -0.008927, with a nominal paired interval spanning zero. A small positive gate score is descriptive because the gate was not selected on validation. See the full metric tables for all methods and populations.

### 11.2 Expanded replay results

| Strategy / reference | 2022–2023 seen development | May–September 2024 later confirmation |
| --- | ---: | ---: |
| Historical champion fusion | **33.5141% net** | **15.8409% net** |
| Same champion without news | 28.1640% net | 15.6212% net |
| Robust primary fusion | 20.6027% net | 14.9774% net |
| Same robust strategy without news | 20.5682% net | 14.1559% net |
| Initial equal-dollar buy-and-hold | 12.6798% net | **15.9059% net** |
| Monthly equal weight | 18.2001% net | **16.4674% net** |
| SPY | 2.3251% gross | 14.5247% gross |

The champion's news contribution is **+5.3501 percentage points** on seen dates and **+0.2198 points** later. The robust candidate's increments are **+0.0345** and **+0.8215 points**. These are measured differences, not statistically established news effects.

Champion largest decline: about **23.52%** on seen dates and **15.32%** later. Champion costs: about **$3,201** and **$932**, respectively, on the $100,000 starting balance. Its later advantage over SPY is about **1.316 percentage points**, but its deficit to monthly equal weight is about **0.626 points**. It also falls slightly below initial equal-dollar buy-and-hold.

Later confirmation has **104 replay sessions**. Ranking outcomes are restricted to examples whose 21-session outcome finishes inside the evaluated period, leaving **4,200 scored company-days** per finalist. The later champion ranking correlation is **-0.10762**, interval approximately **[-0.28718, +0.03765]**. The robust candidate's is **-0.02441**, interval approximately **[-0.22805, +0.15306]**.

### 11.3 Shuffled-news diagnostic

Twenty within-date shuffled corrections were replayed per finalist on seen dates. None matched the champion's observed historical return; 30% matched or exceeded the robust candidate's. This is exploratory because finalist selection used development results. It is not an independent p-value, proof of causality, or a substitute for the later confirmation.

## 12. Every attempted improvement

| Attempt family | Why we tried it | What happened / where to find the evidence |
| --- | --- | --- |
| Fix company universe and audit adjusted targets | Inconsistent companies or outcomes can invalidate training | Rebuilt current-50 inputs; overlap/ordinary split/target checks passed; `results/price_only_current` and `results/price_refinement` |
| Add earlier price years and SPY context | One training year is too narrow; target is relative to SPY | Broader chronological folds became possible; learned ranking remained weak |
| LSTM volume/no-volume and two seeds | Check sequence learning and unresolved volume treatment | Unstable seed-dependent ranking; no dependable advantage |
| Ridge, Huber, shallow trees, rank targets, pairwise rankers | Test regularization and align training with ranking | Occasional improvements did not persist across years; all rows retained |
| Monthly and quarterly refits / recency weighting | Adapt to changing conditions | Some individual-year repairs, no consistently reliable gain |
| Expanded historical training companies | Test whether more examples solve the problem | About 1.018 million additional examples; 16-variant study did not establish a reliable 2021 improvement |
| Cross-sectional ranks, sector, momentum, volatility, beta context | Represent clearer and more comparable price behavior | Longer simple trend controls proved hard for learned price models to beat |
| Recover FNSPID and other news gaps | Increase usable news and distinguish metadata from text | Recovery tables and source probes preserved; incomplete coverage and relevance remain |
| Allow dated headline-only earlier sources | Stop discarding potentially useful text just because a body is missing | Expanded qualitative training coverage; different policy disclosed |
| Extract target-company body context | Broad article sentiment can concern another company | Improved input relevance mechanism; no claim of perfect entity attribution |
| Frozen TF-IDF / FinBERT / MiniLM comparisons | Compare sparse text, sentiment, and richer semantics | Standalone news ranking remained weak; semantic correction helped seen replay more than later replay |
| Two early-fusion learners | Let one model use price and compressed semantics together | Preserved in the full ledger; not frozen finalists |
| 84 late-fusion variants | Limit harmful news influence and learn corrections | Best seen champion 33.51%; failed equal weight later |
| Fully invested rank tilts | Reduce cash drag and match an invested benchmark more closely | Large seen portfolio improvement, requiring allocation ablations and explicit design-change disclosure |
| Risk controls and trade schedules | Test concentration, turnover, and exposure choices | All 558 allocation configurations retained, including weaker cases |
| Price-only ablations | Separate news benefit from policy changes | News increments +5.35/+0.22 points for champion, seen/later |
| Later coverage-selected confirmation | Check whether development gains survive genuinely later outcomes | Both frozen finalists failed equal weight; no post-confirmation reselection |
| Block uncertainty and shuffled corrections | Quantify dependence and probe news contribution | Intervals include zero; placebo diagnostic is exploratory |

Not implemented: end-to-end transformer fine-tuning, a newly trained entity linker, full attention-based article encoders, live news ingestion, live brokerage execution, options/shorts, and a guarantee of benchmark outperformance. Earlier proposal diagrams may mention broader ambitions; describe only implemented components in the final methods section.

The appendices below list every saved model-level row and all 558 portfolio attempts, rather than selecting only successful examples.

## 13. Dashboard and handoff files

Both Streamlit dashboards run from committed saved output without retraining or fetching raw news. The original view shows the five-session forecast, daily ranking, threshold signal, company prices/news, holdings/trades, costs, and validation/test comparisons. The improvement view separates seen development and later confirmation, shows both frozen finalists, marks news availability, displays price/news rank contributions, and offers the all-attempt table and report.

Use these handoffs:

- Original replay: `results/final_system/combined_predictions_test.csv` plus frozen daily prices restored by `bullseye.bootstrap`.
- Expanded replay: `results/improvement/selected_ranking_predictions.csv` plus `frozen_shortlist.json` and `improvement.portfolio`.
- All model forecasts: `results/improvement/all_price_forecasts.parquet`, `all_news_forecasts.parquet`, `all_fusion_forecasts.parquet`.
- Original actual trades and holdings: `results/final_system/portfolio/test/`.
- Expanded saved daily equity: `results/improvement/curves/`, `benchmarks/`, and `confirmation/`.
- Final model artifacts: `artifacts/final_system/`, `artifacts/improvement/`; older available weights/scalers under `artifacts/historical_models/`.

The expanded study's stored curves are portfolio-level daily records, not a claim that a full per-trade ledger was saved for all 558 attempts. Reproduce a selected replay from saved forecasts and source prices when more detailed trade inspection is needed. The original simulator retains its explicit trade/holding files.

## 14. Plots and report-writing instructions

### 14.1 Figure inventory

| Figure | What to explain |
| --- | --- |
| `results/final_system/figures/architecture.png` | Original system and evaluation path |
| `results/final_system/figures/test_rank_intervals.png` | Original ranking estimates and uncertainty |
| `results/final_system/figures/monthly_rank.png` | Month-to-month instability |
| `results/final_system/figures/portfolio_test.png` | Original strategy versus benchmarks |
| `results/improvement/figures/architecture.png` | Expanded price/news/fusion workflow and timing safeguards |
| `results/improvement/figures/coverage_history.png` | Expanded news coverage over time |
| `results/improvement/figures/price_rank_heatmap.png` | All price specifications across years |
| `results/improvement/figures/news_rank_heatmap.png` | All news specifications across years |
| `results/improvement/figures/representative_rank_grid.png` | Compact representative comparison for limited report space |
| `results/improvement/figures/attempt_progression.png` | Recorded best-so-far development performance across attempts |
| `results/improvement/figures/seen_equity_comparison.png` | Seen historical champion, price ablation, and benchmarks |
| `results/improvement/figures/confirmation_equity.png` | Later frozen confirmation and benchmark failure |
| `results/improvement/figures/news_contribution.png` | Incremental news effect under identical allocation |
| `results/improvement/figures/news_placebo.png` | Exploratory shuffled-correction control |

The progression plot follows recorded trial creation order, not a time series of trading returns or independent unseen tests. A best-so-far line is optimistic by construction. Never place it next to a confirmation result without labeling the difference.

### 14.2 Suggested final-paper structure

1. **Abstract:** task, modalities, chronological design, key original/expanded results, and the later failure to beat equal weight.
2. **Problem and motivation:** a multimodal machine-learning comparison with interpretable outputs, not investment advice or a promised trading edge.
3. **Data:** the current 50, price history, article links/window preparation, eligibility timing, missing coverage, source limitations.
4. **Methods:** zero/trend controls, learned price models, pretrained text feature extractors plus trained regressions, fixed/neural/gated/residual fusion, five-session versus expanded 21-session scope.
5. **Experimental design:** chronological boundaries, train-only preprocessing, out-of-fold fusion training, validation selection, frozen original test and later confirmation, matched/full populations, cost assumptions.
6. **Results:** concise original comparison, full attempted-family summary, strongest development result, matched-policy news ablation, and later confirmation. Include uncertainty and downside/cost statistics.
7. **Discussion:** why stronger curves need not imply stronger ranking, what news added, regime/seed instability, allocation effects, selection optimism, and data limitations.
8. **Conclusion:** what was successfully built and what the experiments did not establish.
9. **References:** adapt the IEEE-style lists in the two report drafts; link datasets and model cards precisely.

Use exact numbers from CSV/JSON files. The appendix figures/tables here provide a source map. Do not manually infer new values from plot pixels. If report space is limited, prioritize one architecture figure, the compact rank grid, seen/later equity comparison, and the news ablation; keep full ledgers as supplementary evidence.

### 14.3 Example result wording

> The expanded fusion strategy achieved a 33.51% net return on already examined 2022–2023 development data, compared with 28.16% for the same price-only allocation. After freezing two candidates, the historical champion returned 15.84% during May–September 2024, below monthly equal weight at 16.47%. The news increment decreased from 5.35 to 0.22 percentage points. These results show a stronger historical demonstration but do not establish a reliable predictive or benchmark advantage.

Do not write “the final test achieved 33.51%,” “the LSTM achieved the improved fusion result,” “FinBERT was trained from scratch,” “news was complete,” or “the model significantly beat the S&P 500.” Those claims are unsupported.

## 15. Tests and verification

Fresh final-branch execution is recorded in [results/submission_verification](results/submission_verification). The guide generator appends the exact commands, exit codes, elapsed times, and saved check outputs. These checks do not train, tune, or reselect a model.

The first dashboard smoke attempt exceeded its 60-second initialization limit.
The standalone check and recorded resumed check both passed with a 180-second
limit. The original timeout log and initial failed summary are retained. No
model or dashboard behavior was changed to obtain a pass.

- **21 pipeline tests:** six expanded-study tests plus seven original final-system, four fusion, and four price tests.
- **13 simulator tests:** existing long-only execution, holdings, costs, and edge-case coverage.
- **Original saved-output verification:** recomputes metrics, checks forecast keys/fallbacks, purged out-of-fold boundaries, saved model inference, and portfolio invariants.
- **Expanded saved-output verification:** reproduces both finalists' seen/later returns from shipped frozen prices and forecast files, checks frozen hashes, verifies nonnegative cash, and reproduces confirmation scores from saved fitted models when feature caches are present.
- **Dashboard AppTest:** both original periods and company changes; both expanded candidates/periods and company changes.
- **Portable package tests:** both ZIP integrity checks; previously extracted dashboards worked without private raw/embedding caches; expanded saved returns reproduced from the extracted package.
- **Provenance checks:** every newly archived file has an exact SHA-256 and source origin; check those bytes against the manifest.
- **Visual checks from the research build:** rendered/inspected PDF pages and inspected the real dashboard, with no layout blocker found.

A consolidation audit found the original study's byte-hashed files could be normalized to different line endings by Git. The final branch preserves those exact original working bytes through `.gitattributes`, as already done for improvement manifests. This is a portability fix, not a change to settings, model values, or outcomes. Older source branches remain available as historical checkpoints.

The first full archival index check also detected newline normalization in one
historical model-comparison CSV. Exact-byte preservation was extended to the
historical artifact folder before the final successful index check. Archive and
frozen-model hashes are checked against the actual staged Git objects, not just
the current working files.

## 16. Run, reproduce, and preserve the evidence

### 16.1 Clone the final branch

```powershell
git clone --branch Final-Bullseye-Implementation https://github.com/theGeekyBoi/BullsEye.git
cd BullsEye
git lfs install
git lfs pull
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dashboard.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard/improvement.py --server.port 8502
```

Open http://localhost:8502. Start the original dashboard separately with `dashboard/app.py --server.port 8501`. The dashboard requirements are sufficient for viewing saved results, not rebuilding all training runs. Python 3.14 was used for the recorded environment. Avoid modifying the committed result files while preparing the report.

### 16.2 Verify the existing study

For the full verification scripts, install `requirements-improvement.txt`. The report/dashboard paths are documented in the two run guides. Original model/corpus verification requires its restored input caches; expanded saved-return replay can run with the shipped compressed price snapshots.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-improvement.txt
.\.venv\Scripts\python.exe -m improvement.verify
.\.venv\Scripts\python.exe -m pytest tests/test_improvement.py tests/test_final_system.py fusion/tests price_only_v2/tests --import-mode=importlib -q
Push-Location simulator
..\.venv\Scripts\python.exe -m pytest tests -q
Pop-Location
```

`reporting/verify_submission.py` repeats the consolidation machine's full checks, including original inference verification. On a fresh clone, restore/preprocess the original caches as described in `RUN_FINAL_SYSTEM.md` before running that complete script. Viewing and writing the report does not require rebuilding the corpus.

### 16.3 Rebuild figures and reports

```powershell
.\.venv\Scripts\python.exe -m bullseye.report
.\.venv\Scripts\python.exe -m improvement.summarize
.\.venv\Scripts\python.exe -m improvement.report
```

These read saved results; they do not establish a new test. Preserve the shipped reports before intentional editorial revisions. `reporting/build_final_guide.py` regenerates this guide's evidence appendices from committed tables and logs. Its source narrative is `reporting/final_guide_narrative.md`.

### 16.4 Rebuild training only in a separate study copy

The original runner supports a new study name. The expanded scripts use fixed study paths; run those only in a separate clone/output copy. The frozen confirmation command refuses a second run. Do not delete its marker to tune on the same outcomes. A new modeling study needs another genuinely unused evaluation interval.

Bulk source downloads, exact revisions, hashes, and restoration commands are in the two run guides and manifests. A later Yahoo download or moving external dataset can change source bytes; the included frozen prices and saved predictions are the authoritative evidence for this submission.

## 17. Repository inventory and archival policy

Current implementation, final results, plots, PDF/Markdown reports, test evidence, exact price snapshots, and selected models are in the live top-level directories. Earlier available model weights/scalers have been copied out of ignored `models/` into `artifacts/historical_models/`. The final saved weights are already in `artifacts/final_system` and `artifacts/improvement`.

The archival collector preserves unique earlier source/result documents from the project's historical branches without merging obsolete rules into the active system. The manifest records the source ref, exact commit/blob, destination, size, and hash. Duplicate content already present in the live tree is not copied again. Archived source versions may require their historical folder structure to execute; use current packages for the final run.

Included historical material covers proposal PDFs/generators, initial FNSPID audit scripts/small results, company-gap recovery outputs and tracker previews, older team handoffs, original price experiments, and available historical models. It is retained to explain what was tried, not to imply every source probe was used in the final model.

**Not copied into ordinary Git:** credentials or `.env`, installed `.venv` packages, multi-gigabyte public vendor downloads, repeated repository-download ZIPs, disposable render screenshots, and regenerable multi-gigabyte text/embedding caches. Those are not missing report findings. Their source URLs/revisions, exact relevant hashes, preparation code, prepared Git LFS inputs, frozen price snapshots, and all measured outputs are retained. The existing large prepared dataset files continue to use Git LFS. The two small portable result packages are explicitly included on this branch despite the general ZIP ignore rule.

`results/submission_verification/file_inventory.csv` lists every staged submission file with its size, SHA-256, category, and LFS-pointer status. The inventory excludes itself to avoid a recursive hash. Use it to check that reports/plots are present, rather than guessing from a folder name.

Inventory sizes/SHA-256 values describe the consolidation working snapshot;
ordinary source-text endings can differ across checkouts. The `git_blob` field
identifies the exact indexed Git object. Frozen research evidence and archival
objects additionally pass explicit byte-preservation checks.

## 18. Limitations and appropriate conclusions

- **Present-day company selection:** fixed companies are not a survivorship-free historical universe. The expanded historical membership experiment also had source coverage/missing-symbol limitations.
- **News timing/revisions:** publication metadata, copied text, broad stories, source duplication, and company-name ambiguity can affect relevance or strict point-in-time validity.
- **Coverage:** incomplete news is real; fallback preserves full-universe output but does not manufacture information.
- **Retrospective pretrained encoders:** applying modern frozen encoders to older articles is a research feature experiment, not evidence that the same model was available to trade in those years.
- **Changing scope:** five-session expected-return forecasts became a separate 21-session ranking study, with a different allocation policy. Identify both changes.
- **Search optimism:** 558 related configurations and repeatedly seen development years favor attractive historical curves.
- **Short confirmation:** a roughly five-month interval has limited statistical power and does not establish long-run performance.
- **Trading simplifications:** estimated costs, fractional adjusted units, no market impact model, and historical execution assumptions limit realism.
- **Forecast reliability:** nominal intervals include zero and ranking performance varies across time/seed. Positive portfolio returns can reflect ordinary market exposure.

The project succeeded in implementing and evaluating multimodal learning and documenting why a promising historical curve did not translate into a reliable later advantage. Report that directly. Do not hide unsuccessful attempts or present the best historical configuration as if it had been selected without seeing its evaluation years.

## 19. Final submission checklist

- [ ] Confirm the course's required document format, page limit, authors, and submission artifacts.
- [ ] Use the current 50-company list and label each experiment's dates, target horizon, and output units.
- [ ] Include zero/trend and price/news/fusion comparisons with coverage and uncertainty.
- [ ] Explain pretrained feature extractors versus models actually trained by the project.
- [ ] Include at least one architecture diagram and clear seen/later performance comparisons.
- [ ] Include the identical-policy price ablation so allocation changes are not mistaken for news skill.
- [ ] Label gross/net benchmarks and initial buy-and-hold versus rebalanced equal weight.
- [ ] State that the later finalists did not beat equal weight and no significant advantage was established.
- [ ] Cite data/model sources in IEEE style; adapt the report drafts' references.
- [ ] Keep full ledgers, source manifests, and verification logs as supplementary evidence.
- [ ] Check the final edited PDF for layout, legibility, references, and consistency with the saved numbers.

## 20. Team message

> Everything is consolidated on `Final-Bullseye-Implementation`. Start with `FINAL_IMPLEMENTATION_AND_REPORT_GUIDE.md`; it explains the full system, every experiment family, results, limitations, tests, and which files/plots to use. Both PDF reports, editable drafts, all forecasts/results, 14 main research figures, saved models, dashboards, historical work, and verification logs are included. The key story is that fusion improved to 33.51% on already seen 2022–2023 data, but returned 15.84% in the later 2024 check, below monthly equal weight at 16.47%. Use both report drafts to write one final paper and keep that seen-versus-later distinction clear.

---

The following appendices are generated from the actual saved evidence. They deliberately retain weak and unsuccessful results. The source CSV/JSON files remain authoritative for full precision.



## Appendix A — Current 50-company universe


Source: [CURRENT_COMPANIES.csv](CURRENT_COMPANIES.csv). Rows: 50. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| ticker | sector |
| --- | --- |
| AAPL | Technology |
| ABBV | Health care |
| ABT | Health care |
| ACN | Technology |
| ADBE | Technology |
| AMD | Technology |
| AMGN | Health care |
| AMZN | Consumer |
| AVGO | Technology |
| AXP | Financial services |
| BAC | Financial services |
| BRK-B | Financial services |
| CAT | Industrial |
| COST | Consumer |
| CRM | Technology |
| CSCO | Technology |
| CVX | Energy |
| DIS | Communication |
| GE | Industrial |
| GOOGL | Communication |
| GS | Financial services |
| HD | Consumer |
| IBM | Technology |
| JNJ | Health care |
| JPM | Financial services |
| KO | Consumer |
| LIN | Industrial |
| LLY | Health care |
| MA | Financial services |
| MCD | Consumer |
| META | Communication |
| MRK | Health care |
| MSFT | Technology |
| MU | Technology |
| NFLX | Communication |
| NOW | Technology |
| NVDA | Technology |
| ORCL | Technology |
| PEP | Consumer |
| PLTR | Technology |
| QCOM | Technology |
| RTX | Industrial |
| TMO | Health care |
| TMUS | Communication |
| TSLA | Consumer |
| TXN | Technology |
| V | Financial services |
| WFC | Financial services |
| WMT | Consumer |
| XOM | Energy |


## Appendix B — Fresh final-branch verification


Source: [verification summary](results/submission_verification/summary.json). These checks rerun saved inference/evaluation, not model selection. The initial dashboard timeout is retained separately and the completed rerun is recorded.


```json
{
  "utc_completed": "2026-12-06T21:03:05.686269+00:00",
  "commands": [
    {
      "check": "pipeline_tests",
      "utc_started": "2026-12-06T20:28:38.340844+00:00",
      "command": [
        "C:\\Users\\ado19\\Documents\\Codex\\2026-10-11\\rea\\work\\BullsEye-latest\\.venv\\Scripts\\python.exe",
        "-m",
        "pytest",
        "tests/test_improvement.py",
        "tests/test_final_system.py",
        "fusion/tests",
        "price_only_v2/tests",
        "--import-mode=importlib",
        "-q",
        "--junitxml",
        "C:\\Users\\ado19\\Documents\\Codex\\2026-10-11\\rea\\work\\BullsEye-latest\\results\\submission_verification\\pipeline_tests.xml"
      ],
      "cwd": ".",
      "exit_code": 0,
      "seconds": 20.517380899982527
    },
    {
      "check": "simulator_tests",
      "utc_started": "2026-12-06T20:28:58.858326+00:00",
      "command": [
        "C:\\Users\\ado19\\Documents\\Codex\\2026-10-11\\rea\\work\\BullsEye-latest\\.venv\\Scripts\\python.exe",
        "-m",
        "pytest",
        "tests",
        "-q",
        "--junitxml",
        "C:\\Users\\ado19\\Documents\\Codex\\2026-10-11\\rea\\work\\BullsEye-latest\\results\\submission_verification\\simulator_tests.xml"
      ],
      "cwd": "simulator",
      "exit_code": 0,
      "seconds": 3.206929299980402
    },
    {
      "check": "original_saved_output_verification",
      "utc_started": "2026-12-06T20:29:02.065317+00:00",
      "command": [
        "C:\\Users\\ado19\\Documents\\Codex\\2026-10-11\\rea\\work\\BullsEye-latest\\.venv\\Scripts\\python.exe",
        "-m",
        "bullseye.verify"
      ],
      "cwd": ".",
      "exit_code": 0,
      "seconds": 12.726609600009397
    },
    {
      "check": "improvement_saved_output_verification",
      "utc_started": "2026-12-06T20:29:14.791991+00:00",
      "command": [
        "C:\\Users\\ado19\\Documents\\Codex\\2026-10-11\\rea\\work\\BullsEye-latest\\.venv\\Scripts\\python.exe",
        "-m",
        "improvement.verify"
      ],
      "cwd": ".",
      "exit_code": 0,
      "seconds": 5.697498099994846
    },
    {
      "check": "dashboard_smoke",
      "utc_started": "2026-12-06T21:02:58.604120+00:00",
      "command": [
        "C:\\Users\\ado19\\Documents\\Codex\\2026-10-11\\rea\\work\\BullsEye-latest\\.venv\\Scripts\\python.exe",
        "reporting/dashboard_smoke.py"
      ],
      "cwd": ".",
      "exit_code": 0,
      "seconds": 6.430183900054544
    }
  ],
  "historical_artifacts_hash_verified": 176,
  "portable_archives_integrity": true,
  "frozen_working_hash_checks": [
    "final_system",
    "improvement"
  ],
  "all_passed": true,
  "no_training_or_selection_performed": true
}
```


### dashboard_smoke


Source: [dashboard_smoke.txt](results/submission_verification/dashboard_smoke.txt).


````text
Original dashboard: test, validation, and company selection passed
Improvement dashboard: both periods, both candidates, and company selection passed

2026-12-06 16:03:00.105 WARNING streamlit.runtime.scriptrunner_utils.script_run_context: Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2026-12-06 16:03:02.955 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.

````


### dashboard_smoke_initial_timeout


Source: [dashboard_smoke_initial_timeout.txt](results/submission_verification/dashboard_smoke_initial_timeout.txt).


````text

2026-12-06 15:31:18.221 WARNING streamlit.runtime.scriptrunner_utils.script_run_context: Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
Traceback (most recent call last):
  File "C:\Users\ado19\Documents\Codex\2026-10-11\rea\work\BullsEye-latest\reporting\dashboard_smoke.py", line 27, in <module>
    if __name__=='__main__': main()
                             ~~~~^^
  File "C:\Users\ado19\Documents\Codex\2026-10-11\rea\work\BullsEye-latest\reporting\dashboard_smoke.py", line 9, in main
    original=AppTest.from_file(str(ROOT/'dashboard/app.py'),default_timeout=60).run()
  File "C:\Users\ado19\Documents\Codex\2026-10-11\rea\work\BullsEye-latest\.venv\Lib\site-packages\streamlit\testing\v1\app_test.py", line 845, in run
    return self._tree.run(timeout=timeout)
           ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^
  File "C:\Users\ado19\Documents\Codex\2026-10-11\rea\work\BullsEye-latest\.venv\Lib\site-packages\streamlit\testing\v1\element_tree.py", line 4396, in run
    result = self._runner._run(
        widget_states, timeout=timeout, fragment_id=fragment_id
    )
  File "C:\Users\ado19\Documents\Codex\2026-10-11\rea\work\BullsEye-latest\.venv\Lib\site-packages\streamlit\testing\v1\app_test.py", line 725, in _run
    self._tree = script_runner.run(
                 ~~~~~~~~~~~~~~~~~^
        widget_state,
        ^^^^^^^^^^^^^
    ...<3 lines>...
        context_info=context_info,
        ^^^^^^^^^^^^^^^^^^^^^^^^^^
    )
    ^
  File "C:\Users\ado19\Documents\Codex\2026-10-11\rea\work\BullsEye-latest\.venv\Lib\site-packages\streamlit\testing\v1\local_script_runner.py", line 236, in run
    require_widgets_deltas(self, timeout)
    ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^
  File "C:\Users\ado19\Documents\Codex\2026-10-11\rea\work\BullsEye-latest\.venv\Lib\site-packages\streamlit\testing\v1\local_script_runner.py", line 315, in require_widgets_deltas
    raise RuntimeError(err_string)
RuntimeError: AppTest script run timed out after 60(s)

````


### improvement_saved_output_verification


Source: [improvement_saved_output_verification.txt](results/submission_verification/improvement_saved_output_verification.txt).


````text
[verify] Reproduced finalist returns and checked frozen hashes; original study remains separate

````


### original_saved_output_verification


Source: [original_saved_output_verification.txt](results/submission_verification/original_saved_output_verification.txt).


````text
[verify] Saved predictions, metrics, OOF boundaries, and model inference verified

````


### pipeline_tests


Source: [pipeline_tests.txt](results/submission_verification/pipeline_tests.txt).


````text
.....................                                                    [100%]
21 passed in 16.37s

````


### simulator_tests


Source: [simulator_tests.txt](results/submission_verification/simulator_tests.txt).


````text
.............                                                            [100%]
13 passed in 1.58s

````


## Appendix C — Original validation comparisons


Source: [results/final_system/validation_metrics.csv](results/final_system/validation_metrics.csv). Rows: 19. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| period | scope | model | rows | mean_daily_spearman | rank_ci_low | rank_ci_high | mae_percentage_points | sign_accuracy | median_companies_per_day |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | full_universe | zero | 12350 |  |  |  | 2.38547 | 0.51004 | 50 |
| all | full_universe | trend | 12350 | 0.0243252 | -0.0271043 | 0.0736988 | 2.38583 | 0.507692 | 50 |
| all | full_universe | price | 12350 | 0.0137909 | -0.049152 | 0.0731652 | 2.39306 | 0.48996 | 50 |
| all | full_universe | fusion_equal | 12350 | 0.00268103 | -0.0540717 | 0.0562782 | 2.39442 | 0.497166 | 50 |
| all | full_universe | fusion_weighted | 12350 | 0.00398976 | -0.0573028 | 0.0607615 | 2.39311 | 0.492713 | 50 |
| all | full_universe | fusion_neural | 12350 | 0.00670826 | -0.0288388 | 0.0398607 | 2.39431 | 0.501134 | 50 |
| all | full_universe | fusion_gate | 12350 | 0.00280305 | -0.0566456 | 0.0576999 | 2.39223 | 0.489879 | 50 |
| all | full_universe | combined | 12350 | 0.00670826 | -0.0288388 | 0.0398607 | 2.39431 | 0.501134 | 50 |
| all | matched_news | zero | 9487 |  |  |  | 2.25823 | 0.511648 | 38 |
| all | matched_news | trend | 9487 | 0.0240894 | -0.025647 | 0.0752395 | 2.2585 | 0.505639 | 38 |
| all | matched_news | price | 9487 | 0.0303476 | -0.0322423 | 0.0913502 | 2.26491 | 0.488352 | 38 |
| all | matched_news | news_tfidf | 9487 | 0.0116997 | -0.0450206 | 0.0659628 | 2.27499 | 0.50838 | 38 |
| all | matched_news | news_finbert | 9487 | 0.0103098 | -0.0213788 | 0.0438101 | 2.262 | 0.503742 | 38 |
| all | matched_news | news | 9487 | 0.0116997 | -0.0450206 | 0.0659628 | 2.27499 | 0.50838 | 38 |
| all | matched_news | fusion_equal | 9487 | 0.0100861 | -0.0501703 | 0.0671771 | 2.26668 | 0.497734 | 38 |
| all | matched_news | fusion_weighted | 9487 | 0.0133355 | -0.0499835 | 0.0734072 | 2.26498 | 0.491936 | 38 |
| all | matched_news | fusion_neural | 9487 | 0.012136 | -0.0258486 | 0.0487522 | 2.26654 | 0.502899 | 38 |
| all | matched_news | fusion_gate | 9487 | 0.00996988 | -0.0501039 | 0.0664686 | 2.26384 | 0.488247 | 38 |
| all | matched_news | combined | 9487 | 0.012136 | -0.0258486 | 0.0487522 | 2.26654 | 0.502899 | 38 |


## Appendix D — Original frozen test comparisons


Source: [results/final_system/test_metrics.csv](results/final_system/test_metrics.csv). Rows: 57. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| period | scope | model | rows | mean_daily_spearman | rank_ci_low | rank_ci_high | mae_percentage_points | sign_accuracy | median_companies_per_day |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | full_universe | zero | 24800 |  |  |  | 2.60696 | 0.489113 | 50 |
| all | full_universe | trend | 24800 | 0.00198892 | -0.0358668 | 0.042293 | 2.61104 | 0.505403 | 50 |
| all | full_universe | price | 24800 | -0.00316482 | -0.061368 | 0.0532724 | 2.6078 | 0.510927 | 50 |
| all | full_universe | fusion_equal | 24800 | 0.00171125 | -0.0337711 | 0.0366445 | 2.60916 | 0.507944 | 50 |
| all | full_universe | fusion_weighted | 24800 | 0.000615291 | -0.0407702 | 0.0413701 | 2.6079 | 0.508226 | 50 |
| all | full_universe | fusion_neural | 24800 | -0.00746683 | -0.0278427 | 0.0130083 | 2.62374 | 0.501048 | 50 |
| all | full_universe | fusion_gate | 24800 | 0.00504313 | -0.0384494 | 0.0489024 | 2.60719 | 0.510806 | 50 |
| all | full_universe | combined | 24800 | -0.00746683 | -0.0278427 | 0.0130083 | 2.62374 | 0.501048 | 50 |
| all | matched_news | zero | 20207 |  |  |  | 2.50225 | 0.491661 | 41 |
| all | matched_news | trend | 20207 | 0.00587917 | -0.0335035 | 0.0460386 | 2.50565 | 0.503786 | 41 |
| all | matched_news | price | 20207 | 2.34285e-05 | -0.0607062 | 0.0591104 | 2.50351 | 0.508339 | 41 |
| all | matched_news | news_tfidf | 20207 | -0.000176702 | -0.032358 | 0.0330017 | 2.51283 | 0.50532 | 41 |
| all | matched_news | news_finbert | 20207 | -0.0150488 | -0.0495775 | 0.0183181 | 2.5039 | 0.497303 | 41 |
| all | matched_news | news | 20207 | -0.000176702 | -0.032358 | 0.0330017 | 2.51283 | 0.50532 | 41 |
| all | matched_news | fusion_equal | 20207 | -0.00103775 | -0.0374399 | 0.0349029 | 2.50518 | 0.504677 | 41 |
| all | matched_news | fusion_weighted | 20207 | -0.000640503 | -0.0419144 | 0.0394031 | 2.50363 | 0.505023 | 41 |
| all | matched_news | fusion_neural | 20207 | -0.00890332 | -0.0317983 | 0.014894 | 2.52307 | 0.496214 | 41 |
| all | matched_news | fusion_gate | 20207 | 0.00574593 | -0.0402588 | 0.0525281 | 2.50276 | 0.50819 | 41 |
| all | matched_news | combined | 20207 | -0.00890332 | -0.0317983 | 0.014894 | 2.52307 | 0.496214 | 41 |
| 2022 | full_universe | zero | 12550 |  |  |  | 2.84136 | 0.479044 | 50 |
| 2022 | full_universe | trend | 12550 | -0.0229878 | -0.0701308 | 0.0278434 | 2.84975 | 0.495777 | 50 |
| 2022 | full_universe | price | 12550 | -0.0762928 | -0.14877 | -0.00489606 | 2.84165 | 0.521036 | 50 |
| 2022 | full_universe | fusion_equal | 12550 | -0.0438877 | -0.0930294 | 0.00634843 | 2.84494 | 0.507171 | 50 |
| 2022 | full_universe | fusion_weighted | 12550 | -0.0526468 | -0.106698 | 0.00404461 | 2.84275 | 0.518088 | 50 |
| 2022 | full_universe | fusion_neural | 12550 | -0.00962617 | -0.0341662 | 0.0146514 | 2.85708 | 0.496653 | 50 |
| 2022 | full_universe | fusion_gate | 12550 | -0.0581629 | -0.111619 | -0.00330549 | 2.84222 | 0.520478 | 50 |
| 2022 | full_universe | combined | 12550 | -0.00962617 | -0.0341662 | 0.0146514 | 2.85708 | 0.496653 | 50 |
| 2022 | matched_news | zero | 10072 |  |  |  | 2.74386 | 0.481831 | 40 |
| 2022 | matched_news | trend | 10072 | -0.0137595 | -0.0640456 | 0.0399195 | 2.75067 | 0.496525 | 40 |
| 2022 | matched_news | price | 10072 | -0.0821579 | -0.159372 | -0.00496541 | 2.74479 | 0.518169 | 40 |
| 2022 | matched_news | news_tfidf | 10072 | -0.0330053 | -0.076657 | 0.0131225 | 2.75932 | 0.487192 | 40 |
| 2022 | matched_news | news_finbert | 10072 | 0.0180917 | -0.021774 | 0.0556691 | 2.74262 | 0.508539 | 40 |
| 2022 | matched_news | news | 10072 | -0.0330053 | -0.076657 | 0.0131225 | 2.75932 | 0.487192 | 40 |
| 2022 | matched_news | fusion_equal | 10072 | -0.0442823 | -0.0932879 | 0.00792007 | 2.7489 | 0.500894 | 40 |
| 2022 | matched_news | fusion_weighted | 10072 | -0.0523266 | -0.108016 | 0.00713755 | 2.74616 | 0.514496 | 40 |
| 2022 | matched_news | fusion_neural | 10072 | -0.010654 | -0.0384209 | 0.0178942 | 2.76402 | 0.487788 | 40 |
| 2022 | matched_news | fusion_gate | 10072 | -0.06087 | -0.11739 | -0.00168601 | 2.7455 | 0.517474 | 40 |
| 2022 | matched_news | combined | 10072 | -0.010654 | -0.0384209 | 0.0178942 | 2.76402 | 0.487788 | 40 |
| 2023 | full_universe | zero | 12250 |  |  |  | 2.36681 | 0.499429 | 50 |
| 2023 | full_universe | trend | 12250 | 0.0275773 | -0.0366551 | 0.0910285 | 2.36648 | 0.515265 | 50 |
| 2023 | full_universe | price | 12250 | 0.071754 | -0.00692522 | 0.156137 | 2.36823 | 0.500571 | 50 |
| 2023 | full_universe | fusion_equal | 12250 | 0.0484269 | 0.00515032 | 0.0956711 | 2.36761 | 0.508735 | 50 |
| 2023 | full_universe | fusion_weighted | 12250 | 0.0551817 | 0.00314272 | 0.108769 | 2.3673 | 0.498122 | 50 |
| 2023 | full_universe | fusion_neural | 12250 | -0.00525461 | -0.0389093 | 0.0290185 | 2.38468 | 0.505551 | 50 |
| 2023 | full_universe | fusion_gate | 12250 | 0.069797 | 0.0132242 | 0.129403 | 2.3664 | 0.500898 | 50 |
| 2023 | full_universe | combined | 12250 | -0.00525461 | -0.0389093 | 0.0290185 | 2.38468 | 0.505551 | 50 |
| 2023 | matched_news | zero | 10135 |  |  |  | 2.26214 | 0.501431 | 41 |
| 2023 | matched_news | trend | 10135 | 0.0259988 | -0.035685 | 0.0885 | 2.26215 | 0.511001 | 41 |
| 2023 | matched_news | price | 10135 | 0.0842173 | 0.00394254 | 0.168282 | 2.26374 | 0.498569 | 41 |
| 2023 | matched_news | news_tfidf | 10135 | 0.0334559 | -0.00938831 | 0.0765328 | 2.26788 | 0.523335 | 41 |
| 2023 | matched_news | news_finbert | 10135 | -0.0490008 | -0.104466 | 0.00698982 | 2.26667 | 0.486137 | 41 |
| 2023 | matched_news | news | 10135 | 0.0334559 | -0.00938831 | 0.0765328 | 2.26788 | 0.523335 | 41 |
| 2023 | matched_news | fusion_equal | 10135 | 0.0432658 | -0.00232755 | 0.0896698 | 2.26298 | 0.508436 | 41 |
| 2023 | matched_news | fusion_weighted | 10135 | 0.0523114 | 0.00236541 | 0.10406 | 2.26261 | 0.495609 | 41 |
| 2023 | matched_news | fusion_neural | 10135 | -0.00710975 | -0.041992 | 0.0297405 | 2.28362 | 0.504588 | 41 |
| 2023 | matched_news | fusion_gate | 10135 | 0.0739933 | 0.0149364 | 0.134452 | 2.26152 | 0.498964 | 41 |
| 2023 | matched_news | combined | 10135 | -0.00710975 | -0.041992 | 0.0297405 | 2.28362 | 0.504588 | 41 |


## Appendix E — All 191 historical/completion log rows


Source: [results/final_system/all_development_experiments.csv](results/final_system/all_development_experiments.csv). Rows: 191. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| model_name | year | experiment_source | family | train_rows | train_tickers | rows | mean_daily_spearman | mae_percentage_points | sign_accuracy | top5_minus_middle10_pp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| zero | 2021 | original_tabular |  |  |  | 12350 |  | 2.38547 | 0.51004 |  |
| recent_trend_relative | 2021 | original_tabular |  |  |  | 12350 | 0.0243252 | 3.41316 | 0.507692 |  |
| ridge | 2021 | original_tabular |  |  |  | 12350 | 0.00251002 | 2.41421 | 0.50251 |  |
| xgboost_seed42 | 2021 | original_tabular |  |  |  | 12350 | 0.0102414 | 2.39291 | 0.49247 |  |
| xgboost_seed123 | 2021 | original_tabular |  |  |  | 12350 | 0.008648 | 2.39354 | 0.491822 |  |
| lstm_ohlc_seed42 | 2021 | original_lstm |  |  |  | 12350 | -0.0177692 | 2.39041 | 0.486316 |  |
| lstm_ohlc_seed123 | 2021 | original_lstm |  |  |  | 12350 | -0.0197888 | 2.38841 | 0.486721 |  |
| lstm_ohlcv_seed42 | 2021 | original_lstm |  |  |  | 12350 | 0.019884 | 2.39198 | 0.48915 |  |
| lstm_ohlcv_seed123 | 2021 | original_lstm |  |  |  | 12350 | -0.0143294 | 2.39385 | 0.482834 |  |
| zero | 2018 | price_refinement |  |  |  | 12054 |  | 2.20871 | 0.468724 |  |
| trend_raw | 2018 | price_refinement |  |  |  | 12054 | -0.0290912 | 3.21411 | 0.488717 |  |
| trend_shrunk | 2018 | price_refinement |  |  |  | 12054 | -0.0290912 | 2.21705 | 0.488717 |  |
| trend | 2018 | price_refinement |  |  |  | 12054 | -0.0290912 | 2.20315 | 0.531276 |  |
| short_reversal | 2018 | price_refinement |  |  |  | 12054 | 0.0104975 | 2.20288 | 0.531359 |  |
| risk_adjusted_trend | 2018 | price_refinement |  |  |  | 12054 | -0.0224855 | 2.20315 | 0.531276 |  |
| low_volatility | 2018 | price_refinement |  |  |  | 12054 | 0.0217164 | 2.20315 | 0.531276 |  |
| ridge_base | 2018 | price_refinement |  |  |  | 12054 | 0.0362938 | 2.21952 | 0.536834 |  |
| ridge_peer | 2018 | price_refinement |  |  |  | 12054 | 0.0397051 | 2.2242 | 0.535756 |  |
| ridge_peer_volume | 2018 | price_refinement |  |  |  | 12054 | 0.0368836 | 2.23025 | 0.537664 |  |
| huber_peer | 2018 | price_refinement |  |  |  | 12054 | 0.0468152 | 2.20696 | 0.513771 |  |
| ridge_recency | 2018 | price_refinement |  |  |  | 12054 | 0.0467583 | 2.22069 | 0.535424 |  |
| tree_peer | 2018 | price_refinement |  |  |  | 12054 | 0.0146871 | 2.22155 | 0.530363 |  |
| tree_peer_seed123 | 2018 | price_refinement |  |  |  | 12054 | 0.0258801 | 2.21871 | 0.530778 |  |
| rank_peer | 2018 | price_refinement |  |  |  | 12054 | 0.0234889 | 2.2024 | 0.532603 |  |
| rank_peer_seed123 | 2018 | price_refinement |  |  |  | 12054 | 0.026421 | 2.2045 | 0.531276 |  |
| ridge_monthly_1y | 2018 | price_refinement |  |  |  | 12054 | 0.0361125 | 2.20952 | 0.525884 |  |
| ridge_monthly_2y | 2018 | price_refinement |  |  |  | 12054 | 0.0222656 | 2.20939 | 0.525137 |  |
| ridge_rank_target | 2018 | price_refinement |  |  |  | 12054 | 0.0256906 | 2.20272 | 0.531027 |  |
| zero | 2019 | price_refinement |  |  |  | 12103 |  | 1.96143 | 0.487069 |  |
| trend_raw | 2019 | price_refinement |  |  |  | 12103 | -0.0189928 | 2.90345 | 0.498885 |  |
| trend_shrunk | 2019 | price_refinement |  |  |  | 12103 | -0.0189928 | 1.96698 | 0.498885 |  |
| trend | 2019 | price_refinement |  |  |  | 12103 | -0.0189928 | 1.96272 | 0.512931 |  |
| short_reversal | 2019 | price_refinement |  |  |  | 12103 | 0.00766007 | 1.96275 | 0.513344 |  |
| risk_adjusted_trend | 2019 | price_refinement |  |  |  | 12103 | -0.0182413 | 1.96272 | 0.512931 |  |
| low_volatility | 2019 | price_refinement |  |  |  | 12103 | -0.0499306 | 1.96272 | 0.512931 |  |
| ridge_base | 2019 | price_refinement |  |  |  | 12103 | 0.0332719 | 1.9607 | 0.511361 |  |
| ridge_peer | 2019 | price_refinement |  |  |  | 12103 | 0.00462695 | 1.96971 | 0.506734 |  |
| ridge_peer_volume | 2019 | price_refinement |  |  |  | 12103 | 0.0041783 | 1.96973 | 0.507973 |  |
| huber_peer | 2019 | price_refinement |  |  |  | 12103 | 0.00878749 | 1.96627 | 0.506073 |  |
| ridge_recency | 2019 | price_refinement |  |  |  | 12103 | -0.00118524 | 1.97565 | 0.504255 |  |
| tree_peer | 2019 | price_refinement |  |  |  | 12103 | 0.0382444 | 1.95864 | 0.512931 |  |
| tree_peer_seed123 | 2019 | price_refinement |  |  |  | 12103 | 0.0361975 | 1.95985 | 0.514087 |  |
| rank_peer | 2019 | price_refinement |  |  |  | 12103 | 0.0321005 | 1.96006 | 0.515575 |  |
| rank_peer_seed123 | 2019 | price_refinement |  |  |  | 12103 | 0.0271466 | 1.96085 | 0.512931 |  |
| ridge_monthly_1y | 2019 | price_refinement |  |  |  | 12103 | 0.0278588 | 1.97042 | 0.499793 |  |
| ridge_monthly_2y | 2019 | price_refinement |  |  |  | 12103 | 0.0354367 | 1.96262 | 0.509791 |  |
| ridge_rank_target | 2019 | price_refinement |  |  |  | 12103 | 0.0266723 | 1.95875 | 0.514005 |  |
| zero | 2020 | price_refinement |  |  |  | 12183 |  | 2.98215 | 0.504966 |  |
| trend_raw | 2020 | price_refinement |  |  |  | 12183 | -0.035008 | 4.40869 | 0.491669 |  |
| trend_shrunk | 2020 | price_refinement |  |  |  | 12183 | -0.035008 | 2.99672 | 0.491669 |  |
| trend | 2020 | price_refinement |  |  |  | 12183 | -0.035008 | 2.98598 | 0.495034 |  |
| short_reversal | 2020 | price_refinement |  |  |  | 12183 | 0.0492526 | 2.98277 | 0.499302 |  |
| risk_adjusted_trend | 2020 | price_refinement |  |  |  | 12183 | -0.0272442 | 2.98598 | 0.495034 |  |
| low_volatility | 2020 | price_refinement |  |  |  | 12183 | -0.0152625 | 2.98598 | 0.495034 |  |
| ridge_base | 2020 | price_refinement |  |  |  | 12183 | 0.0646508 | 2.97284 | 0.518674 |  |
| ridge_peer | 2020 | price_refinement |  |  |  | 12183 | 0.065546 | 2.97312 | 0.520397 |  |
| ridge_peer_volume | 2020 | price_refinement |  |  |  | 12183 | 0.0668145 | 2.97309 | 0.52089 |  |
| huber_peer | 2020 | price_refinement |  |  |  | 12183 | 0.0770405 | 2.96927 | 0.51892 |  |
| ridge_recency | 2020 | price_refinement |  |  |  | 12183 | 0.0573278 | 2.9747 | 0.52286 |  |
| tree_peer | 2020 | price_refinement |  |  |  | 12183 | 0.0245204 | 2.98657 | 0.495609 |  |
| tree_peer_seed123 | 2020 | price_refinement |  |  |  | 12183 | 0.0167726 | 2.98867 | 0.495034 |  |
| rank_peer | 2020 | price_refinement |  |  |  | 12183 | 0.0296289 | 2.99042 | 0.495034 |  |
| rank_peer_seed123 | 2020 | price_refinement |  |  |  | 12183 | 0.0384183 | 2.99153 | 0.495034 |  |
| ridge_monthly_1y | 2020 | price_refinement |  |  |  | 12183 | 0.0164339 | 3.00818 | 0.504227 |  |
| ridge_monthly_2y | 2020 | price_refinement |  |  |  | 12183 | 0.0452259 | 2.98349 | 0.513174 |  |
| ridge_rank_target | 2020 | price_refinement |  |  |  | 12183 | 0.0609906 | 2.99153 | 0.495034 |  |
| zero | 2021 | price_refinement |  |  |  | 12350 |  | 2.38547 | 0.51004 |  |
| trend_raw | 2021 | price_refinement |  |  |  | 12350 | 0.0243232 | 3.41316 | 0.507692 |  |
| trend_shrunk | 2021 | price_refinement |  |  |  | 12350 | 0.0243232 | 2.38583 | 0.507692 |  |
| trend | 2021 | price_refinement |  |  |  | 12350 | 0.0243232 | 2.39256 | 0.48996 |  |
| short_reversal | 2021 | price_refinement |  |  |  | 12350 | -0.00294939 | 2.39516 | 0.491255 |  |
| risk_adjusted_trend | 2021 | price_refinement |  |  |  | 12350 | 0.0170305 | 2.39256 | 0.48996 |  |
| low_volatility | 2021 | price_refinement |  |  |  | 12350 | -0.00220286 | 2.39256 | 0.48996 |  |
| ridge_base | 2021 | price_refinement |  |  |  | 12350 | -0.0122157 | 2.40973 | 0.490526 |  |
| ridge_peer | 2021 | price_refinement |  |  |  | 12350 | -0.010788 | 2.4123 | 0.498057 |  |
| ridge_peer_volume | 2021 | price_refinement |  |  |  | 12350 | -0.00901264 | 2.41212 | 0.495789 |  |
| huber_peer | 2021 | price_refinement |  |  |  | 12350 | -0.0109155 | 2.40215 | 0.490445 |  |
| ridge_recency | 2021 | price_refinement |  |  |  | 12350 | -0.00113905 | 2.41754 | 0.500567 |  |
| tree_peer | 2021 | price_refinement |  |  |  | 12350 | -0.0102618 | 2.39401 | 0.490607 |  |
| tree_peer_seed123 | 2021 | price_refinement |  |  |  | 12350 | -0.0120848 | 2.395 | 0.490688 |  |
| rank_peer | 2021 | price_refinement |  |  |  | 12350 | 0.0101631 | 2.40196 | 0.49166 |  |
| rank_peer_seed123 | 2021 | price_refinement |  |  |  | 12350 | 0.0199068 | 2.39971 | 0.490202 |  |
| ridge_monthly_1y | 2021 | price_refinement |  |  |  | 12350 | -0.00338137 | 2.40963 | 0.497733 |  |
| ridge_monthly_2y | 2021 | price_refinement |  |  |  | 12350 | -0.0144133 | 2.41357 | 0.499514 |  |
| ridge_rank_target | 2021 | price_refinement |  |  |  | 12350 | -0.0137061 | 2.41385 | 0.488502 |  |
| zero | 2018 | broader_price_study |  | 0 | 0 | 12054 |  | 2.20871 | 0.468724 |  |
| trend | 2018 | broader_price_study |  | 0 | 0 | 12054 | -0.0290912 | 2.21705 | 0.488717 | -0.112958 |
| ridge_reference | 2018 | broader_price_study |  | 12054 | 49 | 12054 | 0.0362938 | 2.21952 | 0.536834 | 0.158611 |
| market_residual | 2018 | broader_price_study |  | 12054 | 49 | 12054 | 0.0381969 | 2.22612 | 0.53335 | 0.185652 |
| market_sector_residual | 2018 | broader_price_study |  | 12054 | 49 | 12054 | 0.0269591 | 2.23605 | 0.534511 | 0.351681 |
| volatility_interactions | 2018 | broader_price_study |  | 12054 | 49 | 12054 | 0.0303717 | 2.45638 | 0.524141 | 0.237694 |
| residual_and_volatility | 2018 | broader_price_study |  | 12054 | 49 | 12054 | 0.0225079 | 2.54233 | 0.525635 | 0.387717 |
| longer_lookbacks | 2018 | broader_price_study |  | 12054 | 49 | 12054 | 0.035477 | 2.2183 | 0.537415 | 0.129642 |
| longer_history | 2018 | broader_price_study |  | 96173 | 49 | 12054 | 0.0288133 | 2.20536 | 0.525054 | 0.270564 |
| longer_history_residual | 2018 | broader_price_study |  | 96173 | 49 | 12054 | 0.0312062 | 2.20446 | 0.52215 | 0.22058 |
| broader_universe | 2018 | broader_price_study |  | 107056 | 453 | 12054 | -0.00805542 | 2.20902 | 0.5073 | 0.17705 |
| broader_and_earlier | 2018 | broader_price_study |  | 770053 | 486 | 12054 | -0.0186938 | 2.20703 | 0.507549 | -0.136707 |
| broader_residual_volatility | 2018 | broader_price_study |  | 770053 | 486 | 12054 | -0.0231118 | 2.2084 | 0.499419 | -0.0963552 |
| broader_robust_residual | 2018 | broader_price_study |  | 770053 | 486 | 12054 | -0.0283167 | 2.20776 | 0.499668 | -0.126947 |
| broader_rank_residual | 2018 | broader_price_study |  | 770053 | 486 | 12054 | -0.0347387 | 2.20831 | 0.531276 | 0.0134624 |
| broader_tree_residual | 2018 | broader_price_study |  | 770053 | 486 | 12054 | 0.00186556 | 2.20864 | 0.527377 | -0.0126491 |
| tail_classifier | 2018 | broader_price_study |  | 12054 | 49 | 12054 | 0.00160611 | 2.20351 | 0.53028 | -0.00725166 |
| broader_tail_classifier | 2018 | broader_price_study |  | 770053 | 486 | 12054 | -0.0341206 | 2.20831 | 0.531276 | 0.138595 |
| zero | 2019 | broader_price_study |  | 0 | 0 | 12103 |  | 1.96143 | 0.487069 |  |
| trend | 2019 | broader_price_study |  | 0 | 0 | 12103 | -0.0189928 | 1.96698 | 0.498885 | 0.154121 |
| ridge_reference | 2019 | broader_price_study |  | 24353 | 49 | 12103 | 0.0332719 | 1.9607 | 0.511361 | 0.684477 |
| market_residual | 2019 | broader_price_study |  | 24353 | 49 | 12103 | 0.0319912 | 1.96165 | 0.514335 | 0.558713 |
| market_sector_residual | 2019 | broader_price_study |  | 24353 | 49 | 12103 | 0.0344022 | 1.96194 | 0.515575 | 0.414173 |
| volatility_interactions | 2019 | broader_price_study |  | 24353 | 49 | 12103 | 0.0340246 | 1.96092 | 0.512104 | 0.692872 |
| residual_and_volatility | 2019 | broader_price_study |  | 24353 | 49 | 12103 | 0.037589 | 1.96188 | 0.515905 | 0.402963 |
| longer_lookbacks | 2019 | broader_price_study |  | 24353 | 49 | 12103 | 0.0259394 | 1.96198 | 0.509874 | 0.533654 |
| longer_history | 2019 | broader_price_study |  | 108472 | 49 | 12103 | 0.0175477 | 1.96061 | 0.513922 | 0.516137 |
| longer_history_residual | 2019 | broader_price_study |  | 108472 | 49 | 12103 | 0.0121594 | 1.96139 | 0.514335 | 0.580358 |
| broader_universe | 2019 | broader_price_study |  | 218107 | 473 | 12103 | 0.00669421 | 1.96611 | 0.491118 | 0.0790473 |
| broader_and_earlier | 2019 | broader_price_study |  | 881104 | 506 | 12103 | 0.0160084 | 1.96122 | 0.498058 | 0.391187 |
| broader_residual_volatility | 2019 | broader_price_study |  | 881104 | 506 | 12103 | 0.00230728 | 1.96288 | 0.49905 | -0.0517698 |
| broader_robust_residual | 2019 | broader_price_study |  | 881104 | 506 | 12103 | -0.0353941 | 1.96468 | 0.490705 | -0.218356 |
| broader_rank_residual | 2019 | broader_price_study |  | 881104 | 506 | 12103 | -0.0210179 | 1.96312 | 0.500289 | 0.0308571 |
| broader_tree_residual | 2019 | broader_price_study |  | 881104 | 506 | 12103 | 0.0223689 | 1.96068 | 0.512518 | 0.307679 |
| tail_classifier | 2019 | broader_price_study |  | 24353 | 49 | 12103 | 0.0342659 | 1.95949 | 0.518962 | 0.510318 |
| broader_tail_classifier | 2019 | broader_price_study |  | 881104 | 506 | 12103 | -0.023885 | 1.96308 | 0.503429 | -0.0451057 |
| zero | 2020 | broader_price_study |  | 0 | 0 | 12183 |  | 2.98215 | 0.504966 |  |
| trend | 2020 | broader_price_study |  | 0 | 0 | 12183 | -0.035008 | 2.99672 | 0.491669 | 0.0251783 |
| ridge_reference | 2020 | broader_price_study |  | 36701 | 49 | 12183 | 0.0646508 | 2.97284 | 0.518674 | 0.852375 |
| market_residual | 2020 | broader_price_study |  | 36701 | 49 | 12183 | 0.0542688 | 2.97218 | 0.516211 | 0.715606 |
| market_sector_residual | 2020 | broader_price_study |  | 36701 | 49 | 12183 | 0.0495966 | 2.97264 | 0.517853 | 0.797934 |
| volatility_interactions | 2020 | broader_price_study |  | 36701 | 49 | 12183 | 0.0567714 | 2.97852 | 0.521464 | 0.717357 |
| residual_and_volatility | 2020 | broader_price_study |  | 36701 | 49 | 12183 | 0.0442486 | 2.9802 | 0.51892 | 0.592825 |
| longer_lookbacks | 2020 | broader_price_study |  | 36701 | 49 | 12183 | 0.0492736 | 2.97637 | 0.516211 | 0.748086 |
| longer_history | 2020 | broader_price_study |  | 120820 | 49 | 12183 | 0.0583339 | 2.98116 | 0.51063 | 1.29386 |
| longer_history_residual | 2020 | broader_price_study |  | 120820 | 49 | 12183 | 0.0701939 | 2.97811 | 0.514077 | 1.26569 |
| broader_universe | 2020 | broader_price_study |  | 332958 | 500 | 12183 | -0.00250373 | 2.99693 | 0.486662 | 0.290073 |
| broader_and_earlier | 2020 | broader_price_study |  | 995955 | 532 | 12183 | 0.0151999 | 2.98196 | 0.491587 | 0.864056 |
| broader_residual_volatility | 2020 | broader_price_study |  | 995955 | 532 | 12183 | 0.0305433 | 2.97272 | 0.49922 | 0.322046 |
| broader_robust_residual | 2020 | broader_price_study |  | 995955 | 532 | 12183 | 0.0433788 | 2.97383 | 0.505294 | 0.338413 |
| broader_rank_residual | 2020 | broader_price_study |  | 995955 | 532 | 12183 | 0.0549012 | 2.98201 | 0.504966 | 0.437718 |
| broader_tree_residual | 2020 | broader_price_study |  | 995955 | 532 | 12183 | 0.0256739 | 2.97505 | 0.49922 | 0.54818 |
| tail_classifier | 2020 | broader_price_study |  | 36701 | 49 | 12183 | 0.0375098 | 2.99153 | 0.495034 | 0.473006 |
| broader_tail_classifier | 2020 | broader_price_study |  | 995955 | 532 | 12183 | 0.0472407 | 2.98201 | 0.504966 | 0.374085 |
| zero | 2021 | broader_price_study |  | 0 | 0 | 12350 |  | 2.38547 | 0.51004 |  |
| trend | 2021 | broader_price_study |  | 0 | 0 | 12350 | 0.0243232 | 2.38583 | 0.507692 | 0.153461 |
| ridge_reference | 2021 | broader_price_study |  | 49129 | 50 | 12350 | -0.0122157 | 2.40973 | 0.490526 | 0.0475119 |
| market_residual | 2021 | broader_price_study |  | 49129 | 50 | 12350 | -0.0132259 | 2.41494 | 0.490688 | -0.193874 |
| market_sector_residual | 2021 | broader_price_study |  | 49129 | 50 | 12350 | -0.0185403 | 2.41834 | 0.492389 | -0.234931 |
| volatility_interactions | 2021 | broader_price_study |  | 49129 | 50 | 12350 | -0.0153002 | 2.40675 | 0.492551 | -0.0834847 |
| residual_and_volatility | 2021 | broader_price_study |  | 49129 | 50 | 12350 | -0.0185247 | 2.4158 | 0.491903 | -0.195283 |
| longer_lookbacks | 2021 | broader_price_study |  | 49129 | 50 | 12350 | -0.03242 | 2.41447 | 0.485263 | -0.343199 |
| longer_history | 2021 | broader_price_study |  | 133248 | 50 | 12350 | -0.0285504 | 2.39905 | 0.484858 | -0.212542 |
| longer_history_residual | 2021 | broader_price_study |  | 133248 | 50 | 12350 | -0.0265142 | 2.4007 | 0.490769 | -0.460559 |
| broader_universe | 2021 | broader_price_study |  | 423400 | 512 | 12350 | -0.0061416 | 2.39091 | 0.505101 | -0.191713 |
| broader_and_earlier | 2021 | broader_price_study |  | 1.0864e+06 | 543 | 12350 | -0.0089446 | 2.38853 | 0.509312 | -0.159141 |
| broader_residual_volatility | 2021 | broader_price_study |  | 1.0864e+06 | 543 | 12350 | -0.0306504 | 2.39186 | 0.497733 | -0.28535 |
| broader_robust_residual | 2021 | broader_price_study |  | 1.0864e+06 | 543 | 12350 | -0.0229503 | 2.3889 | 0.494494 | -0.293498 |
| broader_rank_residual | 2021 | broader_price_study |  | 1.0864e+06 | 543 | 12350 | -0.03904 | 2.41909 | 0.48996 | -0.251712 |
| broader_tree_residual | 2021 | broader_price_study |  | 1.0864e+06 | 543 | 12350 | -0.045111 | 2.38602 | 0.505911 | -0.420498 |
| tail_classifier | 2021 | broader_price_study |  | 49129 | 50 | 12350 | -0.00448756 | 2.41923 | 0.490769 | -0.0300083 |
| broader_tail_classifier | 2021 | broader_price_study |  | 1.0864e+06 | 543 | 12350 | -0.0395435 | 2.41909 | 0.48996 | -0.266116 |
| price_ridge | 2021 | completion_round1 | price_ridge | 49129 |  | 12350 | 0.000362574 | 2.42463 | 0.500891 | -0.407841 |
| price_ridge | 2021 | completion_round1 | price_ridge | 49129 |  | 12350 | -3.90764e-05 | 2.42422 | 0.501296 | -0.395956 |
| price_ridge | 2021 | completion_round1 | price_ridge | 49129 |  | 12350 | 0.00172344 | 2.42121 | 0.5017 | -0.31029 |
| tfidf | 2021 | completion_round1 | tfidf | 7563 |  | 9487 | 0.0075279 | 2.38448 | 0.505218 | -0.288613 |
| tfidf | 2021 | completion_round1 | tfidf | 7563 |  | 9487 | 0.0116997 | 2.27499 | 0.50838 | -0.0561926 |
| tfidf | 2021 | completion_round1 | tfidf | 7563 |  | 9487 | 0.0114595 | 2.26331 | 0.487298 | -0.0552015 |
| finbert | 2021 | completion_round1 | finbert | 7563 |  | 9487 | 0.010276 | 2.262 | 0.503742 | 0.109311 |
| finbert | 2021 | completion_round1 | finbert | 7563 |  | 9487 | 0.0103098 | 2.262 | 0.503742 | 0.113146 |
| finbert | 2021 | completion_round1 | finbert | 7563 |  | 9487 | 0.0102576 | 2.26197 | 0.502582 | 0.101801 |
| fusion_weight | 2021 | completion_round1 | fusion_weight | 0 |  | 12350 | 0.00428265 | 2.40754 | 0.499757 | -0.156808 |
| fusion_weight | 2021 | completion_round1 | fusion_weight | 0 |  | 12350 | 0.00402487 | 2.40903 | 0.50251 | -0.0993108 |
| fusion_weight | 2021 | completion_round1 | fusion_weight | 0 |  | 12350 | 0.00216009 | 2.41352 | 0.503725 | -0.298097 |
| fusion_neural | 2021 | completion_round1 | fusion_neural | 4200 |  | 12350 | -0.00280281 | 2.41897 | 0.497085 | -0.197369 |
| fusion_gate | 2021 | completion_round1 | fusion_gate | 4200 |  | 12350 | 0.00366171 | 2.40899 | 0.502024 | -0.23864 |
| zero | 2021 | completion_round1 | zero | 0 |  | 12350 |  | 2.38547 | 0.51004 |  |
| trend | 2021 | completion_round1 | trend | 0 |  | 12350 | 0.0243252 | 2.38583 | 0.507692 | 0.153461 |
| price_ridge | 2021 | completion_final | price_ridge | 49129 |  | 12350 | 0.000362574 | 2.42463 | 0.500891 | -0.407841 |
| price_ridge | 2021 | completion_final | price_ridge | 49129 |  | 12350 | -3.90764e-05 | 2.42422 | 0.501296 | -0.395956 |
| price_ridge | 2021 | completion_final | price_ridge | 49129 |  | 12350 | 0.00172344 | 2.42121 | 0.5017 | -0.31029 |
| price_xgboost | 2021 | completion_final | price_xgboost | 49129 |  | 12350 | 0.0137909 | 2.39306 | 0.48996 | -0.242089 |
| price_xgboost | 2021 | completion_final | price_xgboost | 49129 |  | 12350 | 0.00816316 | 2.39578 | 0.491255 | -0.180571 |
| tfidf | 2021 | completion_final | tfidf | 7563 |  | 9487 | 0.0075279 | 2.38448 | 0.505218 | -0.288613 |
| tfidf | 2021 | completion_final | tfidf | 7563 |  | 9487 | 0.0116997 | 2.27499 | 0.50838 | -0.0561926 |
| tfidf | 2021 | completion_final | tfidf | 7563 |  | 9487 | 0.0114595 | 2.26331 | 0.487298 | -0.0552015 |
| finbert | 2021 | completion_final | finbert | 7563 |  | 9487 | 0.010276 | 2.262 | 0.503742 | 0.109311 |
| finbert | 2021 | completion_final | finbert | 7563 |  | 9487 | 0.0103098 | 2.262 | 0.503742 | 0.113146 |
| finbert | 2021 | completion_final | finbert | 7563 |  | 9487 | 0.0102576 | 2.26197 | 0.502582 | 0.101801 |
| fusion_weight | 2021 | completion_final | fusion_weight | 0 |  | 12350 | 0.00338484 | 2.39704 | 0.501457 | -0.276194 |
| fusion_weight | 2021 | completion_final | fusion_weight | 0 |  | 12350 | 0.00268103 | 2.39442 | 0.497166 | -0.274149 |
| fusion_weight | 2021 | completion_final | fusion_weight | 0 |  | 12350 | 0.00398976 | 2.39311 | 0.492713 | -0.350515 |
| fusion_neural | 2021 | completion_final | fusion_neural | 4200 |  | 12350 | 0.00670826 | 2.39431 | 0.501134 | -0.491265 |
| fusion_gate | 2021 | completion_final | fusion_gate | 4200 |  | 12350 | 0.00280305 | 2.39223 | 0.489879 | -0.310513 |
| zero | 2021 | completion_final | zero | 0 |  | 12350 |  | 2.38547 | 0.51004 |  |
| trend | 2021 | completion_final | trend | 0 |  | 12350 | 0.0243252 | 2.38583 | 0.507692 | 0.153461 |


## Appendix F — Earlier quantitative refinement folds


Source: [results/price_refinement/fold_metrics.csv](results/price_refinement/fold_metrics.csv). Rows: 76. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| year | model_name | rows | predicted_rows | coverage | mae_percentage_points | sign_accuracy | mean_daily_spearman | ranked_days | eligible_days |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018 | zero | 12054 | 12054 | 1 | 2.20871 | 0.468724 |  | 0 | 246 |
| 2018 | trend_raw | 12054 | 12054 | 1 | 3.21411 | 0.488717 | -0.0290912 | 246 | 246 |
| 2018 | trend_shrunk | 12054 | 12054 | 1 | 2.21705 | 0.488717 | -0.0290912 | 246 | 246 |
| 2018 | trend | 12054 | 12054 | 1 | 2.20315 | 0.531276 | -0.0290912 | 246 | 246 |
| 2018 | short_reversal | 12054 | 12054 | 1 | 2.20288 | 0.531359 | 0.0104975 | 246 | 246 |
| 2018 | risk_adjusted_trend | 12054 | 12054 | 1 | 2.20315 | 0.531276 | -0.0224855 | 246 | 246 |
| 2018 | low_volatility | 12054 | 12054 | 1 | 2.20315 | 0.531276 | 0.0217164 | 246 | 246 |
| 2018 | ridge_base | 12054 | 12054 | 1 | 2.21952 | 0.536834 | 0.0362938 | 246 | 246 |
| 2018 | ridge_peer | 12054 | 12054 | 1 | 2.2242 | 0.535756 | 0.0397051 | 246 | 246 |
| 2018 | ridge_peer_volume | 12054 | 12054 | 1 | 2.23025 | 0.537664 | 0.0368836 | 246 | 246 |
| 2018 | huber_peer | 12054 | 12054 | 1 | 2.20696 | 0.513771 | 0.0468152 | 246 | 246 |
| 2018 | ridge_recency | 12054 | 12054 | 1 | 2.22069 | 0.535424 | 0.0467583 | 246 | 246 |
| 2018 | tree_peer | 12054 | 12054 | 1 | 2.22155 | 0.530363 | 0.0146871 | 246 | 246 |
| 2018 | tree_peer_seed123 | 12054 | 12054 | 1 | 2.21871 | 0.530778 | 0.0258801 | 246 | 246 |
| 2018 | rank_peer | 12054 | 12054 | 1 | 2.2024 | 0.532603 | 0.0234889 | 246 | 246 |
| 2018 | rank_peer_seed123 | 12054 | 12054 | 1 | 2.2045 | 0.531276 | 0.026421 | 246 | 246 |
| 2018 | ridge_monthly_1y | 12054 | 12054 | 1 | 2.20952 | 0.525884 | 0.0361125 | 246 | 246 |
| 2018 | ridge_monthly_2y | 12054 | 12054 | 1 | 2.20939 | 0.525137 | 0.0222656 | 246 | 246 |
| 2018 | ridge_rank_target | 12054 | 12054 | 1 | 2.20272 | 0.531027 | 0.0256906 | 246 | 246 |
| 2019 | zero | 12103 | 12103 | 1 | 1.96143 | 0.487069 |  | 0 | 247 |
| 2019 | trend_raw | 12103 | 12103 | 1 | 2.90345 | 0.498885 | -0.0189928 | 247 | 247 |
| 2019 | trend_shrunk | 12103 | 12103 | 1 | 1.96698 | 0.498885 | -0.0189928 | 247 | 247 |
| 2019 | trend | 12103 | 12103 | 1 | 1.96272 | 0.512931 | -0.0189928 | 247 | 247 |
| 2019 | short_reversal | 12103 | 12103 | 1 | 1.96275 | 0.513344 | 0.00766007 | 247 | 247 |
| 2019 | risk_adjusted_trend | 12103 | 12103 | 1 | 1.96272 | 0.512931 | -0.0182413 | 247 | 247 |
| 2019 | low_volatility | 12103 | 12103 | 1 | 1.96272 | 0.512931 | -0.0499306 | 247 | 247 |
| 2019 | ridge_base | 12103 | 12103 | 1 | 1.9607 | 0.511361 | 0.0332719 | 247 | 247 |
| 2019 | ridge_peer | 12103 | 12103 | 1 | 1.96971 | 0.506734 | 0.00462695 | 247 | 247 |
| 2019 | ridge_peer_volume | 12103 | 12103 | 1 | 1.96973 | 0.507973 | 0.0041783 | 247 | 247 |
| 2019 | huber_peer | 12103 | 12103 | 1 | 1.96627 | 0.506073 | 0.00878749 | 247 | 247 |
| 2019 | ridge_recency | 12103 | 12103 | 1 | 1.97565 | 0.504255 | -0.00118524 | 247 | 247 |
| 2019 | tree_peer | 12103 | 12103 | 1 | 1.95864 | 0.512931 | 0.0382444 | 247 | 247 |
| 2019 | tree_peer_seed123 | 12103 | 12103 | 1 | 1.95985 | 0.514087 | 0.0361975 | 247 | 247 |
| 2019 | rank_peer | 12103 | 12103 | 1 | 1.96006 | 0.515575 | 0.0321005 | 247 | 247 |
| 2019 | rank_peer_seed123 | 12103 | 12103 | 1 | 1.96085 | 0.512931 | 0.0271466 | 247 | 247 |
| 2019 | ridge_monthly_1y | 12103 | 12103 | 1 | 1.97042 | 0.499793 | 0.0278588 | 247 | 247 |
| 2019 | ridge_monthly_2y | 12103 | 12103 | 1 | 1.96262 | 0.509791 | 0.0354367 | 247 | 247 |
| 2019 | ridge_rank_target | 12103 | 12103 | 1 | 1.95875 | 0.514005 | 0.0266723 | 247 | 247 |
| 2020 | zero | 12183 | 12183 | 1 | 2.98215 | 0.504966 |  | 0 | 248 |
| 2020 | trend_raw | 12183 | 12183 | 1 | 4.40869 | 0.491669 | -0.035008 | 248 | 248 |
| 2020 | trend_shrunk | 12183 | 12183 | 1 | 2.99672 | 0.491669 | -0.035008 | 248 | 248 |
| 2020 | trend | 12183 | 12183 | 1 | 2.98598 | 0.495034 | -0.035008 | 248 | 248 |
| 2020 | short_reversal | 12183 | 12183 | 1 | 2.98277 | 0.499302 | 0.0492526 | 248 | 248 |
| 2020 | risk_adjusted_trend | 12183 | 12183 | 1 | 2.98598 | 0.495034 | -0.0272442 | 248 | 248 |
| 2020 | low_volatility | 12183 | 12183 | 1 | 2.98598 | 0.495034 | -0.0152625 | 248 | 248 |
| 2020 | ridge_base | 12183 | 12183 | 1 | 2.97284 | 0.518674 | 0.0646508 | 248 | 248 |
| 2020 | ridge_peer | 12183 | 12183 | 1 | 2.97312 | 0.520397 | 0.065546 | 248 | 248 |
| 2020 | ridge_peer_volume | 12183 | 12183 | 1 | 2.97309 | 0.52089 | 0.0668145 | 248 | 248 |
| 2020 | huber_peer | 12183 | 12183 | 1 | 2.96927 | 0.51892 | 0.0770405 | 248 | 248 |
| 2020 | ridge_recency | 12183 | 12183 | 1 | 2.9747 | 0.52286 | 0.0573278 | 248 | 248 |
| 2020 | tree_peer | 12183 | 12183 | 1 | 2.98657 | 0.495609 | 0.0245204 | 248 | 248 |
| 2020 | tree_peer_seed123 | 12183 | 12183 | 1 | 2.98867 | 0.495034 | 0.0167726 | 248 | 248 |
| 2020 | rank_peer | 12183 | 12183 | 1 | 2.99042 | 0.495034 | 0.0296289 | 248 | 248 |
| 2020 | rank_peer_seed123 | 12183 | 12183 | 1 | 2.99153 | 0.495034 | 0.0384183 | 248 | 248 |
| 2020 | ridge_monthly_1y | 12183 | 12183 | 1 | 3.00818 | 0.504227 | 0.0164339 | 248 | 248 |
| 2020 | ridge_monthly_2y | 12183 | 12183 | 1 | 2.98349 | 0.513174 | 0.0452259 | 248 | 248 |
| 2020 | ridge_rank_target | 12183 | 12183 | 1 | 2.99153 | 0.495034 | 0.0609906 | 248 | 248 |
| 2021 | zero | 12350 | 12350 | 1 | 2.38547 | 0.51004 |  | 0 | 247 |
| 2021 | trend_raw | 12350 | 12350 | 1 | 3.41316 | 0.507692 | 0.0243232 | 247 | 247 |
| 2021 | trend_shrunk | 12350 | 12350 | 1 | 2.38583 | 0.507692 | 0.0243232 | 247 | 247 |
| 2021 | trend | 12350 | 12350 | 1 | 2.39256 | 0.48996 | 0.0243232 | 247 | 247 |
| 2021 | short_reversal | 12350 | 12350 | 1 | 2.39516 | 0.491255 | -0.00294939 | 247 | 247 |
| 2021 | risk_adjusted_trend | 12350 | 12350 | 1 | 2.39256 | 0.48996 | 0.0170305 | 247 | 247 |
| 2021 | low_volatility | 12350 | 12350 | 1 | 2.39256 | 0.48996 | -0.00220286 | 247 | 247 |
| 2021 | ridge_base | 12350 | 12350 | 1 | 2.40973 | 0.490526 | -0.0122157 | 247 | 247 |
| 2021 | ridge_peer | 12350 | 12350 | 1 | 2.4123 | 0.498057 | -0.010788 | 247 | 247 |
| 2021 | ridge_peer_volume | 12350 | 12350 | 1 | 2.41212 | 0.495789 | -0.00901264 | 247 | 247 |
| 2021 | huber_peer | 12350 | 12350 | 1 | 2.40215 | 0.490445 | -0.0109155 | 247 | 247 |
| 2021 | ridge_recency | 12350 | 12350 | 1 | 2.41754 | 0.500567 | -0.00113905 | 247 | 247 |
| 2021 | tree_peer | 12350 | 12350 | 1 | 2.39401 | 0.490607 | -0.0102618 | 247 | 247 |
| 2021 | tree_peer_seed123 | 12350 | 12350 | 1 | 2.395 | 0.490688 | -0.0120848 | 247 | 247 |
| 2021 | rank_peer | 12350 | 12350 | 1 | 2.40196 | 0.49166 | 0.0101631 | 247 | 247 |
| 2021 | rank_peer_seed123 | 12350 | 12350 | 1 | 2.39971 | 0.490202 | 0.0199068 | 247 | 247 |
| 2021 | ridge_monthly_1y | 12350 | 12350 | 1 | 2.40963 | 0.497733 | -0.00338137 | 247 | 247 |
| 2021 | ridge_monthly_2y | 12350 | 12350 | 1 | 2.41357 | 0.499514 | -0.0144133 | 247 | 247 |
| 2021 | ridge_rank_target | 12350 | 12350 | 1 | 2.41385 | 0.488502 | -0.0137061 | 247 | 247 |


## Appendix G — Larger-history quantitative experiment log


Source: [results/price_study/experiment_log.csv](results/price_study/experiment_log.csv). Rows: 72. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| year | model_name | train_rows | train_tickers | top5_minus_middle10_pp | rows | predicted_rows | coverage | mae_percentage_points | sign_accuracy | mean_daily_spearman | ranked_days | eligible_days |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018 | zero | 0 | 0 |  | 12054 | 12054 | 1 | 2.20871 | 0.468724 |  | 0 | 246 |
| 2018 | trend | 0 | 0 | -0.112958 | 12054 | 12054 | 1 | 2.21705 | 0.488717 | -0.0290912 | 246 | 246 |
| 2018 | ridge_reference | 12054 | 49 | 0.158611 | 12054 | 12054 | 1 | 2.21952 | 0.536834 | 0.0362938 | 246 | 246 |
| 2018 | market_residual | 12054 | 49 | 0.185652 | 12054 | 12054 | 1 | 2.22612 | 0.53335 | 0.0381969 | 246 | 246 |
| 2018 | market_sector_residual | 12054 | 49 | 0.351681 | 12054 | 12054 | 1 | 2.23605 | 0.534511 | 0.0269591 | 246 | 246 |
| 2018 | volatility_interactions | 12054 | 49 | 0.237694 | 12054 | 12054 | 1 | 2.45638 | 0.524141 | 0.0303717 | 246 | 246 |
| 2018 | residual_and_volatility | 12054 | 49 | 0.387717 | 12054 | 12054 | 1 | 2.54233 | 0.525635 | 0.0225079 | 246 | 246 |
| 2018 | longer_lookbacks | 12054 | 49 | 0.129642 | 12054 | 12054 | 1 | 2.2183 | 0.537415 | 0.035477 | 246 | 246 |
| 2018 | longer_history | 96173 | 49 | 0.270564 | 12054 | 12054 | 1 | 2.20536 | 0.525054 | 0.0288133 | 246 | 246 |
| 2018 | longer_history_residual | 96173 | 49 | 0.22058 | 12054 | 12054 | 1 | 2.20446 | 0.52215 | 0.0312062 | 246 | 246 |
| 2018 | broader_universe | 107056 | 453 | 0.17705 | 12054 | 12054 | 1 | 2.20902 | 0.5073 | -0.00805542 | 246 | 246 |
| 2018 | broader_and_earlier | 770053 | 486 | -0.136707 | 12054 | 12054 | 1 | 2.20703 | 0.507549 | -0.0186938 | 246 | 246 |
| 2018 | broader_residual_volatility | 770053 | 486 | -0.0963552 | 12054 | 12054 | 1 | 2.2084 | 0.499419 | -0.0231118 | 246 | 246 |
| 2018 | broader_robust_residual | 770053 | 486 | -0.126947 | 12054 | 12054 | 1 | 2.20776 | 0.499668 | -0.0283167 | 246 | 246 |
| 2018 | broader_rank_residual | 770053 | 486 | 0.0134624 | 12054 | 12054 | 1 | 2.20831 | 0.531276 | -0.0347387 | 246 | 246 |
| 2018 | broader_tree_residual | 770053 | 486 | -0.0126491 | 12054 | 12054 | 1 | 2.20864 | 0.527377 | 0.00186556 | 246 | 246 |
| 2018 | tail_classifier | 12054 | 49 | -0.00725166 | 12054 | 12054 | 1 | 2.20351 | 0.53028 | 0.00160611 | 246 | 246 |
| 2018 | broader_tail_classifier | 770053 | 486 | 0.138595 | 12054 | 12054 | 1 | 2.20831 | 0.531276 | -0.0341206 | 246 | 246 |
| 2019 | zero | 0 | 0 |  | 12103 | 12103 | 1 | 1.96143 | 0.487069 |  | 0 | 247 |
| 2019 | trend | 0 | 0 | 0.154121 | 12103 | 12103 | 1 | 1.96698 | 0.498885 | -0.0189928 | 247 | 247 |
| 2019 | ridge_reference | 24353 | 49 | 0.684477 | 12103 | 12103 | 1 | 1.9607 | 0.511361 | 0.0332719 | 247 | 247 |
| 2019 | market_residual | 24353 | 49 | 0.558713 | 12103 | 12103 | 1 | 1.96165 | 0.514335 | 0.0319912 | 247 | 247 |
| 2019 | market_sector_residual | 24353 | 49 | 0.414173 | 12103 | 12103 | 1 | 1.96194 | 0.515575 | 0.0344022 | 247 | 247 |
| 2019 | volatility_interactions | 24353 | 49 | 0.692872 | 12103 | 12103 | 1 | 1.96092 | 0.512104 | 0.0340246 | 247 | 247 |
| 2019 | residual_and_volatility | 24353 | 49 | 0.402963 | 12103 | 12103 | 1 | 1.96188 | 0.515905 | 0.037589 | 247 | 247 |
| 2019 | longer_lookbacks | 24353 | 49 | 0.533654 | 12103 | 12103 | 1 | 1.96198 | 0.509874 | 0.0259394 | 247 | 247 |
| 2019 | longer_history | 108472 | 49 | 0.516137 | 12103 | 12103 | 1 | 1.96061 | 0.513922 | 0.0175477 | 247 | 247 |
| 2019 | longer_history_residual | 108472 | 49 | 0.580358 | 12103 | 12103 | 1 | 1.96139 | 0.514335 | 0.0121594 | 247 | 247 |
| 2019 | broader_universe | 218107 | 473 | 0.0790473 | 12103 | 12103 | 1 | 1.96611 | 0.491118 | 0.00669421 | 247 | 247 |
| 2019 | broader_and_earlier | 881104 | 506 | 0.391187 | 12103 | 12103 | 1 | 1.96122 | 0.498058 | 0.0160084 | 247 | 247 |
| 2019 | broader_residual_volatility | 881104 | 506 | -0.0517698 | 12103 | 12103 | 1 | 1.96288 | 0.49905 | 0.00230728 | 247 | 247 |
| 2019 | broader_robust_residual | 881104 | 506 | -0.218356 | 12103 | 12103 | 1 | 1.96468 | 0.490705 | -0.0353941 | 247 | 247 |
| 2019 | broader_rank_residual | 881104 | 506 | 0.0308571 | 12103 | 12103 | 1 | 1.96312 | 0.500289 | -0.0210179 | 247 | 247 |
| 2019 | broader_tree_residual | 881104 | 506 | 0.307679 | 12103 | 12103 | 1 | 1.96068 | 0.512518 | 0.0223689 | 247 | 247 |
| 2019 | tail_classifier | 24353 | 49 | 0.510318 | 12103 | 12103 | 1 | 1.95949 | 0.518962 | 0.0342659 | 247 | 247 |
| 2019 | broader_tail_classifier | 881104 | 506 | -0.0451057 | 12103 | 12103 | 1 | 1.96308 | 0.503429 | -0.023885 | 247 | 247 |
| 2020 | zero | 0 | 0 |  | 12183 | 12183 | 1 | 2.98215 | 0.504966 |  | 0 | 248 |
| 2020 | trend | 0 | 0 | 0.0251783 | 12183 | 12183 | 1 | 2.99672 | 0.491669 | -0.035008 | 248 | 248 |
| 2020 | ridge_reference | 36701 | 49 | 0.852375 | 12183 | 12183 | 1 | 2.97284 | 0.518674 | 0.0646508 | 248 | 248 |
| 2020 | market_residual | 36701 | 49 | 0.715606 | 12183 | 12183 | 1 | 2.97218 | 0.516211 | 0.0542688 | 248 | 248 |
| 2020 | market_sector_residual | 36701 | 49 | 0.797934 | 12183 | 12183 | 1 | 2.97264 | 0.517853 | 0.0495966 | 248 | 248 |
| 2020 | volatility_interactions | 36701 | 49 | 0.717357 | 12183 | 12183 | 1 | 2.97852 | 0.521464 | 0.0567714 | 248 | 248 |
| 2020 | residual_and_volatility | 36701 | 49 | 0.592825 | 12183 | 12183 | 1 | 2.9802 | 0.51892 | 0.0442486 | 248 | 248 |
| 2020 | longer_lookbacks | 36701 | 49 | 0.748086 | 12183 | 12183 | 1 | 2.97637 | 0.516211 | 0.0492736 | 248 | 248 |
| 2020 | longer_history | 120820 | 49 | 1.29386 | 12183 | 12183 | 1 | 2.98116 | 0.51063 | 0.0583339 | 248 | 248 |
| 2020 | longer_history_residual | 120820 | 49 | 1.26569 | 12183 | 12183 | 1 | 2.97811 | 0.514077 | 0.0701939 | 248 | 248 |
| 2020 | broader_universe | 332958 | 500 | 0.290073 | 12183 | 12183 | 1 | 2.99693 | 0.486662 | -0.00250373 | 248 | 248 |
| 2020 | broader_and_earlier | 995955 | 532 | 0.864056 | 12183 | 12183 | 1 | 2.98196 | 0.491587 | 0.0151999 | 248 | 248 |
| 2020 | broader_residual_volatility | 995955 | 532 | 0.322046 | 12183 | 12183 | 1 | 2.97272 | 0.49922 | 0.0305433 | 248 | 248 |
| 2020 | broader_robust_residual | 995955 | 532 | 0.338413 | 12183 | 12183 | 1 | 2.97383 | 0.505294 | 0.0433788 | 248 | 248 |
| 2020 | broader_rank_residual | 995955 | 532 | 0.437718 | 12183 | 12183 | 1 | 2.98201 | 0.504966 | 0.0549012 | 248 | 248 |
| 2020 | broader_tree_residual | 995955 | 532 | 0.54818 | 12183 | 12183 | 1 | 2.97505 | 0.49922 | 0.0256739 | 248 | 248 |
| 2020 | tail_classifier | 36701 | 49 | 0.473006 | 12183 | 12183 | 1 | 2.99153 | 0.495034 | 0.0375098 | 248 | 248 |
| 2020 | broader_tail_classifier | 995955 | 532 | 0.374085 | 12183 | 12183 | 1 | 2.98201 | 0.504966 | 0.0472407 | 248 | 248 |
| 2021 | zero | 0 | 0 |  | 12350 | 12350 | 1 | 2.38547 | 0.51004 |  | 0 | 247 |
| 2021 | trend | 0 | 0 | 0.153461 | 12350 | 12350 | 1 | 2.38583 | 0.507692 | 0.0243232 | 247 | 247 |
| 2021 | ridge_reference | 49129 | 50 | 0.0475119 | 12350 | 12350 | 1 | 2.40973 | 0.490526 | -0.0122157 | 247 | 247 |
| 2021 | market_residual | 49129 | 50 | -0.193874 | 12350 | 12350 | 1 | 2.41494 | 0.490688 | -0.0132259 | 247 | 247 |
| 2021 | market_sector_residual | 49129 | 50 | -0.234931 | 12350 | 12350 | 1 | 2.41834 | 0.492389 | -0.0185403 | 247 | 247 |
| 2021 | volatility_interactions | 49129 | 50 | -0.0834847 | 12350 | 12350 | 1 | 2.40675 | 0.492551 | -0.0153002 | 247 | 247 |
| 2021 | residual_and_volatility | 49129 | 50 | -0.195283 | 12350 | 12350 | 1 | 2.4158 | 0.491903 | -0.0185247 | 247 | 247 |
| 2021 | longer_lookbacks | 49129 | 50 | -0.343199 | 12350 | 12350 | 1 | 2.41447 | 0.485263 | -0.03242 | 247 | 247 |
| 2021 | longer_history | 133248 | 50 | -0.212542 | 12350 | 12350 | 1 | 2.39905 | 0.484858 | -0.0285504 | 247 | 247 |
| 2021 | longer_history_residual | 133248 | 50 | -0.460559 | 12350 | 12350 | 1 | 2.4007 | 0.490769 | -0.0265142 | 247 | 247 |
| 2021 | broader_universe | 423400 | 512 | -0.191713 | 12350 | 12350 | 1 | 2.39091 | 0.505101 | -0.0061416 | 247 | 247 |
| 2021 | broader_and_earlier | 1086397 | 543 | -0.159141 | 12350 | 12350 | 1 | 2.38853 | 0.509312 | -0.0089446 | 247 | 247 |
| 2021 | broader_residual_volatility | 1086397 | 543 | -0.28535 | 12350 | 12350 | 1 | 2.39186 | 0.497733 | -0.0306504 | 247 | 247 |
| 2021 | broader_robust_residual | 1086397 | 543 | -0.293498 | 12350 | 12350 | 1 | 2.3889 | 0.494494 | -0.0229503 | 247 | 247 |
| 2021 | broader_rank_residual | 1086397 | 543 | -0.251712 | 12350 | 12350 | 1 | 2.41909 | 0.48996 | -0.03904 | 247 | 247 |
| 2021 | broader_tree_residual | 1086397 | 543 | -0.420498 | 12350 | 12350 | 1 | 2.38602 | 0.505911 | -0.045111 | 128 | 247 |
| 2021 | tail_classifier | 49129 | 50 | -0.0300083 | 12350 | 12350 | 1 | 2.41923 | 0.490769 | -0.00448756 | 247 | 247 |
| 2021 | broader_tail_classifier | 1086397 | 543 | -0.266116 | 12350 | 12350 | 1 | 2.41909 | 0.48996 | -0.0395435 | 247 | 247 |


## Appendix H — All 25 expanded price specifications by year


Source: [results/improvement/price_experiments.csv](results/improvement/price_experiments.csv). Rows: 100. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| name | family | horizon | year | seed | train_rows | rows | rank | top5_minus_middle10_pp | train_max_exit | refit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| momentum63 | rule | 21 | 2020 |  | 120036 | 12433 | 0.0881874 | 4.81193 | 2019-12-31 |  |
| momentum63 | rule | 21 | 2021 |  | 132448 | 12600 | 0.0227256 | 0.977407 | 2020-12-31 |  |
| momentum63 | rule | 21 | 2022 |  | 145048 | 12550 | -0.000412965 | 0.564366 | 2021-12-31 |  |
| momentum63 | rule | 21 | 2023 |  | 157598 | 12500 | -0.0361677 | 1.51545 | 2022-12-30 |  |
| momentum126 | rule | 21 | 2020 |  | 120036 | 12433 | 0.11004 | 4.71602 | 2019-12-31 |  |
| momentum126 | rule | 21 | 2021 |  | 132448 | 12600 | -0.0752731 | -0.286335 | 2020-12-31 |  |
| momentum126 | rule | 21 | 2022 |  | 145048 | 12550 | 0.0558301 | 0.751413 | 2021-12-31 |  |
| momentum126 | rule | 21 | 2023 |  | 157598 | 12500 | 0.0250931 | 2.2837 | 2022-12-30 |  |
| momentum252_skip21 | rule | 21 | 2020 |  | 120036 | 12433 | 0.0630749 | 5.36052 | 2019-12-31 |  |
| momentum252_skip21 | rule | 21 | 2021 |  | 132448 | 12600 | -0.0818844 | -2.60793 | 2020-12-31 |  |
| momentum252_skip21 | rule | 21 | 2022 |  | 145048 | 12550 | 0.0707782 | 0.128319 | 2021-12-31 |  |
| momentum252_skip21 | rule | 21 | 2023 |  | 157598 | 12500 | -0.00137494 | 1.46591 | 2022-12-30 |  |
| short_reversal | rule | 21 | 2020 |  | 120036 | 12433 | -0.00780555 | 0.795993 | 2019-12-31 |  |
| short_reversal | rule | 21 | 2021 |  | 132448 | 12600 | 1.26804e-05 | -0.0863419 | 2020-12-31 |  |
| short_reversal | rule | 21 | 2022 |  | 145048 | 12550 | 0.0110757 | -0.190159 | 2021-12-31 |  |
| short_reversal | rule | 21 | 2023 |  | 157598 | 12500 | 0.0166027 | 1.45877 | 2022-12-30 |  |
| low_volatility | rule | 21 | 2020 |  | 120036 | 12433 | -0.0359493 | -0.720296 | 2019-12-31 |  |
| low_volatility | rule | 21 | 2021 |  | 132448 | 12600 | 0.00507652 | -0.857486 | 2020-12-31 |  |
| low_volatility | rule | 21 | 2022 |  | 145048 | 12550 | 0.140829 | 1.18926 | 2021-12-31 |  |
| low_volatility | rule | 21 | 2023 |  | 157598 | 12500 | -0.155652 | -2.08392 | 2022-12-30 |  |
| trend_blend | rule | 21 | 2020 |  | 120036 | 12433 | 0.0749429 | 3.04397 | 2019-12-31 |  |
| trend_blend | rule | 21 | 2021 |  | 132448 | 12600 | -0.0246945 | 0.107643 | 2020-12-31 |  |
| trend_blend | rule | 21 | 2022 |  | 145048 | 12550 | -0.0141768 | 0.0631551 | 2021-12-31 |  |
| trend_blend | rule | 21 | 2023 |  | 157598 | 12500 | -0.042382 | 0.604559 | 2022-12-30 |  |
| ridge_h5_a100 | ridge | 5 | 2020 |  | 86064 | 12433 | 0.0434809 | 0.845418 | 2019-12-31 |  |
| ridge_h5_a100 | ridge | 5 | 2021 |  | 86173 | 12600 | 0.00744881 | -0.343399 | 2020-12-31 |  |
| ridge_h5_a100 | ridge | 5 | 2022 |  | 86425 | 12550 | -0.0907399 | -0.764209 | 2021-12-31 |  |
| ridge_h5_a100 | ridge | 5 | 2023 |  | 86627 | 12500 | 0.00894823 | 0.677863 | 2022-12-30 |  |
| ridge_h5_a1000 | ridge | 5 | 2020 |  | 86064 | 12433 | 0.0470099 | 0.972559 | 2019-12-31 |  |
| ridge_h5_a1000 | ridge | 5 | 2021 |  | 86173 | 12600 | 0.00691263 | -0.309449 | 2020-12-31 |  |
| ridge_h5_a1000 | ridge | 5 | 2022 |  | 86425 | 12550 | -0.0920919 | -0.905839 | 2021-12-31 |  |
| ridge_h5_a1000 | ridge | 5 | 2023 |  | 86627 | 12500 | 0.00976162 | 0.784578 | 2022-12-30 |  |
| ridge_h5_a10000 | ridge | 5 | 2020 |  | 86064 | 12433 | 0.0516223 | 1.02937 | 2019-12-31 |  |
| ridge_h5_a10000 | ridge | 5 | 2021 |  | 86173 | 12600 | 0.00837809 | -0.387077 | 2020-12-31 |  |
| ridge_h5_a10000 | ridge | 5 | 2022 |  | 86425 | 12550 | -0.0921614 | -0.753816 | 2021-12-31 |  |
| ridge_h5_a10000 | ridge | 5 | 2023 |  | 86627 | 12500 | 0.0116636 | 0.749452 | 2022-12-30 |  |
| ridge_h21_a100 | ridge | 21 | 2020 |  | 85280 | 12433 | 0.082093 | 4.40395 | 2019-12-31 |  |
| ridge_h21_a100 | ridge | 21 | 2021 |  | 85373 | 12600 | 0.0162498 | -0.343755 | 2020-12-31 |  |
| ridge_h21_a100 | ridge | 21 | 2022 |  | 85625 | 12550 | -0.201668 | -2.6441 | 2021-12-31 |  |
| ridge_h21_a100 | ridge | 21 | 2023 |  | 85827 | 12500 | 0.0825987 | 3.40983 | 2022-12-30 |  |
| ridge_h21_a1000 | ridge | 21 | 2020 |  | 85280 | 12433 | 0.0784351 | 4.75876 | 2019-12-31 |  |
| ridge_h21_a1000 | ridge | 21 | 2021 |  | 85373 | 12600 | 0.0226191 | -0.542685 | 2020-12-31 |  |
| ridge_h21_a1000 | ridge | 21 | 2022 |  | 85625 | 12550 | -0.199519 | -2.77962 | 2021-12-31 |  |
| ridge_h21_a1000 | ridge | 21 | 2023 |  | 85827 | 12500 | 0.0941493 | 3.83447 | 2022-12-30 |  |
| ridge_h21_a10000 | ridge | 21 | 2020 |  | 85280 | 12433 | 0.082587 | 4.28714 | 2019-12-31 |  |
| ridge_h21_a10000 | ridge | 21 | 2021 |  | 85373 | 12600 | 0.046119 | -0.998859 | 2020-12-31 |  |
| ridge_h21_a10000 | ridge | 21 | 2022 |  | 85625 | 12550 | -0.194291 | -2.49175 | 2021-12-31 |  |
| ridge_h21_a10000 | ridge | 21 | 2023 |  | 85827 | 12500 | 0.124455 | 4.09647 | 2022-12-30 |  |
| xgb_h5_s42 | xgb | 5 | 2020 | 42 | 61397 | 12433 | 0.05261 | 0.955528 | 2019-12-31 |  |
| xgb_h5_s42 | xgb | 5 | 2021 | 42 | 61477 | 12600 | 0.0118218 | -0.0256132 | 2020-12-31 |  |
| xgb_h5_s42 | xgb | 5 | 2022 | 42 | 61729 | 12550 | -0.0676928 | -0.518043 | 2021-12-31 |  |
| xgb_h5_s42 | xgb | 5 | 2023 | 42 | 61980 | 12500 | -0.0392883 | -0.0718945 | 2022-12-30 |  |
| xgb_h5_s123 | xgb | 5 | 2020 | 123 | 61397 | 12433 | 0.0470013 | 0.925859 | 2019-12-31 |  |
| xgb_h5_s123 | xgb | 5 | 2021 | 123 | 61477 | 12600 | 0.00999165 | -0.177352 | 2020-12-31 |  |
| xgb_h5_s123 | xgb | 5 | 2022 | 123 | 61729 | 12550 | -0.0725883 | -0.554583 | 2021-12-31 |  |
| xgb_h5_s123 | xgb | 5 | 2023 | 123 | 61980 | 12500 | -0.0346051 | 0.0282926 | 2022-12-30 |  |
| xgb_h21_s42 | xgb | 21 | 2020 | 42 | 60613 | 12433 | 0.0854595 | 2.27269 | 2019-12-31 |  |
| xgb_h21_s42 | xgb | 21 | 2021 | 42 | 60677 | 12600 | 0.0728598 | 0.376747 | 2020-12-31 |  |
| xgb_h21_s42 | xgb | 21 | 2022 | 42 | 60929 | 12550 | -0.165946 | -1.67882 | 2021-12-31 |  |
| xgb_h21_s42 | xgb | 21 | 2023 | 42 | 61180 | 12500 | -0.0552582 | 0.0227875 | 2022-12-30 |  |
| xgb_h21_s123 | xgb | 21 | 2020 | 123 | 60613 | 12433 | 0.0780194 | 2.45701 | 2019-12-31 |  |
| xgb_h21_s123 | xgb | 21 | 2021 | 123 | 60677 | 12600 | 0.0895011 | 0.447945 | 2020-12-31 |  |
| xgb_h21_s123 | xgb | 21 | 2022 | 123 | 60929 | 12550 | -0.166985 | -1.99694 | 2021-12-31 |  |
| xgb_h21_s123 | xgb | 21 | 2023 | 123 | 61180 | 12500 | -0.0624355 | -0.559729 | 2022-12-30 |  |
| ranker_h5 | ranker | 5 | 2020 | 42 | 61397 | 12433 | 0.0143887 | 0.797131 | 2019-12-31 |  |
| ranker_h5 | ranker | 5 | 2021 | 42 | 61477 | 12600 | 0.000334432 | -0.122802 | 2020-12-31 |  |
| ranker_h5 | ranker | 5 | 2022 | 42 | 61729 | 12550 | -0.0850139 | -0.816311 | 2021-12-31 |  |
| ranker_h5 | ranker | 5 | 2023 | 42 | 61980 | 12500 | 0.0204848 | -0.207637 | 2022-12-30 |  |
| ranker_h21 | ranker | 21 | 2020 | 42 | 60613 | 12433 | 0.0597687 | 2.45587 | 2019-12-31 |  |
| ranker_h21 | ranker | 21 | 2021 | 42 | 60677 | 12600 | -0.00154097 | -0.79858 | 2020-12-31 |  |
| ranker_h21 | ranker | 21 | 2022 | 42 | 60929 | 12550 | -0.174776 | -2.80519 | 2021-12-31 |  |
| ranker_h21 | ranker | 21 | 2023 | 42 | 61180 | 12500 | 0.0171429 | -2.52202 | 2022-12-30 |  |
| hist_h5 | hist | 5 | 2020 | 42 | 61397 | 12433 | 0.0345789 | 0.792026 | 2019-12-31 |  |
| hist_h5 | hist | 5 | 2021 | 42 | 61477 | 12600 | 0.00998789 | -0.494746 | 2020-12-31 |  |
| hist_h5 | hist | 5 | 2022 | 42 | 61729 | 12550 | -0.0546313 | -0.792166 | 2021-12-31 |  |
| hist_h5 | hist | 5 | 2023 | 42 | 61980 | 12500 | -0.0420978 | -0.106669 | 2022-12-30 |  |
| hist_h21 | hist | 21 | 2020 | 42 | 60613 | 12433 | 0.0282271 | 0.850339 | 2019-12-31 |  |
| hist_h21 | hist | 21 | 2021 | 42 | 60677 | 12600 | 0.0309782 | -0.450925 | 2020-12-31 |  |
| hist_h21 | hist | 21 | 2022 | 42 | 60929 | 12550 | -0.165344 | -1.3372 | 2021-12-31 |  |
| hist_h21 | hist | 21 | 2023 | 42 | 61180 | 12500 | -0.0324489 | 0.269422 | 2022-12-30 |  |
| extratrees_h5 | extra | 5 | 2020 | 42 | 61397 | 12433 | 0.0318643 | 0.392373 | 2019-12-31 |  |
| extratrees_h5 | extra | 5 | 2021 | 42 | 61477 | 12600 | 0.034593 | -0.143454 | 2020-12-31 |  |
| extratrees_h5 | extra | 5 | 2022 | 42 | 61729 | 12550 | -0.0845852 | -0.618031 | 2021-12-31 |  |
| extratrees_h5 | extra | 5 | 2023 | 42 | 61980 | 12500 | -0.0671907 | -0.212632 | 2022-12-30 |  |
| extratrees_h21 | extra | 21 | 2020 | 42 | 60613 | 12433 | 0.0698993 | 1.78765 | 2019-12-31 |  |
| extratrees_h21 | extra | 21 | 2021 | 42 | 60677 | 12600 | 0.0406128 | -0.239031 | 2020-12-31 |  |
| extratrees_h21 | extra | 21 | 2022 | 42 | 60929 | 12550 | -0.154223 | -1.79378 | 2021-12-31 |  |
| extratrees_h21 | extra | 21 | 2023 | 42 | 61180 | 12500 | -0.0183344 | 0.172749 | 2022-12-30 |  |
| rolling_price_rank21 | adaptive | 21 | 2020 |  |  | 12433 | -0.0585406 |  |  | quarterly |
| rolling_price_rank21 | adaptive | 21 | 2021 |  |  | 12600 | 0.0561401 |  |  | quarterly |
| rolling_price_rank21 | adaptive | 21 | 2022 |  |  | 12550 | -0.0410452 |  |  | quarterly |
| rolling_price_rank21 | adaptive | 21 | 2023 |  |  | 12500 | -0.0544438 |  |  | quarterly |
| rolling_price_ridge21 | adaptive | 21 | 2020 |  |  | 12433 | 0.0245091 |  |  | quarterly |
| rolling_price_ridge21 | adaptive | 21 | 2021 |  |  | 12600 | 0.0810807 |  |  | quarterly |
| rolling_price_ridge21 | adaptive | 21 | 2022 |  |  | 12550 | -0.0110636 |  |  | quarterly |
| rolling_price_ridge21 | adaptive | 21 | 2023 |  |  | 12500 | -0.131757 |  |  | quarterly |
| regime_factor21 | adaptive | 21 | 2020 |  |  | 12433 | 0.0587969 |  |  | quarterly |
| regime_factor21 | adaptive | 21 | 2021 |  |  | 12600 | -0.0506109 |  |  | quarterly |
| regime_factor21 | adaptive | 21 | 2022 |  |  | 12550 | 0.00706334 |  |  | quarterly |
| regime_factor21 | adaptive | 21 | 2023 |  |  | 12500 | -0.0506215 |  |  | quarterly |


## Appendix I — All 20 expanded news specifications by year


Source: [results/improvement/news_experiments.csv](results/improvement/news_experiments.csv). Rows: 80. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| name | kind | mode | horizon | year | train_rows | rows | rank | top5_minus_middle10_pp | train_max_exit | refit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| semantic_all_h5_a100 | semantic | all | 5 | 2020 | 50716 | 10084 | 0.0480235 | 0.398274 | 2019-12-31 |  |
| semantic_all_h5_a100 | semantic | all | 5 | 2021 | 60963 | 9487 | 0.00337542 | -0.133809 | 2020-12-31 |  |
| semantic_all_h5_a100 | semantic | all | 5 | 2022 | 70628 | 9874 | -0.0418715 | -0.174606 | 2021-12-31 |  |
| semantic_all_h5_a100 | semantic | all | 5 | 2023 | 80694 | 10135 | 0.00622131 | -0.235084 | 2022-12-30 |  |
| semantic_all_h5_a1000 | semantic | all | 5 | 2020 | 50716 | 10084 | 0.0517325 | 0.345477 | 2019-12-31 |  |
| semantic_all_h5_a1000 | semantic | all | 5 | 2021 | 60963 | 9487 | 0.00436406 | -0.202321 | 2020-12-31 |  |
| semantic_all_h5_a1000 | semantic | all | 5 | 2022 | 70628 | 9874 | -0.0432508 | -0.173653 | 2021-12-31 |  |
| semantic_all_h5_a1000 | semantic | all | 5 | 2023 | 80694 | 10135 | 0.00802632 | -0.286016 | 2022-12-30 |  |
| semantic_all_h21_a100 | semantic | all | 21 | 2020 | 50184 | 9474 | 0.12359 | 3.4754 | 2019-12-31 |  |
| semantic_all_h21_a100 | semantic | all | 21 | 2021 | 60353 | 8870 | 0.017649 | 0.613254 | 2020-12-31 |  |
| semantic_all_h21_a100 | semantic | all | 21 | 2022 | 70011 | 9227 | -0.108589 | -1.34923 | 2021-12-31 |  |
| semantic_all_h21_a100 | semantic | all | 21 | 2023 | 80047 | 9470 | -0.00750167 | 1.50067 | 2022-12-30 |  |
| semantic_all_h21_a1000 | semantic | all | 21 | 2020 | 50184 | 9474 | 0.128464 | 3.6922 | 2019-12-31 |  |
| semantic_all_h21_a1000 | semantic | all | 21 | 2021 | 60353 | 8870 | 0.0131803 | 0.539679 | 2020-12-31 |  |
| semantic_all_h21_a1000 | semantic | all | 21 | 2022 | 70011 | 9227 | -0.108463 | -1.32246 | 2021-12-31 |  |
| semantic_all_h21_a1000 | semantic | all | 21 | 2023 | 80047 | 9470 | -0.00797406 | 1.40901 | 2022-12-30 |  |
| semantic_direct_h5_a100 | semantic | direct | 5 | 2020 | 39524 | 8352 | 0.0644284 | 0.778159 | 2019-12-31 |  |
| semantic_direct_h5_a100 | semantic | direct | 5 | 2021 | 47998 | 7598 | -0.0103186 | 0.0258958 | 2020-12-31 |  |
| semantic_direct_h5_a100 | semantic | direct | 5 | 2022 | 55722 | 9220 | -0.0455666 | -0.475622 | 2021-12-31 |  |
| semantic_direct_h5_a100 | semantic | direct | 5 | 2023 | 65106 | 9648 | -0.00317533 | 0.0324555 | 2022-12-30 |  |
| semantic_direct_h5_a1000 | semantic | direct | 5 | 2020 | 39524 | 8352 | 0.0629252 | 0.786243 | 2019-12-31 |  |
| semantic_direct_h5_a1000 | semantic | direct | 5 | 2021 | 47998 | 7598 | -0.00747622 | 0.124081 | 2020-12-31 |  |
| semantic_direct_h5_a1000 | semantic | direct | 5 | 2022 | 55722 | 9220 | -0.0475949 | -0.446671 | 2021-12-31 |  |
| semantic_direct_h5_a1000 | semantic | direct | 5 | 2023 | 65106 | 9648 | -0.00512706 | 0.028168 | 2022-12-30 |  |
| semantic_direct_h21_a100 | semantic | direct | 21 | 2020 | 39062 | 7910 | 0.0968675 | 2.74786 | 2019-12-31 |  |
| semantic_direct_h21_a100 | semantic | direct | 21 | 2021 | 47556 | 7066 | -0.019632 | -0.125742 | 2020-12-31 |  |
| semantic_direct_h21_a100 | semantic | direct | 21 | 2022 | 55190 | 8615 | -0.104096 | -2.29529 | 2021-12-31 |  |
| semantic_direct_h21_a100 | semantic | direct | 21 | 2023 | 64501 | 9015 | 0.0525785 | 1.92562 | 2022-12-30 |  |
| semantic_direct_h21_a1000 | semantic | direct | 21 | 2020 | 39062 | 7910 | 0.108053 | 2.71829 | 2019-12-31 |  |
| semantic_direct_h21_a1000 | semantic | direct | 21 | 2021 | 47556 | 7066 | -0.0244456 | -0.0173553 | 2020-12-31 |  |
| semantic_direct_h21_a1000 | semantic | direct | 21 | 2022 | 55190 | 8615 | -0.105269 | -2.40224 | 2021-12-31 |  |
| semantic_direct_h21_a1000 | semantic | direct | 21 | 2023 | 64501 | 9015 | 0.0516526 | 1.86672 | 2022-12-30 |  |
| semantic_context_h5_a100 | semantic | context | 5 | 2020 | 39524 | 9832 | 0.0469973 | 0.810614 | 2019-12-31 |  |
| semantic_context_h5_a100 | semantic | context | 5 | 2021 | 49478 | 9355 | 0.00857707 | 0.378125 | 2020-12-31 |  |
| semantic_context_h5_a100 | semantic | context | 5 | 2022 | 59007 | 9818 | -0.0560124 | -0.761595 | 2021-12-31 |  |
| semantic_context_h5_a100 | semantic | context | 5 | 2023 | 69015 | 10078 | 0.00731633 | -0.0615868 | 2022-12-30 |  |
| semantic_context_h5_a1000 | semantic | context | 5 | 2020 | 39524 | 9832 | 0.0461261 | 0.88855 | 2019-12-31 |  |
| semantic_context_h5_a1000 | semantic | context | 5 | 2021 | 49478 | 9355 | 0.0122214 | 0.365834 | 2020-12-31 |  |
| semantic_context_h5_a1000 | semantic | context | 5 | 2022 | 59007 | 9818 | -0.0580529 | -0.710016 | 2021-12-31 |  |
| semantic_context_h5_a1000 | semantic | context | 5 | 2023 | 69015 | 10078 | 0.0076386 | -0.0623951 | 2022-12-30 |  |
| semantic_context_h21_a100 | semantic | context | 21 | 2020 | 39062 | 9240 | 0.141381 | 4.20198 | 2019-12-31 |  |
| semantic_context_h21_a100 | semantic | context | 21 | 2021 | 48886 | 8739 | 0.0189345 | 1.31047 | 2020-12-31 |  |
| semantic_context_h21_a100 | semantic | context | 21 | 2022 | 58391 | 9179 | -0.132222 | -2.0519 | 2021-12-31 |  |
| semantic_context_h21_a100 | semantic | context | 21 | 2023 | 68376 | 9416 | -0.00795384 | 1.92179 | 2022-12-30 |  |
| semantic_context_h21_a1000 | semantic | context | 21 | 2020 | 39062 | 9240 | 0.144884 | 3.99656 | 2019-12-31 |  |
| semantic_context_h21_a1000 | semantic | context | 21 | 2021 | 48886 | 8739 | 0.0181529 | 1.61056 | 2020-12-31 |  |
| semantic_context_h21_a1000 | semantic | context | 21 | 2022 | 58391 | 9179 | -0.135211 | -1.95704 | 2021-12-31 |  |
| semantic_context_h21_a1000 | semantic | context | 21 | 2023 | 68376 | 9416 | -0.00713108 | 2.26499 | 2022-12-30 |  |
| sentiment_context_h5_a100 | sentiment | context | 5 | 2020 | 39524 | 9832 | -0.028542 | 0.189326 | 2019-12-31 |  |
| sentiment_context_h5_a100 | sentiment | context | 5 | 2021 | 49478 | 9355 | -0.0279184 | -0.37429 | 2020-12-31 |  |
| sentiment_context_h5_a100 | sentiment | context | 5 | 2022 | 59007 | 9818 | -0.0244012 | -0.298815 | 2021-12-31 |  |
| sentiment_context_h5_a100 | sentiment | context | 5 | 2023 | 69015 | 10078 | -0.0253489 | -0.117878 | 2022-12-30 |  |
| sentiment_context_h5_a1000 | sentiment | context | 5 | 2020 | 39524 | 9832 | -0.0272666 | 0.21874 | 2019-12-31 |  |
| sentiment_context_h5_a1000 | sentiment | context | 5 | 2021 | 49478 | 9355 | -0.027871 | -0.371742 | 2020-12-31 |  |
| sentiment_context_h5_a1000 | sentiment | context | 5 | 2022 | 59007 | 9818 | -0.0244752 | -0.31482 | 2021-12-31 |  |
| sentiment_context_h5_a1000 | sentiment | context | 5 | 2023 | 69015 | 10078 | -0.0245227 | -0.112182 | 2022-12-30 |  |
| sentiment_context_h21_a100 | sentiment | context | 21 | 2020 | 39062 | 9240 | -0.0674013 | 1.10273 | 2019-12-31 |  |
| sentiment_context_h21_a100 | sentiment | context | 21 | 2021 | 48886 | 8739 | -0.0108045 | 0.329059 | 2020-12-31 |  |
| sentiment_context_h21_a100 | sentiment | context | 21 | 2022 | 58391 | 9179 | -0.018773 | -1.34629 | 2021-12-31 |  |
| sentiment_context_h21_a100 | sentiment | context | 21 | 2023 | 68376 | 9416 | 0.0621455 | 3.04931 | 2022-12-30 |  |
| sentiment_context_h21_a1000 | sentiment | context | 21 | 2020 | 39062 | 9240 | -0.0678557 | 1.1695 | 2019-12-31 |  |
| sentiment_context_h21_a1000 | sentiment | context | 21 | 2021 | 48886 | 8739 | -0.0108766 | 0.385221 | 2020-12-31 |  |
| sentiment_context_h21_a1000 | sentiment | context | 21 | 2022 | 58391 | 9179 | -0.0191228 | -1.32813 | 2021-12-31 |  |
| sentiment_context_h21_a1000 | sentiment | context | 21 | 2023 | 68376 | 9416 | 0.0619373 | 3.03044 | 2022-12-30 |  |
| tfidf_direct_h5 | tfidf | direct | 5 | 2020 | 39524 | 8352 | 0.0653757 | 0.625825 | 2019-12-31 |  |
| tfidf_direct_h5 | tfidf | direct | 5 | 2021 | 47998 | 7598 | 0.0307277 | 0.229049 | 2020-12-31 |  |
| tfidf_direct_h5 | tfidf | direct | 5 | 2022 | 55722 | 9220 | -0.0473936 | -0.662369 | 2021-12-31 |  |
| tfidf_direct_h5 | tfidf | direct | 5 | 2023 | 65106 | 9648 | 0.00289701 | 0.0341592 | 2022-12-30 |  |
| tfidf_direct_h21 | tfidf | direct | 21 | 2020 | 39062 | 7910 | 0.151016 | 4.07894 | 2019-12-31 |  |
| tfidf_direct_h21 | tfidf | direct | 21 | 2021 | 47556 | 7066 | 0.0184584 | 1.50307 | 2020-12-31 |  |
| tfidf_direct_h21 | tfidf | direct | 21 | 2022 | 55190 | 8615 | -0.15557 | -2.3473 | 2021-12-31 |  |
| tfidf_direct_h21 | tfidf | direct | 21 | 2023 | 64501 | 9015 | 0.0120595 | 2.38235 | 2022-12-30 |  |
| rolling_news_context21 | adaptive_semantic | context | 21 | 2020 |  | 10006 | 0.0798791 |  |  | quarterly |
| rolling_news_context21 | adaptive_semantic | context | 21 | 2021 |  | 9545 | -0.0149118 |  |  | quarterly |
| rolling_news_context21 | adaptive_semantic | context | 21 | 2022 |  | 10014 | -0.0272595 |  |  | quarterly |
| rolling_news_context21 | adaptive_semantic | context | 21 | 2023 |  | 10156 | -0.0340197 |  |  | quarterly |
| rolling_news_direct21 | adaptive_semantic | direct | 21 | 2020 |  | 8478 | 0.101104 |  |  | quarterly |
| rolling_news_direct21 | adaptive_semantic | direct | 21 | 2021 |  | 7762 | -0.0589707 |  |  | quarterly |
| rolling_news_direct21 | adaptive_semantic | direct | 21 | 2022 |  | 9405 | -0.00153785 |  |  | quarterly |
| rolling_news_direct21 | adaptive_semantic | direct | 21 | 2023 |  | 9712 | -0.0251597 |  |  | quarterly |


## Appendix J — Two early-fusion learners by year


Source: [results/improvement/joint_experiments.csv](results/improvement/joint_experiments.csv). Rows: 8. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| name | family | horizon | year | train_rows | rank | seconds |
| --- | --- | --- | --- | --- | --- | --- |
| joint_ridge21 | ridge | 21 | 2020 | 60613 | 0.137872 | 2.12688 |
| joint_ridge21 | ridge | 21 | 2021 | 60677 | 0.0690618 | 1.75705 |
| joint_ridge21 | ridge | 21 | 2022 | 60929 | -0.170484 | 1.91458 |
| joint_ridge21 | ridge | 21 | 2023 | 61180 | -0.031271 | 2.16414 |
| joint_xgb21 | xgb | 21 | 2020 | 60613 | 0.083196 | 3.40595 |
| joint_xgb21 | xgb | 21 | 2021 | 60677 | 0.0689038 | 3.09263 |
| joint_xgb21 | xgb | 21 | 2022 | 60929 | -0.158312 | 3.06043 |
| joint_xgb21 | xgb | 21 | 2023 | 61180 | -0.119842 | 3.18414 |


## Appendix K — All 84 late-fusion variants by year


Source: [results/improvement/fusion_prediction_experiments.csv](results/improvement/fusion_prediction_experiments.csv). Rows: 336. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| model_name | year | kind | price_base | news_base | news_weight | correction | rank |
| --- | --- | --- | --- | --- | --- | --- | --- |
| momentum63__rolling_news_context21__news5 | 2020 | fixed_rank | momentum63 | rolling_news_context21 | 0.05 |  | 0.0897413 |
| momentum63__rolling_news_context21__news5 | 2021 | fixed_rank | momentum63 | rolling_news_context21 | 0.05 |  | 0.0217895 |
| momentum63__rolling_news_context21__news5 | 2022 | fixed_rank | momentum63 | rolling_news_context21 | 0.05 |  | -4.30085e-05 |
| momentum63__rolling_news_context21__news5 | 2023 | fixed_rank | momentum63 | rolling_news_context21 | 0.05 |  | -0.0367334 |
| momentum63__rolling_news_context21__news15 | 2020 | fixed_rank | momentum63 | rolling_news_context21 | 0.15 |  | 0.0940429 |
| momentum63__rolling_news_context21__news15 | 2021 | fixed_rank | momentum63 | rolling_news_context21 | 0.15 |  | 0.016862 |
| momentum63__rolling_news_context21__news15 | 2022 | fixed_rank | momentum63 | rolling_news_context21 | 0.15 |  | 0.000829474 |
| momentum63__rolling_news_context21__news15 | 2023 | fixed_rank | momentum63 | rolling_news_context21 | 0.15 |  | -0.0378138 |
| momentum63__rolling_news_context21__news30 | 2020 | fixed_rank | momentum63 | rolling_news_context21 | 0.3 |  | 0.100392 |
| momentum63__rolling_news_context21__news30 | 2021 | fixed_rank | momentum63 | rolling_news_context21 | 0.3 |  | 0.00938353 |
| momentum63__rolling_news_context21__news30 | 2022 | fixed_rank | momentum63 | rolling_news_context21 | 0.3 |  | 0.00536086 |
| momentum63__rolling_news_context21__news30 | 2023 | fixed_rank | momentum63 | rolling_news_context21 | 0.3 |  | -0.0383058 |
| momentum63__rolling_news_direct21__news5 | 2020 | fixed_rank | momentum63 | rolling_news_direct21 | 0.05 |  | 0.0898995 |
| momentum63__rolling_news_direct21__news5 | 2021 | fixed_rank | momentum63 | rolling_news_direct21 | 0.05 |  | 0.0210775 |
| momentum63__rolling_news_direct21__news5 | 2022 | fixed_rank | momentum63 | rolling_news_direct21 | 0.05 |  | 0.000267655 |
| momentum63__rolling_news_direct21__news5 | 2023 | fixed_rank | momentum63 | rolling_news_direct21 | 0.05 |  | -0.0359952 |
| momentum63__rolling_news_direct21__news15 | 2020 | fixed_rank | momentum63 | rolling_news_direct21 | 0.15 |  | 0.0961504 |
| momentum63__rolling_news_direct21__news15 | 2021 | fixed_rank | momentum63 | rolling_news_direct21 | 0.15 |  | 0.015145 |
| momentum63__rolling_news_direct21__news15 | 2022 | fixed_rank | momentum63 | rolling_news_direct21 | 0.15 |  | 0.00376578 |
| momentum63__rolling_news_direct21__news15 | 2023 | fixed_rank | momentum63 | rolling_news_direct21 | 0.15 |  | -0.0375381 |
| momentum63__rolling_news_direct21__news30 | 2020 | fixed_rank | momentum63 | rolling_news_direct21 | 0.3 |  | 0.104678 |
| momentum63__rolling_news_direct21__news30 | 2021 | fixed_rank | momentum63 | rolling_news_direct21 | 0.3 |  | 0.00302935 |
| momentum63__rolling_news_direct21__news30 | 2022 | fixed_rank | momentum63 | rolling_news_direct21 | 0.3 |  | 0.00932284 |
| momentum63__rolling_news_direct21__news30 | 2023 | fixed_rank | momentum63 | rolling_news_direct21 | 0.3 |  | -0.0382314 |
| momentum63__semantic_context_h21_a1000__news5 | 2020 | fixed_rank | momentum63 | semantic_context_h21_a1000 | 0.05 |  | 0.0906202 |
| momentum63__semantic_context_h21_a1000__news5 | 2021 | fixed_rank | momentum63 | semantic_context_h21_a1000 | 0.05 |  | 0.0220196 |
| momentum63__semantic_context_h21_a1000__news5 | 2022 | fixed_rank | momentum63 | semantic_context_h21_a1000 | 0.05 |  | -0.0027144 |
| momentum63__semantic_context_h21_a1000__news5 | 2023 | fixed_rank | momentum63 | semantic_context_h21_a1000 | 0.05 |  | -0.0360256 |
| momentum63__semantic_context_h21_a1000__news15 | 2020 | fixed_rank | momentum63 | semantic_context_h21_a1000 | 0.15 |  | 0.100751 |
| momentum63__semantic_context_h21_a1000__news15 | 2021 | fixed_rank | momentum63 | semantic_context_h21_a1000 | 0.15 |  | 0.0213457 |
| momentum63__semantic_context_h21_a1000__news15 | 2022 | fixed_rank | momentum63 | semantic_context_h21_a1000 | 0.15 |  | -0.0130278 |
| momentum63__semantic_context_h21_a1000__news15 | 2023 | fixed_rank | momentum63 | semantic_context_h21_a1000 | 0.15 |  | -0.0383919 |
| momentum63__semantic_context_h21_a1000__news30 | 2020 | fixed_rank | momentum63 | semantic_context_h21_a1000 | 0.3 |  | 0.117688 |
| momentum63__semantic_context_h21_a1000__news30 | 2021 | fixed_rank | momentum63 | semantic_context_h21_a1000 | 0.3 |  | 0.0195171 |
| momentum63__semantic_context_h21_a1000__news30 | 2022 | fixed_rank | momentum63 | semantic_context_h21_a1000 | 0.3 |  | -0.0300528 |
| momentum63__semantic_context_h21_a1000__news30 | 2023 | fixed_rank | momentum63 | semantic_context_h21_a1000 | 0.3 |  | -0.0421688 |
| momentum63__semantic_direct_h21_a1000__news5 | 2020 | fixed_rank | momentum63 | semantic_direct_h21_a1000 | 0.05 |  | 0.0900607 |
| momentum63__semantic_direct_h21_a1000__news5 | 2021 | fixed_rank | momentum63 | semantic_direct_h21_a1000 | 0.05 |  | 0.0213506 |
| momentum63__semantic_direct_h21_a1000__news5 | 2022 | fixed_rank | momentum63 | semantic_direct_h21_a1000 | 0.05 |  | -0.00261015 |
| momentum63__semantic_direct_h21_a1000__news5 | 2023 | fixed_rank | momentum63 | semantic_direct_h21_a1000 | 0.05 |  | -0.0349803 |
| momentum63__semantic_direct_h21_a1000__news15 | 2020 | fixed_rank | momentum63 | semantic_direct_h21_a1000 | 0.15 |  | 0.0970002 |
| momentum63__semantic_direct_h21_a1000__news15 | 2021 | fixed_rank | momentum63 | semantic_direct_h21_a1000 | 0.15 |  | 0.0172114 |
| momentum63__semantic_direct_h21_a1000__news15 | 2022 | fixed_rank | momentum63 | semantic_direct_h21_a1000 | 0.15 |  | -0.00892025 |
| momentum63__semantic_direct_h21_a1000__news15 | 2023 | fixed_rank | momentum63 | semantic_direct_h21_a1000 | 0.15 |  | -0.0316901 |
| momentum63__semantic_direct_h21_a1000__news30 | 2020 | fixed_rank | momentum63 | semantic_direct_h21_a1000 | 0.3 |  | 0.108833 |
| momentum63__semantic_direct_h21_a1000__news30 | 2021 | fixed_rank | momentum63 | semantic_direct_h21_a1000 | 0.3 |  | 0.0103551 |
| momentum63__semantic_direct_h21_a1000__news30 | 2022 | fixed_rank | momentum63 | semantic_direct_h21_a1000 | 0.3 |  | -0.0199961 |
| momentum63__semantic_direct_h21_a1000__news30 | 2023 | fixed_rank | momentum63 | semantic_direct_h21_a1000 | 0.3 |  | -0.0237041 |
| momentum63__sentiment_context_h21_a100__news5 | 2020 | fixed_rank | momentum63 | sentiment_context_h21_a100 | 0.05 |  | 0.0874181 |
| momentum63__sentiment_context_h21_a100__news5 | 2021 | fixed_rank | momentum63 | sentiment_context_h21_a100 | 0.05 |  | 0.0219978 |
| momentum63__sentiment_context_h21_a100__news5 | 2022 | fixed_rank | momentum63 | sentiment_context_h21_a100 | 0.05 |  | -0.00099812 |
| momentum63__sentiment_context_h21_a100__news5 | 2023 | fixed_rank | momentum63 | sentiment_context_h21_a100 | 0.05 |  | -0.035455 |
| momentum63__sentiment_context_h21_a100__news15 | 2020 | fixed_rank | momentum63 | sentiment_context_h21_a100 | 0.15 |  | 0.0817778 |
| momentum63__sentiment_context_h21_a100__news15 | 2021 | fixed_rank | momentum63 | sentiment_context_h21_a100 | 0.15 |  | 0.0193468 |
| momentum63__sentiment_context_h21_a100__news15 | 2022 | fixed_rank | momentum63 | sentiment_context_h21_a100 | 0.15 |  | -0.00157602 |
| momentum63__sentiment_context_h21_a100__news15 | 2023 | fixed_rank | momentum63 | sentiment_context_h21_a100 | 0.15 |  | -0.0310621 |
| momentum63__sentiment_context_h21_a100__news30 | 2020 | fixed_rank | momentum63 | sentiment_context_h21_a100 | 0.3 |  | 0.0676384 |
| momentum63__sentiment_context_h21_a100__news30 | 2021 | fixed_rank | momentum63 | sentiment_context_h21_a100 | 0.3 |  | 0.0136827 |
| momentum63__sentiment_context_h21_a100__news30 | 2022 | fixed_rank | momentum63 | sentiment_context_h21_a100 | 0.3 |  | -0.00243661 |
| momentum63__sentiment_context_h21_a100__news30 | 2023 | fixed_rank | momentum63 | sentiment_context_h21_a100 | 0.3 |  | -0.0199568 |
| momentum63__tfidf_direct_h21__news5 | 2020 | fixed_rank | momentum63 | tfidf_direct_h21 | 0.05 |  | 0.0910695 |
| momentum63__tfidf_direct_h21__news5 | 2021 | fixed_rank | momentum63 | tfidf_direct_h21 | 0.05 |  | 0.0221321 |
| momentum63__tfidf_direct_h21__news5 | 2022 | fixed_rank | momentum63 | tfidf_direct_h21 | 0.05 |  | -0.00219256 |
| momentum63__tfidf_direct_h21__news5 | 2023 | fixed_rank | momentum63 | tfidf_direct_h21 | 0.05 |  | -0.0357846 |
| momentum63__tfidf_direct_h21__news15 | 2020 | fixed_rank | momentum63 | tfidf_direct_h21 | 0.15 |  | 0.100516 |
| momentum63__tfidf_direct_h21__news15 | 2021 | fixed_rank | momentum63 | tfidf_direct_h21 | 0.15 |  | 0.0209585 |
| momentum63__tfidf_direct_h21__news15 | 2022 | fixed_rank | momentum63 | tfidf_direct_h21 | 0.15 |  | -0.012162 |
| momentum63__tfidf_direct_h21__news15 | 2023 | fixed_rank | momentum63 | tfidf_direct_h21 | 0.15 |  | -0.035837 |
| momentum63__tfidf_direct_h21__news30 | 2020 | fixed_rank | momentum63 | tfidf_direct_h21 | 0.3 |  | 0.119399 |
| momentum63__tfidf_direct_h21__news30 | 2021 | fixed_rank | momentum63 | tfidf_direct_h21 | 0.3 |  | 0.0181025 |
| momentum63__tfidf_direct_h21__news30 | 2022 | fixed_rank | momentum63 | tfidf_direct_h21 | 0.3 |  | -0.0310753 |
| momentum63__tfidf_direct_h21__news30 | 2023 | fixed_rank | momentum63 | tfidf_direct_h21 | 0.3 |  | -0.0342794 |
| momentum63__learned_gate | 2020 | learned_weight | momentum63 | semantic_context_h21_a1000 |  |  | 0.0952527 |
| momentum63__learned_gate | 2021 | learned_weight | momentum63 | semantic_context_h21_a1000 |  |  | 0.0195171 |
| momentum63__learned_gate | 2022 | learned_weight | momentum63 | semantic_context_h21_a1000 |  |  | -0.0300528 |
| momentum63__learned_gate | 2023 | learned_weight | momentum63 | semantic_context_h21_a1000 |  |  | -0.0421688 |
| momentum63__semantic_residual25 | 2020 | residual | momentum63 | semantic_context |  | 0.25 | 0.0881874 |
| momentum63__semantic_residual25 | 2021 | residual | momentum63 | semantic_context |  | 0.25 | 0.0224699 |
| momentum63__semantic_residual25 | 2022 | residual | momentum63 | semantic_context |  | 0.25 | 0.00146939 |
| momentum63__semantic_residual25 | 2023 | residual | momentum63 | semantic_context |  | 0.25 | -0.0378104 |
| momentum63__semantic_residual50 | 2020 | residual | momentum63 | semantic_context |  | 0.5 | 0.0881874 |
| momentum63__semantic_residual50 | 2021 | residual | momentum63 | semantic_context |  | 0.5 | 0.0216022 |
| momentum63__semantic_residual50 | 2022 | residual | momentum63 | semantic_context |  | 0.5 | 0.00381732 |
| momentum63__semantic_residual50 | 2023 | residual | momentum63 | semantic_context |  | 0.5 | -0.0412179 |
| momentum126__rolling_news_context21__news5 | 2020 | fixed_rank | momentum126 | rolling_news_context21 | 0.05 |  | 0.11037 |
| momentum126__rolling_news_context21__news5 | 2021 | fixed_rank | momentum126 | rolling_news_context21 | 0.05 |  | -0.0758452 |
| momentum126__rolling_news_context21__news5 | 2022 | fixed_rank | momentum126 | rolling_news_context21 | 0.05 |  | 0.0544212 |
| momentum126__rolling_news_context21__news5 | 2023 | fixed_rank | momentum126 | rolling_news_context21 | 0.05 |  | 0.0243239 |
| momentum126__rolling_news_context21__news15 | 2020 | fixed_rank | momentum126 | rolling_news_context21 | 0.15 |  | 0.110165 |
| momentum126__rolling_news_context21__news15 | 2021 | fixed_rank | momentum126 | rolling_news_context21 | 0.15 |  | -0.077329 |
| momentum126__rolling_news_context21__news15 | 2022 | fixed_rank | momentum126 | rolling_news_context21 | 0.15 |  | 0.0507319 |
| momentum126__rolling_news_context21__news15 | 2023 | fixed_rank | momentum126 | rolling_news_context21 | 0.15 |  | 0.0228527 |
| momentum126__rolling_news_context21__news30 | 2020 | fixed_rank | momentum126 | rolling_news_context21 | 0.3 |  | 0.107211 |
| momentum126__rolling_news_context21__news30 | 2021 | fixed_rank | momentum126 | rolling_news_context21 | 0.3 |  | -0.0734748 |
| momentum126__rolling_news_context21__news30 | 2022 | fixed_rank | momentum126 | rolling_news_context21 | 0.3 |  | 0.0423904 |
| momentum126__rolling_news_context21__news30 | 2023 | fixed_rank | momentum126 | rolling_news_context21 | 0.3 |  | 0.0213904 |
| momentum126__rolling_news_direct21__news5 | 2020 | fixed_rank | momentum126 | rolling_news_direct21 | 0.05 |  | 0.110769 |
| momentum126__rolling_news_direct21__news5 | 2021 | fixed_rank | momentum126 | rolling_news_direct21 | 0.05 |  | -0.0754731 |
| momentum126__rolling_news_direct21__news5 | 2022 | fixed_rank | momentum126 | rolling_news_direct21 | 0.05 |  | 0.0553382 |
| momentum126__rolling_news_direct21__news5 | 2023 | fixed_rank | momentum126 | rolling_news_direct21 | 0.05 |  | 0.0250826 |
| momentum126__rolling_news_direct21__news15 | 2020 | fixed_rank | momentum126 | rolling_news_direct21 | 0.15 |  | 0.112902 |
| momentum126__rolling_news_direct21__news15 | 2021 | fixed_rank | momentum126 | rolling_news_direct21 | 0.15 |  | -0.0787769 |
| momentum126__rolling_news_direct21__news15 | 2022 | fixed_rank | momentum126 | rolling_news_direct21 | 0.15 |  | 0.0539059 |
| momentum126__rolling_news_direct21__news15 | 2023 | fixed_rank | momentum126 | rolling_news_direct21 | 0.15 |  | 0.0229639 |
| momentum126__rolling_news_direct21__news30 | 2020 | fixed_rank | momentum126 | rolling_news_direct21 | 0.3 |  | 0.113992 |
| momentum126__rolling_news_direct21__news30 | 2021 | fixed_rank | momentum126 | rolling_news_direct21 | 0.3 |  | -0.0809748 |
| momentum126__rolling_news_direct21__news30 | 2022 | fixed_rank | momentum126 | rolling_news_direct21 | 0.3 |  | 0.0476989 |
| momentum126__rolling_news_direct21__news30 | 2023 | fixed_rank | momentum126 | rolling_news_direct21 | 0.3 |  | 0.0221414 |
| momentum126__semantic_context_h21_a1000__news5 | 2020 | fixed_rank | momentum126 | semantic_context_h21_a1000 | 0.05 |  | 0.111866 |
| momentum126__semantic_context_h21_a1000__news5 | 2021 | fixed_rank | momentum126 | semantic_context_h21_a1000 | 0.05 |  | -0.0754336 |
| momentum126__semantic_context_h21_a1000__news5 | 2022 | fixed_rank | momentum126 | semantic_context_h21_a1000 | 0.05 |  | 0.0529743 |
| momentum126__semantic_context_h21_a1000__news5 | 2023 | fixed_rank | momentum126 | semantic_context_h21_a1000 | 0.05 |  | 0.0251707 |
| momentum126__semantic_context_h21_a1000__news15 | 2020 | fixed_rank | momentum126 | semantic_context_h21_a1000 | 0.15 |  | 0.117857 |
| momentum126__semantic_context_h21_a1000__news15 | 2021 | fixed_rank | momentum126 | semantic_context_h21_a1000 | 0.15 |  | -0.0753978 |
| momentum126__semantic_context_h21_a1000__news15 | 2022 | fixed_rank | momentum126 | semantic_context_h21_a1000 | 0.15 |  | 0.0383408 |
| momentum126__semantic_context_h21_a1000__news15 | 2023 | fixed_rank | momentum126 | semantic_context_h21_a1000 | 0.15 |  | 0.0278295 |
| momentum126__semantic_context_h21_a1000__news30 | 2020 | fixed_rank | momentum126 | semantic_context_h21_a1000 | 0.3 |  | 0.129278 |
| momentum126__semantic_context_h21_a1000__news30 | 2021 | fixed_rank | momentum126 | semantic_context_h21_a1000 | 0.3 |  | -0.0713388 |
| momentum126__semantic_context_h21_a1000__news30 | 2022 | fixed_rank | momentum126 | semantic_context_h21_a1000 | 0.3 |  | 0.0147853 |
| momentum126__semantic_context_h21_a1000__news30 | 2023 | fixed_rank | momentum126 | semantic_context_h21_a1000 | 0.3 |  | 0.0274968 |
| momentum126__semantic_direct_h21_a1000__news5 | 2020 | fixed_rank | momentum126 | semantic_direct_h21_a1000 | 0.05 |  | 0.111079 |
| momentum126__semantic_direct_h21_a1000__news5 | 2021 | fixed_rank | momentum126 | semantic_direct_h21_a1000 | 0.05 |  | -0.0759884 |
| momentum126__semantic_direct_h21_a1000__news5 | 2022 | fixed_rank | momentum126 | semantic_direct_h21_a1000 | 0.05 |  | 0.0540492 |
| momentum126__semantic_direct_h21_a1000__news5 | 2023 | fixed_rank | momentum126 | semantic_direct_h21_a1000 | 0.05 |  | 0.0259293 |
| momentum126__semantic_direct_h21_a1000__news15 | 2020 | fixed_rank | momentum126 | semantic_direct_h21_a1000 | 0.15 |  | 0.116115 |
| momentum126__semantic_direct_h21_a1000__news15 | 2021 | fixed_rank | momentum126 | semantic_direct_h21_a1000 | 0.15 |  | -0.0777237 |
| momentum126__semantic_direct_h21_a1000__news15 | 2022 | fixed_rank | momentum126 | semantic_direct_h21_a1000 | 0.15 |  | 0.0445744 |
| momentum126__semantic_direct_h21_a1000__news15 | 2023 | fixed_rank | momentum126 | semantic_direct_h21_a1000 | 0.15 |  | 0.0313966 |
| momentum126__semantic_direct_h21_a1000__news30 | 2020 | fixed_rank | momentum126 | semantic_direct_h21_a1000 | 0.3 |  | 0.120813 |
| momentum126__semantic_direct_h21_a1000__news30 | 2021 | fixed_rank | momentum126 | semantic_direct_h21_a1000 | 0.3 |  | -0.0778711 |
| momentum126__semantic_direct_h21_a1000__news30 | 2022 | fixed_rank | momentum126 | semantic_direct_h21_a1000 | 0.3 |  | 0.0262023 |
| momentum126__semantic_direct_h21_a1000__news30 | 2023 | fixed_rank | momentum126 | semantic_direct_h21_a1000 | 0.3 |  | 0.0373839 |
| momentum126__sentiment_context_h21_a100__news5 | 2020 | fixed_rank | momentum126 | sentiment_context_h21_a100 | 0.05 |  | 0.107443 |
| momentum126__sentiment_context_h21_a100__news5 | 2021 | fixed_rank | momentum126 | sentiment_context_h21_a100 | 0.05 |  | -0.0758005 |
| momentum126__sentiment_context_h21_a100__news5 | 2022 | fixed_rank | momentum126 | sentiment_context_h21_a100 | 0.05 |  | 0.054695 |
| momentum126__sentiment_context_h21_a100__news5 | 2023 | fixed_rank | momentum126 | sentiment_context_h21_a100 | 0.05 |  | 0.0260283 |
| momentum126__sentiment_context_h21_a100__news15 | 2020 | fixed_rank | momentum126 | sentiment_context_h21_a100 | 0.15 |  | 0.0985689 |
| momentum126__sentiment_context_h21_a100__news15 | 2021 | fixed_rank | momentum126 | sentiment_context_h21_a100 | 0.15 |  | -0.0772045 |
| momentum126__sentiment_context_h21_a100__news15 | 2022 | fixed_rank | momentum126 | sentiment_context_h21_a100 | 0.15 |  | 0.0513891 |
| momentum126__sentiment_context_h21_a100__news15 | 2023 | fixed_rank | momentum126 | sentiment_context_h21_a100 | 0.15 |  | 0.0305551 |
| momentum126__sentiment_context_h21_a100__news30 | 2020 | fixed_rank | momentum126 | sentiment_context_h21_a100 | 0.3 |  | 0.0812278 |
| momentum126__sentiment_context_h21_a100__news30 | 2021 | fixed_rank | momentum126 | sentiment_context_h21_a100 | 0.3 |  | -0.0779634 |
| momentum126__sentiment_context_h21_a100__news30 | 2022 | fixed_rank | momentum126 | sentiment_context_h21_a100 | 0.3 |  | 0.0431422 |
| momentum126__sentiment_context_h21_a100__news30 | 2023 | fixed_rank | momentum126 | sentiment_context_h21_a100 | 0.3 |  | 0.0424691 |
| momentum126__tfidf_direct_h21__news5 | 2020 | fixed_rank | momentum126 | tfidf_direct_h21 | 0.05 |  | 0.112387 |
| momentum126__tfidf_direct_h21__news5 | 2021 | fixed_rank | momentum126 | tfidf_direct_h21 | 0.05 |  | -0.0756935 |
| momentum126__tfidf_direct_h21__news5 | 2022 | fixed_rank | momentum126 | tfidf_direct_h21 | 0.05 |  | 0.0532212 |
| momentum126__tfidf_direct_h21__news5 | 2023 | fixed_rank | momentum126 | tfidf_direct_h21 | 0.05 |  | 0.0255626 |
| momentum126__tfidf_direct_h21__news15 | 2020 | fixed_rank | momentum126 | tfidf_direct_h21 | 0.15 |  | 0.120322 |
| momentum126__tfidf_direct_h21__news15 | 2021 | fixed_rank | momentum126 | tfidf_direct_h21 | 0.15 |  | -0.0740731 |
| momentum126__tfidf_direct_h21__news15 | 2022 | fixed_rank | momentum126 | tfidf_direct_h21 | 0.15 |  | 0.0401439 |
| momentum126__tfidf_direct_h21__news15 | 2023 | fixed_rank | momentum126 | tfidf_direct_h21 | 0.15 |  | 0.0287122 |
| momentum126__tfidf_direct_h21__news30 | 2020 | fixed_rank | momentum126 | tfidf_direct_h21 | 0.3 |  | 0.13156 |
| momentum126__tfidf_direct_h21__news30 | 2021 | fixed_rank | momentum126 | tfidf_direct_h21 | 0.3 |  | -0.0692263 |
| momentum126__tfidf_direct_h21__news30 | 2022 | fixed_rank | momentum126 | tfidf_direct_h21 | 0.3 |  | 0.0148179 |
| momentum126__tfidf_direct_h21__news30 | 2023 | fixed_rank | momentum126 | tfidf_direct_h21 | 0.3 |  | 0.031154 |
| momentum126__learned_gate | 2020 | learned_weight | momentum126 | semantic_context_h21_a1000 |  |  | 0.114969 |
| momentum126__learned_gate | 2021 | learned_weight | momentum126 | semantic_context_h21_a1000 |  |  | -0.0713388 |
| momentum126__learned_gate | 2022 | learned_weight | momentum126 | semantic_context_h21_a1000 |  |  | 0.0147853 |
| momentum126__learned_gate | 2023 | learned_weight | momentum126 | semantic_context_h21_a1000 |  |  | 0.0274968 |
| momentum126__semantic_residual25 | 2020 | residual | momentum126 | semantic_context |  | 0.25 | 0.11004 |
| momentum126__semantic_residual25 | 2021 | residual | momentum126 | semantic_context |  | 0.25 | -0.0745855 |
| momentum126__semantic_residual25 | 2022 | residual | momentum126 | semantic_context |  | 0.25 | 0.0571804 |
| momentum126__semantic_residual25 | 2023 | residual | momentum126 | semantic_context |  | 0.25 | 0.0260669 |
| momentum126__semantic_residual50 | 2020 | residual | momentum126 | semantic_context |  | 0.5 | 0.11004 |
| momentum126__semantic_residual50 | 2021 | residual | momentum126 | semantic_context |  | 0.5 | -0.071728 |
| momentum126__semantic_residual50 | 2022 | residual | momentum126 | semantic_context |  | 0.5 | 0.0565566 |
| momentum126__semantic_residual50 | 2023 | residual | momentum126 | semantic_context |  | 0.5 | 0.0233199 |
| rolling_price_rank21__rolling_news_context21__news5 | 2020 | fixed_rank | rolling_price_rank21 | rolling_news_context21 | 0.05 |  | -0.0556077 |
| rolling_price_rank21__rolling_news_context21__news5 | 2021 | fixed_rank | rolling_price_rank21 | rolling_news_context21 | 0.05 |  | 0.0551972 |
| rolling_price_rank21__rolling_news_context21__news5 | 2022 | fixed_rank | rolling_price_rank21 | rolling_news_context21 | 0.05 |  | -0.040266 |
| rolling_price_rank21__rolling_news_context21__news5 | 2023 | fixed_rank | rolling_price_rank21 | rolling_news_context21 | 0.05 |  | -0.0551906 |
| rolling_price_rank21__rolling_news_context21__news15 | 2020 | fixed_rank | rolling_price_rank21 | rolling_news_context21 | 0.15 |  | -0.0469098 |
| rolling_price_rank21__rolling_news_context21__news15 | 2021 | fixed_rank | rolling_price_rank21 | rolling_news_context21 | 0.15 |  | 0.0555163 |
| rolling_price_rank21__rolling_news_context21__news15 | 2022 | fixed_rank | rolling_price_rank21 | rolling_news_context21 | 0.15 |  | -0.0396491 |
| rolling_price_rank21__rolling_news_context21__news15 | 2023 | fixed_rank | rolling_price_rank21 | rolling_news_context21 | 0.15 |  | -0.0566299 |
| rolling_price_rank21__rolling_news_context21__news30 | 2020 | fixed_rank | rolling_price_rank21 | rolling_news_context21 | 0.3 |  | -0.0326724 |
| rolling_price_rank21__rolling_news_context21__news30 | 2021 | fixed_rank | rolling_price_rank21 | rolling_news_context21 | 0.3 |  | 0.0490427 |
| rolling_price_rank21__rolling_news_context21__news30 | 2022 | fixed_rank | rolling_price_rank21 | rolling_news_context21 | 0.3 |  | -0.0386367 |
| rolling_price_rank21__rolling_news_context21__news30 | 2023 | fixed_rank | rolling_price_rank21 | rolling_news_context21 | 0.3 |  | -0.0600664 |
| rolling_price_rank21__rolling_news_direct21__news5 | 2020 | fixed_rank | rolling_price_rank21 | rolling_news_direct21 | 0.05 |  | -0.0560493 |
| rolling_price_rank21__rolling_news_direct21__news5 | 2021 | fixed_rank | rolling_price_rank21 | rolling_news_direct21 | 0.05 |  | 0.0549087 |
| rolling_price_rank21__rolling_news_direct21__news5 | 2022 | fixed_rank | rolling_price_rank21 | rolling_news_direct21 | 0.05 |  | -0.0402012 |
| rolling_price_rank21__rolling_news_direct21__news5 | 2023 | fixed_rank | rolling_price_rank21 | rolling_news_direct21 | 0.05 |  | -0.0550819 |
| rolling_price_rank21__rolling_news_direct21__news15 | 2020 | fixed_rank | rolling_price_rank21 | rolling_news_direct21 | 0.15 |  | -0.0470712 |
| rolling_price_rank21__rolling_news_direct21__news15 | 2021 | fixed_rank | rolling_price_rank21 | rolling_news_direct21 | 0.15 |  | 0.0529622 |
| rolling_price_rank21__rolling_news_direct21__news15 | 2022 | fixed_rank | rolling_price_rank21 | rolling_news_direct21 | 0.15 |  | -0.0383402 |
| rolling_price_rank21__rolling_news_direct21__news15 | 2023 | fixed_rank | rolling_price_rank21 | rolling_news_direct21 | 0.15 |  | -0.0556252 |
| rolling_price_rank21__rolling_news_direct21__news30 | 2020 | fixed_rank | rolling_price_rank21 | rolling_news_direct21 | 0.3 |  | -0.0326215 |
| rolling_price_rank21__rolling_news_direct21__news30 | 2021 | fixed_rank | rolling_price_rank21 | rolling_news_direct21 | 0.3 |  | 0.0451835 |
| rolling_price_rank21__rolling_news_direct21__news30 | 2022 | fixed_rank | rolling_price_rank21 | rolling_news_direct21 | 0.3 |  | -0.0369253 |
| rolling_price_rank21__rolling_news_direct21__news30 | 2023 | fixed_rank | rolling_price_rank21 | rolling_news_direct21 | 0.3 |  | -0.0551489 |
| rolling_price_rank21__semantic_context_h21_a1000__news5 | 2020 | fixed_rank | rolling_price_rank21 | semantic_context_h21_a1000 | 0.05 |  | -0.0542065 |
| rolling_price_rank21__semantic_context_h21_a1000__news5 | 2021 | fixed_rank | rolling_price_rank21 | semantic_context_h21_a1000 | 0.05 |  | 0.0562128 |
| rolling_price_rank21__semantic_context_h21_a1000__news5 | 2022 | fixed_rank | rolling_price_rank21 | semantic_context_h21_a1000 | 0.05 |  | -0.0438474 |
| rolling_price_rank21__semantic_context_h21_a1000__news5 | 2023 | fixed_rank | rolling_price_rank21 | semantic_context_h21_a1000 | 0.05 |  | -0.0551281 |
| rolling_price_rank21__semantic_context_h21_a1000__news15 | 2020 | fixed_rank | rolling_price_rank21 | semantic_context_h21_a1000 | 0.15 |  | -0.0397565 |
| rolling_price_rank21__semantic_context_h21_a1000__news15 | 2021 | fixed_rank | rolling_price_rank21 | semantic_context_h21_a1000 | 0.15 |  | 0.0579471 |
| rolling_price_rank21__semantic_context_h21_a1000__news15 | 2022 | fixed_rank | rolling_price_rank21 | semantic_context_h21_a1000 | 0.15 |  | -0.0530043 |
| rolling_price_rank21__semantic_context_h21_a1000__news15 | 2023 | fixed_rank | rolling_price_rank21 | semantic_context_h21_a1000 | 0.15 |  | -0.0571902 |
| rolling_price_rank21__semantic_context_h21_a1000__news30 | 2020 | fixed_rank | rolling_price_rank21 | semantic_context_h21_a1000 | 0.3 |  | -0.0134218 |
| rolling_price_rank21__semantic_context_h21_a1000__news30 | 2021 | fixed_rank | rolling_price_rank21 | semantic_context_h21_a1000 | 0.3 |  | 0.0585811 |
| rolling_price_rank21__semantic_context_h21_a1000__news30 | 2022 | fixed_rank | rolling_price_rank21 | semantic_context_h21_a1000 | 0.3 |  | -0.0704788 |
| rolling_price_rank21__semantic_context_h21_a1000__news30 | 2023 | fixed_rank | rolling_price_rank21 | semantic_context_h21_a1000 | 0.3 |  | -0.0581021 |
| rolling_price_rank21__semantic_direct_h21_a1000__news5 | 2020 | fixed_rank | rolling_price_rank21 | semantic_direct_h21_a1000 | 0.05 |  | -0.0557538 |
| rolling_price_rank21__semantic_direct_h21_a1000__news5 | 2021 | fixed_rank | rolling_price_rank21 | semantic_direct_h21_a1000 | 0.05 |  | 0.0557033 |
| rolling_price_rank21__semantic_direct_h21_a1000__news5 | 2022 | fixed_rank | rolling_price_rank21 | semantic_direct_h21_a1000 | 0.05 |  | -0.0433083 |
| rolling_price_rank21__semantic_direct_h21_a1000__news5 | 2023 | fixed_rank | rolling_price_rank21 | semantic_direct_h21_a1000 | 0.05 |  | -0.0542619 |
| rolling_price_rank21__semantic_direct_h21_a1000__news15 | 2020 | fixed_rank | rolling_price_rank21 | semantic_direct_h21_a1000 | 0.15 |  | -0.0451122 |
| rolling_price_rank21__semantic_direct_h21_a1000__news15 | 2021 | fixed_rank | rolling_price_rank21 | semantic_direct_h21_a1000 | 0.15 |  | 0.0554377 |
| rolling_price_rank21__semantic_direct_h21_a1000__news15 | 2022 | fixed_rank | rolling_price_rank21 | semantic_direct_h21_a1000 | 0.15 |  | -0.050934 |
| rolling_price_rank21__semantic_direct_h21_a1000__news15 | 2023 | fixed_rank | rolling_price_rank21 | semantic_direct_h21_a1000 | 0.15 |  | -0.0500161 |
| rolling_price_rank21__semantic_direct_h21_a1000__news30 | 2020 | fixed_rank | rolling_price_rank21 | semantic_direct_h21_a1000 | 0.3 |  | -0.0285654 |
| rolling_price_rank21__semantic_direct_h21_a1000__news30 | 2021 | fixed_rank | rolling_price_rank21 | semantic_direct_h21_a1000 | 0.3 |  | 0.0506339 |
| rolling_price_rank21__semantic_direct_h21_a1000__news30 | 2022 | fixed_rank | rolling_price_rank21 | semantic_direct_h21_a1000 | 0.3 |  | -0.0650575 |
| rolling_price_rank21__semantic_direct_h21_a1000__news30 | 2023 | fixed_rank | rolling_price_rank21 | semantic_direct_h21_a1000 | 0.3 |  | -0.0430487 |
| rolling_price_rank21__sentiment_context_h21_a100__news5 | 2020 | fixed_rank | rolling_price_rank21 | sentiment_context_h21_a100 | 0.05 |  | -0.0602068 |
| rolling_price_rank21__sentiment_context_h21_a100__news5 | 2021 | fixed_rank | rolling_price_rank21 | sentiment_context_h21_a100 | 0.05 |  | 0.0554351 |
| rolling_price_rank21__sentiment_context_h21_a100__news5 | 2022 | fixed_rank | rolling_price_rank21 | sentiment_context_h21_a100 | 0.05 |  | -0.04099 |
| rolling_price_rank21__sentiment_context_h21_a100__news5 | 2023 | fixed_rank | rolling_price_rank21 | sentiment_context_h21_a100 | 0.05 |  | -0.0533436 |
| rolling_price_rank21__sentiment_context_h21_a100__news15 | 2020 | fixed_rank | rolling_price_rank21 | sentiment_context_h21_a100 | 0.15 |  | -0.0657791 |
| rolling_price_rank21__sentiment_context_h21_a100__news15 | 2021 | fixed_rank | rolling_price_rank21 | sentiment_context_h21_a100 | 0.15 |  | 0.0538313 |
| rolling_price_rank21__sentiment_context_h21_a100__news15 | 2022 | fixed_rank | rolling_price_rank21 | sentiment_context_h21_a100 | 0.15 |  | -0.0409288 |
| rolling_price_rank21__sentiment_context_h21_a100__news15 | 2023 | fixed_rank | rolling_price_rank21 | sentiment_context_h21_a100 | 0.15 |  | -0.0494597 |
| rolling_price_rank21__sentiment_context_h21_a100__news30 | 2020 | fixed_rank | rolling_price_rank21 | sentiment_context_h21_a100 | 0.3 |  | -0.0726601 |
| rolling_price_rank21__sentiment_context_h21_a100__news30 | 2021 | fixed_rank | rolling_price_rank21 | sentiment_context_h21_a100 | 0.3 |  | 0.0501274 |
| rolling_price_rank21__sentiment_context_h21_a100__news30 | 2022 | fixed_rank | rolling_price_rank21 | sentiment_context_h21_a100 | 0.3 |  | -0.0416397 |
| rolling_price_rank21__sentiment_context_h21_a100__news30 | 2023 | fixed_rank | rolling_price_rank21 | sentiment_context_h21_a100 | 0.3 |  | -0.0370859 |
| rolling_price_rank21__tfidf_direct_h21__news5 | 2020 | fixed_rank | rolling_price_rank21 | tfidf_direct_h21 | 0.05 |  | -0.0545884 |
| rolling_price_rank21__tfidf_direct_h21__news5 | 2021 | fixed_rank | rolling_price_rank21 | tfidf_direct_h21 | 0.05 |  | 0.0561849 |
| rolling_price_rank21__tfidf_direct_h21__news5 | 2022 | fixed_rank | rolling_price_rank21 | tfidf_direct_h21 | 0.05 |  | -0.044477 |
| rolling_price_rank21__tfidf_direct_h21__news5 | 2023 | fixed_rank | rolling_price_rank21 | tfidf_direct_h21 | 0.05 |  | -0.0546058 |
| rolling_price_rank21__tfidf_direct_h21__news15 | 2020 | fixed_rank | rolling_price_rank21 | tfidf_direct_h21 | 0.15 |  | -0.0399279 |
| rolling_price_rank21__tfidf_direct_h21__news15 | 2021 | fixed_rank | rolling_price_rank21 | tfidf_direct_h21 | 0.15 |  | 0.0584126 |
| rolling_price_rank21__tfidf_direct_h21__news15 | 2022 | fixed_rank | rolling_price_rank21 | tfidf_direct_h21 | 0.15 |  | -0.0553536 |
| rolling_price_rank21__tfidf_direct_h21__news15 | 2023 | fixed_rank | rolling_price_rank21 | tfidf_direct_h21 | 0.15 |  | -0.0547006 |
| rolling_price_rank21__tfidf_direct_h21__news30 | 2020 | fixed_rank | rolling_price_rank21 | tfidf_direct_h21 | 0.3 |  | -0.0154229 |
| rolling_price_rank21__tfidf_direct_h21__news30 | 2021 | fixed_rank | rolling_price_rank21 | tfidf_direct_h21 | 0.3 |  | 0.0597473 |
| rolling_price_rank21__tfidf_direct_h21__news30 | 2022 | fixed_rank | rolling_price_rank21 | tfidf_direct_h21 | 0.3 |  | -0.0752223 |
| rolling_price_rank21__tfidf_direct_h21__news30 | 2023 | fixed_rank | rolling_price_rank21 | tfidf_direct_h21 | 0.3 |  | -0.0550279 |
| rolling_price_rank21__learned_gate | 2020 | learned_weight | rolling_price_rank21 | semantic_context_h21_a1000 |  |  | -0.0472927 |
| rolling_price_rank21__learned_gate | 2021 | learned_weight | rolling_price_rank21 | semantic_context_h21_a1000 |  |  | 0.0585811 |
| rolling_price_rank21__learned_gate | 2022 | learned_weight | rolling_price_rank21 | semantic_context_h21_a1000 |  |  | -0.0704788 |
| rolling_price_rank21__learned_gate | 2023 | learned_weight | rolling_price_rank21 | semantic_context_h21_a1000 |  |  | -0.0581021 |
| rolling_price_rank21__semantic_residual25 | 2020 | residual | rolling_price_rank21 | semantic_context |  | 0.25 | -0.0585406 |
| rolling_price_rank21__semantic_residual25 | 2021 | residual | rolling_price_rank21 | semantic_context |  | 0.25 | 0.0571228 |
| rolling_price_rank21__semantic_residual25 | 2022 | residual | rolling_price_rank21 | semantic_context |  | 0.25 | -0.0410217 |
| rolling_price_rank21__semantic_residual25 | 2023 | residual | rolling_price_rank21 | semantic_context |  | 0.25 | -0.0569557 |
| rolling_price_rank21__semantic_residual50 | 2020 | residual | rolling_price_rank21 | semantic_context |  | 0.5 | -0.0585406 |
| rolling_price_rank21__semantic_residual50 | 2021 | residual | rolling_price_rank21 | semantic_context |  | 0.5 | 0.0593288 |
| rolling_price_rank21__semantic_residual50 | 2022 | residual | rolling_price_rank21 | semantic_context |  | 0.5 | -0.0458529 |
| rolling_price_rank21__semantic_residual50 | 2023 | residual | rolling_price_rank21 | semantic_context |  | 0.5 | -0.0613051 |
| learned_ensemble21__rolling_news_context21__news5 | 2020 | fixed_rank | learned_ensemble21 | rolling_news_context21 | 0.05 |  | 0.0874097 |
| learned_ensemble21__rolling_news_context21__news5 | 2021 | fixed_rank | learned_ensemble21 | rolling_news_context21 | 0.05 |  | 0.0552824 |
| learned_ensemble21__rolling_news_context21__news5 | 2022 | fixed_rank | learned_ensemble21 | rolling_news_context21 | 0.05 |  | -0.191351 |
| learned_ensemble21__rolling_news_context21__news5 | 2023 | fixed_rank | learned_ensemble21 | rolling_news_context21 | 0.05 |  | 0.0454678 |
| learned_ensemble21__rolling_news_context21__news15 | 2020 | fixed_rank | learned_ensemble21 | rolling_news_context21 | 0.15 |  | 0.094457 |
| learned_ensemble21__rolling_news_context21__news15 | 2021 | fixed_rank | learned_ensemble21 | rolling_news_context21 | 0.15 |  | 0.0492542 |
| learned_ensemble21__rolling_news_context21__news15 | 2022 | fixed_rank | learned_ensemble21 | rolling_news_context21 | 0.15 |  | -0.195257 |
| learned_ensemble21__rolling_news_context21__news15 | 2023 | fixed_rank | learned_ensemble21 | rolling_news_context21 | 0.15 |  | 0.0451368 |
| learned_ensemble21__rolling_news_context21__news30 | 2020 | fixed_rank | learned_ensemble21 | rolling_news_context21 | 0.3 |  | 0.1029 |
| learned_ensemble21__rolling_news_context21__news30 | 2021 | fixed_rank | learned_ensemble21 | rolling_news_context21 | 0.3 |  | 0.0363088 |
| learned_ensemble21__rolling_news_context21__news30 | 2022 | fixed_rank | learned_ensemble21 | rolling_news_context21 | 0.3 |  | -0.197278 |
| learned_ensemble21__rolling_news_context21__news30 | 2023 | fixed_rank | learned_ensemble21 | rolling_news_context21 | 0.3 |  | 0.0385342 |
| learned_ensemble21__rolling_news_direct21__news5 | 2020 | fixed_rank | learned_ensemble21 | rolling_news_direct21 | 0.05 |  | 0.0887624 |
| learned_ensemble21__rolling_news_direct21__news5 | 2021 | fixed_rank | learned_ensemble21 | rolling_news_direct21 | 0.05 |  | 0.0547127 |
| learned_ensemble21__rolling_news_direct21__news5 | 2022 | fixed_rank | learned_ensemble21 | rolling_news_direct21 | 0.05 |  | -0.189212 |
| learned_ensemble21__rolling_news_direct21__news5 | 2023 | fixed_rank | learned_ensemble21 | rolling_news_direct21 | 0.05 |  | 0.0462054 |
| learned_ensemble21__rolling_news_direct21__news15 | 2020 | fixed_rank | learned_ensemble21 | rolling_news_direct21 | 0.15 |  | 0.0983409 |
| learned_ensemble21__rolling_news_direct21__news15 | 2021 | fixed_rank | learned_ensemble21 | rolling_news_direct21 | 0.15 |  | 0.050551 |
| learned_ensemble21__rolling_news_direct21__news15 | 2022 | fixed_rank | learned_ensemble21 | rolling_news_direct21 | 0.15 |  | -0.189666 |
| learned_ensemble21__rolling_news_direct21__news15 | 2023 | fixed_rank | learned_ensemble21 | rolling_news_direct21 | 0.15 |  | 0.0450963 |
| learned_ensemble21__rolling_news_direct21__news30 | 2020 | fixed_rank | learned_ensemble21 | rolling_news_direct21 | 0.3 |  | 0.108878 |
| learned_ensemble21__rolling_news_direct21__news30 | 2021 | fixed_rank | learned_ensemble21 | rolling_news_direct21 | 0.3 |  | 0.0380181 |
| learned_ensemble21__rolling_news_direct21__news30 | 2022 | fixed_rank | learned_ensemble21 | rolling_news_direct21 | 0.3 |  | -0.184793 |
| learned_ensemble21__rolling_news_direct21__news30 | 2023 | fixed_rank | learned_ensemble21 | rolling_news_direct21 | 0.3 |  | 0.0411394 |
| learned_ensemble21__semantic_context_h21_a1000__news5 | 2020 | fixed_rank | learned_ensemble21 | semantic_context_h21_a1000 | 0.05 |  | 0.0893807 |
| learned_ensemble21__semantic_context_h21_a1000__news5 | 2021 | fixed_rank | learned_ensemble21 | semantic_context_h21_a1000 | 0.05 |  | 0.0569603 |
| learned_ensemble21__semantic_context_h21_a1000__news5 | 2022 | fixed_rank | learned_ensemble21 | semantic_context_h21_a1000 | 0.05 |  | -0.189643 |
| learned_ensemble21__semantic_context_h21_a1000__news5 | 2023 | fixed_rank | learned_ensemble21 | semantic_context_h21_a1000 | 0.05 |  | 0.0477002 |
| learned_ensemble21__semantic_context_h21_a1000__news15 | 2020 | fixed_rank | learned_ensemble21 | semantic_context_h21_a1000 | 0.15 |  | 0.101091 |
| learned_ensemble21__semantic_context_h21_a1000__news15 | 2021 | fixed_rank | learned_ensemble21 | semantic_context_h21_a1000 | 0.15 |  | 0.0541364 |
| learned_ensemble21__semantic_context_h21_a1000__news15 | 2022 | fixed_rank | learned_ensemble21 | semantic_context_h21_a1000 | 0.15 |  | -0.191073 |
| learned_ensemble21__semantic_context_h21_a1000__news15 | 2023 | fixed_rank | learned_ensemble21 | semantic_context_h21_a1000 | 0.15 |  | 0.0465926 |
| learned_ensemble21__semantic_context_h21_a1000__news30 | 2020 | fixed_rank | learned_ensemble21 | semantic_context_h21_a1000 | 0.3 |  | 0.115966 |
| learned_ensemble21__semantic_context_h21_a1000__news30 | 2021 | fixed_rank | learned_ensemble21 | semantic_context_h21_a1000 | 0.3 |  | 0.048595 |
| learned_ensemble21__semantic_context_h21_a1000__news30 | 2022 | fixed_rank | learned_ensemble21 | semantic_context_h21_a1000 | 0.3 |  | -0.189324 |
| learned_ensemble21__semantic_context_h21_a1000__news30 | 2023 | fixed_rank | learned_ensemble21 | semantic_context_h21_a1000 | 0.3 |  | 0.0457981 |
| learned_ensemble21__semantic_direct_h21_a1000__news5 | 2020 | fixed_rank | learned_ensemble21 | semantic_direct_h21_a1000 | 0.05 |  | 0.0878139 |
| learned_ensemble21__semantic_direct_h21_a1000__news5 | 2021 | fixed_rank | learned_ensemble21 | semantic_direct_h21_a1000 | 0.05 |  | 0.0551573 |
| learned_ensemble21__semantic_direct_h21_a1000__news5 | 2022 | fixed_rank | learned_ensemble21 | semantic_direct_h21_a1000 | 0.05 |  | -0.18947 |
| learned_ensemble21__semantic_direct_h21_a1000__news5 | 2023 | fixed_rank | learned_ensemble21 | semantic_direct_h21_a1000 | 0.05 |  | 0.0489356 |
| learned_ensemble21__semantic_direct_h21_a1000__news15 | 2020 | fixed_rank | learned_ensemble21 | semantic_direct_h21_a1000 | 0.15 |  | 0.0969956 |
| learned_ensemble21__semantic_direct_h21_a1000__news15 | 2021 | fixed_rank | learned_ensemble21 | semantic_direct_h21_a1000 | 0.15 |  | 0.0515011 |
| learned_ensemble21__semantic_direct_h21_a1000__news15 | 2022 | fixed_rank | learned_ensemble21 | semantic_direct_h21_a1000 | 0.15 |  | -0.189634 |
| learned_ensemble21__semantic_direct_h21_a1000__news15 | 2023 | fixed_rank | learned_ensemble21 | semantic_direct_h21_a1000 | 0.15 |  | 0.0548655 |
| learned_ensemble21__semantic_direct_h21_a1000__news30 | 2020 | fixed_rank | learned_ensemble21 | semantic_direct_h21_a1000 | 0.3 |  | 0.106166 |
| learned_ensemble21__semantic_direct_h21_a1000__news30 | 2021 | fixed_rank | learned_ensemble21 | semantic_direct_h21_a1000 | 0.3 |  | 0.0431519 |
| learned_ensemble21__semantic_direct_h21_a1000__news30 | 2022 | fixed_rank | learned_ensemble21 | semantic_direct_h21_a1000 | 0.3 |  | -0.186424 |
| learned_ensemble21__semantic_direct_h21_a1000__news30 | 2023 | fixed_rank | learned_ensemble21 | semantic_direct_h21_a1000 | 0.3 |  | 0.0644652 |
| learned_ensemble21__sentiment_context_h21_a100__news5 | 2020 | fixed_rank | learned_ensemble21 | sentiment_context_h21_a100 | 0.05 |  | 0.0802669 |
| learned_ensemble21__sentiment_context_h21_a100__news5 | 2021 | fixed_rank | learned_ensemble21 | sentiment_context_h21_a100 | 0.05 |  | 0.0549869 |
| learned_ensemble21__sentiment_context_h21_a100__news5 | 2022 | fixed_rank | learned_ensemble21 | sentiment_context_h21_a100 | 0.05 |  | -0.188419 |
| learned_ensemble21__sentiment_context_h21_a100__news5 | 2023 | fixed_rank | learned_ensemble21 | sentiment_context_h21_a100 | 0.05 |  | 0.0496545 |
| learned_ensemble21__sentiment_context_h21_a100__news15 | 2020 | fixed_rank | learned_ensemble21 | sentiment_context_h21_a100 | 0.15 |  | 0.0722594 |
| learned_ensemble21__sentiment_context_h21_a100__news15 | 2021 | fixed_rank | learned_ensemble21 | sentiment_context_h21_a100 | 0.15 |  | 0.0507706 |
| learned_ensemble21__sentiment_context_h21_a100__news15 | 2022 | fixed_rank | learned_ensemble21 | sentiment_context_h21_a100 | 0.15 |  | -0.184721 |
| learned_ensemble21__sentiment_context_h21_a100__news15 | 2023 | fixed_rank | learned_ensemble21 | sentiment_context_h21_a100 | 0.15 |  | 0.0564703 |
| learned_ensemble21__sentiment_context_h21_a100__news30 | 2020 | fixed_rank | learned_ensemble21 | sentiment_context_h21_a100 | 0.3 |  | 0.0530213 |
| learned_ensemble21__sentiment_context_h21_a100__news30 | 2021 | fixed_rank | learned_ensemble21 | sentiment_context_h21_a100 | 0.3 |  | 0.0396105 |
| learned_ensemble21__sentiment_context_h21_a100__news30 | 2022 | fixed_rank | learned_ensemble21 | sentiment_context_h21_a100 | 0.3 |  | -0.173175 |
| learned_ensemble21__sentiment_context_h21_a100__news30 | 2023 | fixed_rank | learned_ensemble21 | sentiment_context_h21_a100 | 0.3 |  | 0.073099 |
| learned_ensemble21__tfidf_direct_h21__news5 | 2020 | fixed_rank | learned_ensemble21 | tfidf_direct_h21 | 0.05 |  | 0.0890187 |
| learned_ensemble21__tfidf_direct_h21__news5 | 2021 | fixed_rank | learned_ensemble21 | tfidf_direct_h21 | 0.05 |  | 0.0566425 |
| learned_ensemble21__tfidf_direct_h21__news5 | 2022 | fixed_rank | learned_ensemble21 | tfidf_direct_h21 | 0.05 |  | -0.189761 |
| learned_ensemble21__tfidf_direct_h21__news5 | 2023 | fixed_rank | learned_ensemble21 | tfidf_direct_h21 | 0.05 |  | 0.0474359 |
| learned_ensemble21__tfidf_direct_h21__news15 | 2020 | fixed_rank | learned_ensemble21 | tfidf_direct_h21 | 0.15 |  | 0.100416 |
| learned_ensemble21__tfidf_direct_h21__news15 | 2021 | fixed_rank | learned_ensemble21 | tfidf_direct_h21 | 0.15 |  | 0.055992 |
| learned_ensemble21__tfidf_direct_h21__news15 | 2022 | fixed_rank | learned_ensemble21 | tfidf_direct_h21 | 0.15 |  | -0.193885 |
| learned_ensemble21__tfidf_direct_h21__news15 | 2023 | fixed_rank | learned_ensemble21 | tfidf_direct_h21 | 0.15 |  | 0.0504366 |
| learned_ensemble21__tfidf_direct_h21__news30 | 2020 | fixed_rank | learned_ensemble21 | tfidf_direct_h21 | 0.3 |  | 0.111657 |
| learned_ensemble21__tfidf_direct_h21__news30 | 2021 | fixed_rank | learned_ensemble21 | tfidf_direct_h21 | 0.3 |  | 0.0539063 |
| learned_ensemble21__tfidf_direct_h21__news30 | 2022 | fixed_rank | learned_ensemble21 | tfidf_direct_h21 | 0.3 |  | -0.19443 |
| learned_ensemble21__tfidf_direct_h21__news30 | 2023 | fixed_rank | learned_ensemble21 | tfidf_direct_h21 | 0.3 |  | 0.0530764 |
| learned_ensemble21__learned_gate | 2020 | learned_weight | learned_ensemble21 | semantic_context_h21_a1000 |  |  | 0.0957338 |
| learned_ensemble21__learned_gate | 2021 | learned_weight | learned_ensemble21 | semantic_context_h21_a1000 |  |  | 0.048595 |
| learned_ensemble21__learned_gate | 2022 | learned_weight | learned_ensemble21 | semantic_context_h21_a1000 |  |  | -0.189324 |
| learned_ensemble21__learned_gate | 2023 | learned_weight | learned_ensemble21 | semantic_context_h21_a1000 |  |  | 0.0457981 |
| learned_ensemble21__semantic_residual25 | 2020 | residual | learned_ensemble21 | semantic_context |  | 0.25 | 0.083557 |
| learned_ensemble21__semantic_residual25 | 2021 | residual | learned_ensemble21 | semantic_context |  | 0.25 | 0.053574 |
| learned_ensemble21__semantic_residual25 | 2022 | residual | learned_ensemble21 | semantic_context |  | 0.25 | -0.183691 |
| learned_ensemble21__semantic_residual25 | 2023 | residual | learned_ensemble21 | semantic_context |  | 0.25 | 0.03315 |
| learned_ensemble21__semantic_residual50 | 2020 | residual | learned_ensemble21 | semantic_context |  | 0.5 | 0.083557 |
| learned_ensemble21__semantic_residual50 | 2021 | residual | learned_ensemble21 | semantic_context |  | 0.5 | 0.0497716 |
| learned_ensemble21__semantic_residual50 | 2022 | residual | learned_ensemble21 | semantic_context |  | 0.5 | -0.176483 |
| learned_ensemble21__semantic_residual50 | 2023 | residual | learned_ensemble21 | semantic_context |  | 0.5 | 0.0112968 |


## Appendix L — Every portfolio attempt (558 configurations)


Source: [results/improvement/all_portfolio_attempts.csv](results/improvement/all_portfolio_attempts.csv). Rows: 558. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| attempt_number | trial | stage | strength | every | cap | risk | cost_bps | seen_2022_2023_net_return | seen_2022_2023_max_drawdown | selection_score | confirmation_outcomes_used |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | low_volatility__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.121213 | -0.183817 | -0.0734854 | False |
| 2 | low_volatility__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.147627 | -0.181583 | -0.0693461 | False |
| 3 | low_volatility__p02 | price | 1 | 5 | 0.1 | none | 10 | 0.0830949 | -0.173042 | -0.123527 | False |
| 4 | low_volatility__p03 | price | 1 | 21 | 0.1 | none | 10 | 0.11844 | -0.165901 | -0.119082 | False |
| 5 | low_volatility__p04 | price | 2 | 5 | 0.1 | none | 10 | 0.066931 | -0.172933 | -0.162287 | False |
| 6 | low_volatility__p05 | price | 2 | 21 | 0.1 | none | 10 | 0.0960133 | -0.161506 | -0.159148 | False |
| 7 | low_volatility__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | 0.0131601 | -0.121974 | -0.145871 | False |
| 8 | low_volatility__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.0631709 | -0.169451 | -0.172657 | False |
| 9 | low_volatility__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | 0.0712707 | -0.11972 | -0.156649 | False |
| 10 | low_volatility__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | 0.0798771 | -0.102285 | -0.147877 | False |
| 11 | low_volatility__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | 0.0359701 | -0.120007 | -0.183323 | False |
| 12 | low_volatility__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.100542 | -0.116852 | -0.146207 | False |
| 13 | momentum126__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.213984 | -0.231763 | 9.39787e-05 | False |
| 14 | momentum126__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.213545 | -0.227561 | 0.00219989 | False |
| 15 | momentum126__p02 | price | 1 | 5 | 0.1 | none | 10 | 0.255091 | -0.234498 | 0.00686315 | False |
| 16 | momentum126__p03 | price | 1 | 21 | 0.1 | none | 10 | 0.257351 | -0.222846 | 0.0129909 | False |
| 17 | momentum126__p04 | price | 2 | 5 | 0.1 | none | 10 | 0.28164 | -0.239637 | 0.010016 | False |
| 18 | momentum126__p05 | price | 2 | 21 | 0.1 | none | 10 | 0.300261 | -0.217496 | 0.0219884 | False |
| 19 | momentum126__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | 0.123574 | -0.219303 | -0.0276599 | False |
| 20 | momentum126__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.00622223 | -0.251977 | -0.069785 | False |
| 21 | momentum126__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | 0.253139 | -0.185273 | -0.0151699 | False |
| 22 | momentum126__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | 0.163316 | -0.192306 | -0.0144029 | False |
| 23 | momentum126__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | 0.0687734 | -0.23379 | -0.0454199 | False |
| 24 | momentum126__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.239695 | -0.178112 | -0.00640347 | False |
| 25 | momentum252_skip21__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.175323 | -0.225893 | -0.0247851 | False |
| 26 | momentum252_skip21__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.181058 | -0.216357 | -0.0254881 | False |
| 27 | momentum252_skip21__p02 | price | 1 | 5 | 0.1 | none | 10 | 0.195282 | -0.223121 | -0.0361563 | False |
| 28 | momentum252_skip21__p03 | price | 1 | 21 | 0.1 | none | 10 | 0.198372 | -0.211828 | -0.0411915 | False |
| 29 | momentum252_skip21__p04 | price | 2 | 5 | 0.1 | none | 10 | 0.235622 | -0.227387 | -0.0450041 | False |
| 30 | momentum252_skip21__p05 | price | 2 | 21 | 0.1 | none | 10 | 0.232252 | -0.210801 | -0.0599389 | False |
| 31 | momentum252_skip21__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | 0.0808883 | -0.211607 | -0.0645541 | False |
| 32 | momentum252_skip21__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.0357592 | -0.274179 | -0.0985475 | False |
| 33 | momentum252_skip21__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | 0.206302 | -0.16652 | -0.0633712 | False |
| 34 | momentum252_skip21__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | 0.137873 | -0.181749 | -0.0640192 | False |
| 35 | momentum252_skip21__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | 0.0731856 | -0.220745 | -0.0976613 | False |
| 36 | momentum252_skip21__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.202052 | -0.158328 | -0.0627966 | False |
| 37 | momentum63__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.165148 | -0.253348 | 0.00527756 | False |
| 38 | momentum63__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.109968 | -0.256178 | -0.0115082 | False |
| 39 | momentum63__p02 | price | 1 | 5 | 0.1 | none | 10 | 0.193256 | -0.264582 | 0.0252498 | False |
| 40 | momentum63__p03 | price | 1 | 21 | 0.1 | none | 10 | 0.0786231 | -0.276564 | -0.00789786 | False |
| 41 | momentum63__p04 | price | 2 | 5 | 0.1 | none | 10 | 0.205682 | -0.279552 | 0.0417414 | False |
| 42 | momentum63__p05 | price | 2 | 21 | 0.1 | none | 10 | 0.0628812 | -0.292659 | -0.00220478 | False |
| 43 | momentum63__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | 0.101346 | -0.228676 | -0.00800404 | False |
| 44 | momentum63__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | 0.00226124 | -0.22889 | -0.0503433 | False |
| 45 | momentum63__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | 0.199093 | -0.206994 | 0.00255328 | False |
| 46 | momentum63__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | 0.0609397 | -0.207915 | -0.0326897 | False |
| 47 | momentum63__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | 0.0349523 | -0.208532 | -0.0677469 | False |
| 48 | momentum63__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.0947433 | -0.210535 | -0.0243182 | False |
| 49 | ranker_h21__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.0400081 | -0.312577 | -0.0489589 | False |
| 50 | ranker_h21__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.0351664 | -0.313908 | -0.0563903 | False |
| 51 | ranker_h21__p02 | price | 1 | 5 | 0.1 | none | 10 | -0.0759733 | -0.368363 | -0.0960584 | False |
| 52 | ranker_h21__p03 | price | 1 | 21 | 0.1 | none | 10 | -0.0943221 | -0.37422 | -0.110841 | False |
| 53 | ranker_h21__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.176773 | -0.414016 | -0.142774 | False |
| 54 | ranker_h21__p05 | price | 2 | 21 | 0.1 | none | 10 | -0.224853 | -0.430677 | -0.165844 | False |
| 55 | ranker_h21__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.129435 | -0.337952 | -0.115923 | False |
| 56 | ranker_h21__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.200911 | -0.358571 | -0.151101 | False |
| 57 | ranker_h21__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | -0.00134513 | -0.282155 | -0.0719423 | False |
| 58 | ranker_h21__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | -0.109539 | -0.337924 | -0.121974 | False |
| 59 | ranker_h21__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.137642 | -0.345719 | -0.149252 | False |
| 60 | ranker_h21__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | -0.0287034 | -0.295551 | -0.0877994 | False |
| 61 | ranker_h5__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.047508 | -0.316248 | -0.0465344 | False |
| 62 | ranker_h5__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.0759903 | -0.31655 | -0.0334037 | False |
| 63 | ranker_h5__p02 | price | 1 | 5 | 0.1 | none | 10 | -0.0653446 | -0.376355 | -0.0866859 | False |
| 64 | ranker_h5__p03 | price | 1 | 21 | 0.1 | none | 10 | -0.036256 | -0.382904 | -0.0601293 | False |
| 65 | ranker_h5__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.166576 | -0.425112 | -0.126697 | False |
| 66 | ranker_h5__p05 | price | 2 | 21 | 0.1 | none | 10 | -0.142105 | -0.44225 | -0.0912374 | False |
| 67 | ranker_h5__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.11603 | -0.340894 | -0.104621 | False |
| 68 | ranker_h5__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.185684 | -0.356004 | -0.137907 | False |
| 69 | ranker_h5__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | 0.0101796 | -0.286521 | -0.0647355 | False |
| 70 | ranker_h5__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | -0.0666706 | -0.339482 | -0.0797939 | False |
| 71 | ranker_h5__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.111385 | -0.351771 | -0.11907 | False |
| 72 | ranker_h5__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.0333058 | -0.300589 | -0.0457747 | False |
| 73 | ridge_h21_a100__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.0440009 | -0.325724 | -0.0542911 | False |
| 74 | ridge_h21_a100__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.105605 | -0.32598 | -0.045167 | False |
| 75 | ridge_h21_a100__p02 | price | 1 | 5 | 0.1 | none | 10 | -0.0314608 | -0.387776 | -0.0898329 | False |
| 76 | ridge_h21_a100__p03 | price | 1 | 21 | 0.1 | none | 10 | 0.071184 | -0.392267 | -0.0768064 | False |
| 77 | ridge_h21_a100__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.101711 | -0.462886 | -0.124365 | False |
| 78 | ridge_h21_a100__p05 | price | 2 | 21 | 0.1 | none | 10 | 0.0364366 | -0.461488 | -0.108051 | False |
| 79 | ridge_h21_a100__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.0924477 | -0.370513 | -0.107303 | False |
| 80 | ridge_h21_a100__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.173979 | -0.388483 | -0.142089 | False |
| 81 | ridge_h21_a100__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | 0.0722228 | -0.298962 | -0.0646632 | False |
| 82 | ridge_h21_a100__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | 0.0339013 | -0.372526 | -0.0933789 | False |
| 83 | ridge_h21_a100__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.0217723 | -0.384117 | -0.125566 | False |
| 84 | ridge_h21_a100__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.163136 | -0.310449 | -0.0572005 | False |
| 85 | ridge_h21_a1000__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.0559665 | -0.326756 | -0.0507032 | False |
| 86 | ridge_h21_a1000__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.107629 | -0.326442 | -0.0422249 | False |
| 87 | ridge_h21_a1000__p02 | price | 1 | 5 | 0.1 | none | 10 | -0.0100543 | -0.38967 | -0.0823464 | False |
| 88 | ridge_h21_a1000__p03 | price | 1 | 21 | 0.1 | none | 10 | 0.069628 | -0.394048 | -0.0708874 | False |
| 89 | ridge_h21_a1000__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.0699475 | -0.462637 | -0.113864 | False |
| 90 | ridge_h21_a1000__p05 | price | 2 | 21 | 0.1 | none | 10 | 0.0287525 | -0.462854 | -0.0978551 | False |
| 91 | ridge_h21_a1000__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.0771843 | -0.373055 | -0.100828 | False |
| 92 | ridge_h21_a1000__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.164496 | -0.392418 | -0.136504 | False |
| 93 | ridge_h21_a1000__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | 0.0936118 | -0.301751 | -0.0589741 | False |
| 94 | ridge_h21_a1000__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | 0.0295892 | -0.37467 | -0.0894137 | False |
| 95 | ridge_h21_a1000__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.0286183 | -0.38421 | -0.123768 | False |
| 96 | ridge_h21_a1000__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.159916 | -0.312552 | -0.0535689 | False |
| 97 | ridge_h21_a10000__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.0773444 | -0.328744 | -0.0482635 | False |
| 98 | ridge_h21_a10000__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.126632 | -0.324191 | -0.0358245 | False |
| 99 | ridge_h21_a10000__p02 | price | 1 | 5 | 0.1 | none | 10 | 0.0260469 | -0.393196 | -0.080166 | False |
| 100 | ridge_h21_a10000__p03 | price | 1 | 21 | 0.1 | none | 10 | 0.104615 | -0.388851 | -0.060216 | False |
| 101 | ridge_h21_a10000__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.0162567 | -0.462501 | -0.113239 | False |
| 102 | ridge_h21_a10000__p05 | price | 2 | 21 | 0.1 | none | 10 | 0.0732769 | -0.45242 | -0.0929042 | False |
| 103 | ridge_h21_a10000__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.0452018 | -0.375167 | -0.0976488 | False |
| 104 | ridge_h21_a10000__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.136639 | -0.39374 | -0.131948 | False |
| 105 | ridge_h21_a10000__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | 0.131844 | -0.305208 | -0.05884 | False |
| 106 | ridge_h21_a10000__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | 0.0534937 | -0.371796 | -0.0849793 | False |
| 107 | ridge_h21_a10000__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.0156548 | -0.382177 | -0.125936 | False |
| 108 | ridge_h21_a10000__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.18962 | -0.309817 | -0.0486535 | False |
| 109 | ridge_h5_a100__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.023821 | -0.321756 | -0.0714221 | False |
| 110 | ridge_h5_a100__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.0792411 | -0.312812 | -0.0392785 | False |
| 111 | ridge_h5_a100__p02 | price | 1 | 5 | 0.1 | none | 10 | -0.0592118 | -0.383371 | -0.124364 | False |
| 112 | ridge_h5_a100__p03 | price | 1 | 21 | 0.1 | none | 10 | 0.0237657 | -0.373473 | -0.0633726 | False |
| 113 | ridge_h5_a100__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.118822 | -0.451033 | -0.171117 | False |
| 114 | ridge_h5_a100__p05 | price | 2 | 21 | 0.1 | none | 10 | -0.004005 | -0.425559 | -0.085734 | False |
| 115 | ridge_h5_a100__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.102448 | -0.361326 | -0.135635 | False |
| 116 | ridge_h5_a100__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.169441 | -0.3731 | -0.162725 | False |
| 117 | ridge_h5_a100__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | 0.0440938 | -0.294626 | -0.0973325 | False |
| 118 | ridge_h5_a100__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | 0.00701083 | -0.355354 | -0.0898166 | False |
| 119 | ridge_h5_a100__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.0256974 | -0.370446 | -0.131824 | False |
| 120 | ridge_h5_a100__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.115143 | -0.293381 | -0.0550831 | False |
| 121 | ridge_h5_a1000__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.0226987 | -0.324533 | -0.0688989 | False |
| 122 | ridge_h5_a1000__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.0797732 | -0.311774 | -0.0375704 | False |
| 123 | ridge_h5_a1000__p02 | price | 1 | 5 | 0.1 | none | 10 | -0.0620942 | -0.388848 | -0.120073 | False |
| 124 | ridge_h5_a1000__p03 | price | 1 | 21 | 0.1 | none | 10 | 0.0232605 | -0.373457 | -0.0597662 | False |
| 125 | ridge_h5_a1000__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.123556 | -0.460649 | -0.16659 | False |
| 126 | ridge_h5_a1000__p05 | price | 2 | 21 | 0.1 | none | 10 | -0.0156261 | -0.429583 | -0.0838677 | False |
| 127 | ridge_h5_a1000__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.105634 | -0.366159 | -0.131871 | False |
| 128 | ridge_h5_a1000__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.17269 | -0.376784 | -0.15956 | False |
| 129 | ridge_h5_a1000__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | 0.04066 | -0.299895 | -0.0928267 | False |
| 130 | ridge_h5_a1000__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | 0.00170768 | -0.357285 | -0.0890306 | False |
| 131 | ridge_h5_a1000__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.035128 | -0.372346 | -0.133876 | False |
| 132 | ridge_h5_a1000__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.112238 | -0.294214 | -0.0535102 | False |
| 133 | ridge_h5_a10000__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.0148256 | -0.326607 | -0.0703956 | False |
| 134 | ridge_h5_a10000__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.0838384 | -0.303824 | -0.0321692 | False |
| 135 | ridge_h5_a10000__p02 | price | 1 | 5 | 0.1 | none | 10 | -0.0761757 | -0.392844 | -0.121678 | False |
| 136 | ridge_h5_a10000__p03 | price | 1 | 21 | 0.1 | none | 10 | 0.0345086 | -0.356492 | -0.0519013 | False |
| 137 | ridge_h5_a10000__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.145636 | -0.466657 | -0.172964 | False |
| 138 | ridge_h5_a10000__p05 | price | 2 | 21 | 0.1 | none | 10 | -0.000848288 | -0.405306 | -0.0808936 | False |
| 139 | ridge_h5_a10000__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.118946 | -0.3692 | -0.133632 | False |
| 140 | ridge_h5_a10000__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.184724 | -0.37814 | -0.161506 | False |
| 141 | ridge_h5_a10000__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | 0.026549 | -0.303375 | -0.0931293 | False |
| 142 | ridge_h5_a10000__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | -0.000356087 | -0.349885 | -0.0871941 | False |
| 143 | ridge_h5_a10000__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.0484888 | -0.370525 | -0.13835 | False |
| 144 | ridge_h5_a10000__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.116741 | -0.280743 | -0.0487642 | False |
| 145 | short_reversal__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.0817548 | -0.245201 | -0.0512285 | False |
| 146 | short_reversal__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.164447 | -0.227929 | -0.00299232 | False |
| 147 | short_reversal__p02 | price | 1 | 5 | 0.1 | none | 10 | 0.0167235 | -0.265923 | -0.0809942 | False |
| 148 | short_reversal__p03 | price | 1 | 21 | 0.1 | none | 10 | 0.153538 | -0.237878 | -0.00491276 | False |
| 149 | short_reversal__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.0482605 | -0.29037 | -0.109197 | False |
| 150 | short_reversal__p05 | price | 2 | 21 | 0.1 | none | 10 | 0.157239 | -0.253976 | -0.00985492 | False |
| 151 | short_reversal__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.0778792 | -0.255503 | -0.126528 | False |
| 152 | short_reversal__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.182746 | -0.319097 | -0.184752 | False |
| 153 | short_reversal__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | 0.0458021 | -0.198042 | -0.124142 | False |
| 154 | short_reversal__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | 0.0646631 | -0.210986 | -0.0768523 | False |
| 155 | short_reversal__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.0258114 | -0.269126 | -0.157854 | False |
| 156 | short_reversal__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.14597 | -0.173679 | -0.0576794 | False |
| 157 | trend_blend__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.178739 | -0.24657 | -0.000635331 | False |
| 158 | trend_blend__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.0795927 | -0.26758 | -0.0280547 | False |
| 159 | trend_blend__p02 | price | 1 | 5 | 0.1 | none | 10 | 0.195887 | -0.253924 | 0.0042317 | False |
| 160 | trend_blend__p03 | price | 1 | 21 | 0.1 | none | 10 | 0.0284168 | -0.293365 | -0.040038 | False |
| 161 | trend_blend__p04 | price | 2 | 5 | 0.1 | none | 10 | 0.208419 | -0.265287 | 0.00760355 | False |
| 162 | trend_blend__p05 | price | 2 | 21 | 0.1 | none | 10 | -0.000736896 | -0.327172 | -0.0417358 | False |
| 163 | trend_blend__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | 0.111258 | -0.217356 | -0.0225585 | False |
| 164 | trend_blend__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | 0.0175789 | -0.213769 | -0.058485 | False |
| 165 | trend_blend__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | 0.205487 | -0.192152 | -0.0105046 | False |
| 166 | trend_blend__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | 0.0189658 | -0.221188 | -0.0559093 | False |
| 167 | trend_blend__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.000231276 | -0.219029 | -0.079869 | False |
| 168 | trend_blend__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.0571486 | -0.225487 | -0.0487728 | False |
| 169 | xgb_h21_s123__p00 | price | 0.5 | 5 | 0.1 | none | 10 | -0.0359223 | -0.308726 | -0.0682896 | False |
| 170 | xgb_h21_s123__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.00198929 | -0.299846 | -0.0638248 | False |
| 171 | xgb_h21_s123__p02 | price | 1 | 5 | 0.1 | none | 10 | -0.158387 | -0.360317 | -0.112833 | False |
| 172 | xgb_h21_s123__p03 | price | 1 | 21 | 0.1 | none | 10 | -0.111314 | -0.347004 | -0.109182 | False |
| 173 | xgb_h21_s123__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.239616 | -0.391061 | -0.145656 | False |
| 174 | xgb_h21_s123__p05 | price | 2 | 21 | 0.1 | none | 10 | -0.197609 | -0.378754 | -0.145256 | False |
| 175 | xgb_h21_s123__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.187678 | -0.335923 | -0.128477 | False |
| 176 | xgb_h21_s123__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.236431 | -0.363944 | -0.158421 | False |
| 177 | xgb_h21_s123__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | -0.0734839 | -0.268029 | -0.0909662 | False |
| 178 | xgb_h21_s123__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | -0.122384 | -0.309019 | -0.112624 | False |
| 179 | xgb_h21_s123__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.145735 | -0.317742 | -0.131596 | False |
| 180 | xgb_h21_s123__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | -0.0581702 | -0.271911 | -0.0888286 | False |
| 181 | xgb_h21_s42__p00 | price | 0.5 | 5 | 0.1 | none | 10 | -0.018558 | -0.304005 | -0.0630873 | False |
| 182 | xgb_h21_s42__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.00910805 | -0.2975 | -0.0561786 | False |
| 183 | xgb_h21_s42__p02 | price | 1 | 5 | 0.1 | none | 10 | -0.135585 | -0.354211 | -0.106817 | False |
| 184 | xgb_h21_s42__p03 | price | 1 | 21 | 0.1 | none | 10 | -0.0958738 | -0.342009 | -0.0956653 | False |
| 185 | xgb_h21_s42__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.21789 | -0.389346 | -0.143326 | False |
| 186 | xgb_h21_s42__p05 | price | 2 | 21 | 0.1 | none | 10 | -0.172788 | -0.369529 | -0.126806 | False |
| 187 | xgb_h21_s42__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.172219 | -0.331453 | -0.125204 | False |
| 188 | xgb_h21_s42__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.22813 | -0.362745 | -0.158482 | False |
| 189 | xgb_h21_s42__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | -0.0529666 | -0.263008 | -0.0869287 | False |
| 190 | xgb_h21_s42__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | -0.109966 | -0.307664 | -0.10343 | False |
| 191 | xgb_h21_s42__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.136802 | -0.320118 | -0.128245 | False |
| 192 | xgb_h21_s42__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | -0.0426856 | -0.269203 | -0.0792032 | False |
| 193 | xgb_h5_s123__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.0245409 | -0.292652 | -0.0529325 | False |
| 194 | xgb_h5_s123__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.0611847 | -0.270425 | -0.0331558 | False |
| 195 | xgb_h5_s123__p02 | price | 1 | 5 | 0.1 | none | 10 | -0.0688092 | -0.341586 | -0.0911284 | False |
| 196 | xgb_h5_s123__p03 | price | 1 | 21 | 0.1 | none | 10 | -0.0219502 | -0.307839 | -0.0548963 | False |
| 197 | xgb_h5_s123__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.136912 | -0.385694 | -0.122576 | False |
| 198 | xgb_h5_s123__p05 | price | 2 | 21 | 0.1 | none | 10 | -0.0638344 | -0.344298 | -0.086354 | False |
| 199 | xgb_h5_s123__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.108835 | -0.320507 | -0.108346 | False |
| 200 | xgb_h5_s123__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.170239 | -0.348683 | -0.14254 | False |
| 201 | xgb_h5_s123__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | 0.00896819 | -0.258973 | -0.0712509 | False |
| 202 | xgb_h5_s123__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | -0.0464087 | -0.292767 | -0.0843213 | False |
| 203 | xgb_h5_s123__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.082912 | -0.319839 | -0.138266 | False |
| 204 | xgb_h5_s123__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.026096 | -0.243324 | -0.0455764 | False |
| 205 | xgb_h5_s42__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.0079166 | -0.297781 | -0.057789 | False |
| 206 | xgb_h5_s42__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.0476225 | -0.271812 | -0.0348882 | False |
| 207 | xgb_h5_s42__p02 | price | 1 | 5 | 0.1 | none | 10 | -0.107333 | -0.352003 | -0.101747 | False |
| 208 | xgb_h5_s42__p03 | price | 1 | 21 | 0.1 | none | 10 | -0.0587425 | -0.310115 | -0.0549897 | False |
| 209 | xgb_h5_s42__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.181118 | -0.40808 | -0.13114 | False |
| 210 | xgb_h5_s42__p05 | price | 2 | 21 | 0.1 | none | 10 | -0.156156 | -0.346293 | -0.0736436 | False |
| 211 | xgb_h5_s42__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.131224 | -0.326779 | -0.113007 | False |
| 212 | xgb_h5_s42__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.177026 | -0.346659 | -0.140043 | False |
| 213 | xgb_h5_s42__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | -0.0272628 | -0.267194 | -0.0801169 | False |
| 214 | xgb_h5_s42__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | -0.0772669 | -0.292766 | -0.0820107 | False |
| 215 | xgb_h5_s42__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.108263 | -0.316523 | -0.134987 | False |
| 216 | xgb_h5_s42__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | -0.0115215 | -0.24577 | -0.0474504 | False |
| 217 | extratrees_h21__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.00600846 | -0.311404 | -0.0572788 | False |
| 218 | extratrees_h21__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.0413012 | -0.307833 | -0.0464428 | False |
| 219 | extratrees_h21__p02 | price | 1 | 5 | 0.1 | none | 10 | -0.0897465 | -0.36361 | -0.0969786 | False |
| 220 | extratrees_h21__p03 | price | 1 | 21 | 0.1 | none | 10 | -0.0479346 | -0.361472 | -0.0841994 | False |
| 221 | extratrees_h21__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.174402 | -0.410294 | -0.135284 | False |
| 222 | extratrees_h21__p05 | price | 2 | 21 | 0.1 | none | 10 | -0.129609 | -0.408701 | -0.124867 | False |
| 223 | extratrees_h21__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.151974 | -0.342073 | -0.122514 | False |
| 224 | extratrees_h21__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.230907 | -0.375973 | -0.163093 | False |
| 225 | extratrees_h21__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | -0.0233689 | -0.281632 | -0.0765331 | False |
| 226 | extratrees_h21__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | -0.0970995 | -0.337536 | -0.106569 | False |
| 227 | extratrees_h21__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.158053 | -0.350869 | -0.146654 | False |
| 228 | extratrees_h21__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.00243306 | -0.288259 | -0.0650127 | False |
| 229 | extratrees_h5__p00 | price | 0.5 | 5 | 0.1 | none | 10 | -0.0273939 | -0.307879 | -0.0665895 | False |
| 230 | extratrees_h5__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.00931611 | -0.296939 | -0.0531215 | False |
| 231 | extratrees_h5__p02 | price | 1 | 5 | 0.1 | none | 10 | -0.148358 | -0.359359 | -0.114992 | False |
| 232 | extratrees_h5__p03 | price | 1 | 21 | 0.1 | none | 10 | -0.0837569 | -0.348327 | -0.0907637 | False |
| 233 | extratrees_h5__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.239564 | -0.407142 | -0.15818 | False |
| 234 | extratrees_h5__p05 | price | 2 | 21 | 0.1 | none | 10 | -0.158773 | -0.398211 | -0.126269 | False |
| 235 | extratrees_h5__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.187752 | -0.335781 | -0.136108 | False |
| 236 | extratrees_h5__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.246095 | -0.373793 | -0.172176 | False |
| 237 | extratrees_h5__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | -0.0780888 | -0.273439 | -0.0975314 | False |
| 238 | extratrees_h5__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | -0.117188 | -0.320268 | -0.115328 | False |
| 239 | extratrees_h5__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.163492 | -0.33977 | -0.162175 | False |
| 240 | extratrees_h5__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | -0.0348164 | -0.278052 | -0.0792883 | False |
| 241 | hist_h21__p00 | price | 0.5 | 5 | 0.1 | none | 10 | -0.019781 | -0.320907 | -0.0699374 | False |
| 242 | hist_h21__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.0508054 | -0.304374 | -0.050017 | False |
| 243 | hist_h21__p02 | price | 1 | 5 | 0.1 | none | 10 | -0.123 | -0.382023 | -0.116298 | False |
| 244 | hist_h21__p03 | price | 1 | 21 | 0.1 | none | 10 | -0.0200192 | -0.35493 | -0.0827277 | False |
| 245 | hist_h21__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.205527 | -0.43947 | -0.164386 | False |
| 246 | hist_h21__p05 | price | 2 | 21 | 0.1 | none | 10 | -0.0586428 | -0.385419 | -0.111793 | False |
| 247 | hist_h21__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.16062 | -0.352404 | -0.132745 | False |
| 248 | hist_h21__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.218761 | -0.381327 | -0.165822 | False |
| 249 | hist_h21__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | -0.0426835 | -0.295598 | -0.0931955 | False |
| 250 | hist_h21__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | -0.0739383 | -0.337896 | -0.1099 | False |
| 251 | hist_h21__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.141274 | -0.358112 | -0.159631 | False |
| 252 | hist_h21__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.0311277 | -0.283871 | -0.0684269 | False |
| 253 | hist_h5__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.0328457 | -0.2812 | -0.0483527 | False |
| 254 | hist_h5__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.0130481 | -0.278556 | -0.044488 | False |
| 255 | hist_h5__p02 | price | 1 | 5 | 0.1 | none | 10 | -0.0684635 | -0.32912 | -0.0858732 | False |
| 256 | hist_h5__p03 | price | 1 | 21 | 0.1 | none | 10 | -0.0931376 | -0.324533 | -0.0713679 | False |
| 257 | hist_h5__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.170022 | -0.384984 | -0.130426 | False |
| 258 | hist_h5__p05 | price | 2 | 21 | 0.1 | none | 10 | -0.185395 | -0.368416 | -0.102563 | False |
| 259 | hist_h5__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.134076 | -0.309216 | -0.114714 | False |
| 260 | hist_h5__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.215604 | -0.358392 | -0.159682 | False |
| 261 | hist_h5__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | -0.00473482 | -0.245951 | -0.0730535 | False |
| 262 | hist_h5__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | -0.137656 | -0.286315 | -0.10171 | False |
| 263 | hist_h5__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.192734 | -0.31767 | -0.160374 | False |
| 264 | hist_h5__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | -0.0611283 | -0.257436 | -0.0738085 | False |
| 265 | regime_factor21__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.18173 | -0.248752 | -0.00720049 | False |
| 266 | regime_factor21__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.0909909 | -0.257638 | -0.0240647 | False |
| 267 | regime_factor21__p02 | price | 1 | 5 | 0.1 | none | 10 | 0.199297 | -0.252291 | -0.00967551 | False |
| 268 | regime_factor21__p03 | price | 1 | 21 | 0.1 | none | 10 | 0.0548569 | -0.274161 | -0.0285018 | False |
| 269 | regime_factor21__p04 | price | 2 | 5 | 0.1 | none | 10 | 0.207581 | -0.254557 | -0.0136082 | False |
| 270 | regime_factor21__p05 | price | 2 | 21 | 0.1 | none | 10 | 0.0532337 | -0.29798 | -0.0205779 | False |
| 271 | regime_factor21__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | 0.109987 | -0.218744 | -0.0351714 | False |
| 272 | regime_factor21__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | 0.0128197 | -0.218683 | -0.069394 | False |
| 273 | regime_factor21__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | 0.209118 | -0.195429 | -0.0267533 | False |
| 274 | regime_factor21__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | 0.0217564 | -0.218971 | -0.0533736 | False |
| 275 | regime_factor21__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.018171 | -0.233714 | -0.0859047 | False |
| 276 | regime_factor21__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.0817947 | -0.206315 | -0.0441408 | False |
| 277 | rolling_price_rank21__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.115999 | -0.264225 | -0.028623 | False |
| 278 | rolling_price_rank21__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.161523 | -0.257107 | -0.0256486 | False |
| 279 | rolling_price_rank21__p02 | price | 1 | 5 | 0.1 | none | 10 | 0.0971613 | -0.290546 | -0.0344104 | False |
| 280 | rolling_price_rank21__p03 | price | 1 | 21 | 0.1 | none | 10 | 0.142191 | -0.281222 | -0.0371371 | False |
| 281 | rolling_price_rank21__p04 | price | 2 | 5 | 0.1 | none | 10 | 0.0873286 | -0.313702 | -0.0358344 | False |
| 282 | rolling_price_rank21__p05 | price | 2 | 21 | 0.1 | none | 10 | 0.103588 | -0.316438 | -0.0602759 | False |
| 283 | rolling_price_rank21__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | 0.00523118 | -0.274041 | -0.0815891 | False |
| 284 | rolling_price_rank21__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.0942386 | -0.308391 | -0.140535 | False |
| 285 | rolling_price_rank21__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | 0.11488 | -0.227976 | -0.0811205 | False |
| 286 | rolling_price_rank21__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | 0.123744 | -0.227244 | -0.0940222 | False |
| 287 | rolling_price_rank21__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | 0.0948942 | -0.22346 | -0.1562 | False |
| 288 | rolling_price_rank21__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.171432 | -0.214603 | -0.0799914 | False |
| 289 | rolling_price_ridge21__p00 | price | 0.5 | 5 | 0.1 | none | 10 | 0.0288325 | -0.280257 | -0.0482467 | False |
| 290 | rolling_price_ridge21__p01 | price | 0.5 | 21 | 0.1 | none | 10 | 0.10643 | -0.245162 | -0.0361427 | False |
| 291 | rolling_price_ridge21__p02 | price | 1 | 5 | 0.1 | none | 10 | -0.0708534 | -0.314864 | -0.0805726 | False |
| 292 | rolling_price_ridge21__p03 | price | 1 | 21 | 0.1 | none | 10 | 0.0595616 | -0.249935 | -0.0586586 | False |
| 293 | rolling_price_ridge21__p04 | price | 2 | 5 | 0.1 | none | 10 | -0.144612 | -0.345224 | -0.104576 | False |
| 294 | rolling_price_ridge21__p05 | price | 2 | 21 | 0.1 | none | 10 | 0.0179355 | -0.255745 | -0.082472 | False |
| 295 | rolling_price_ridge21__p06 | price | 1 | 5 | 0.1 | trend_half | 10 | -0.129592 | -0.291639 | -0.117494 | False |
| 296 | rolling_price_ridge21__p07 | price | 1 | 5 | 0.1 | trend_cash | 10 | -0.19884 | -0.333099 | -0.168905 | False |
| 297 | rolling_price_ridge21__p08 | price | 1 | 5 | 0.1 | vol15 | 10 | -0.0273699 | -0.239599 | -0.108456 | False |
| 298 | rolling_price_ridge21__p09 | price | 1 | 21 | 0.1 | trend_half | 10 | 0.00324061 | -0.213455 | -0.108322 | False |
| 299 | rolling_price_ridge21__p10 | price | 1 | 21 | 0.1 | trend_cash | 10 | -0.0576774 | -0.244753 | -0.175162 | False |
| 300 | rolling_price_ridge21__p11 | price | 1 | 21 | 0.1 | vol15 | 10 | 0.0700325 | -0.200575 | -0.0959161 | False |
| 301 | joint_ridge21__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0409922 | -0.388121 | -0.0704332 | False |
| 302 | joint_ridge21__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.104797 | -0.452318 | -0.0914883 | False |
| 303 | joint_ridge21__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.20548 | -0.439603 | -0.112848 | False |
| 304 | joint_xgb21__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.158001 | -0.352053 | -0.117088 | False |
| 305 | joint_xgb21__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.251018 | -0.380989 | -0.150438 | False |
| 306 | joint_xgb21__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.289603 | -0.403804 | -0.190813 | False |
| 307 | learned_ensemble21__learned_gate__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0336594 | -0.390269 | -0.0770048 | False |
| 308 | learned_ensemble21__learned_gate__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.114429 | -0.445256 | -0.112078 | False |
| 309 | learned_ensemble21__learned_gate__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.119768 | -0.422235 | -0.114241 | False |
| 310 | learned_ensemble21__rolling_news_context21__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0583797 | -0.386411 | -0.0922001 | False |
| 311 | learned_ensemble21__rolling_news_context21__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.16051 | -0.444387 | -0.137855 | False |
| 312 | learned_ensemble21__rolling_news_context21__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.1561 | -0.432973 | -0.139173 | False |
| 313 | learned_ensemble21__rolling_news_context21__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.075119 | -0.378475 | -0.102636 | False |
| 314 | learned_ensemble21__rolling_news_context21__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.185053 | -0.443494 | -0.158606 | False |
| 315 | learned_ensemble21__rolling_news_context21__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.181628 | -0.433113 | -0.141523 | False |
| 316 | learned_ensemble21__rolling_news_context21__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0425945 | -0.386555 | -0.0852658 | False |
| 317 | learned_ensemble21__rolling_news_context21__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.12284 | -0.440141 | -0.124349 | False |
| 318 | learned_ensemble21__rolling_news_context21__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.137165 | -0.431609 | -0.12921 | False |
| 319 | learned_ensemble21__rolling_news_direct21__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0582621 | -0.388459 | -0.0872881 | False |
| 320 | learned_ensemble21__rolling_news_direct21__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.152794 | -0.437736 | -0.132411 | False |
| 321 | learned_ensemble21__rolling_news_direct21__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.16872 | -0.440068 | -0.142263 | False |
| 322 | learned_ensemble21__rolling_news_direct21__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0581121 | -0.379247 | -0.0884118 | False |
| 323 | learned_ensemble21__rolling_news_direct21__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.15366 | -0.427068 | -0.135843 | False |
| 324 | learned_ensemble21__rolling_news_direct21__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.202194 | -0.441203 | -0.153097 | False |
| 325 | learned_ensemble21__rolling_news_direct21__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0479727 | -0.389205 | -0.0847832 | False |
| 326 | learned_ensemble21__rolling_news_direct21__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.128653 | -0.442889 | -0.122626 | False |
| 327 | learned_ensemble21__rolling_news_direct21__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.140375 | -0.429618 | -0.128908 | False |
| 328 | learned_ensemble21__semantic_context_h21_a1000__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0457291 | -0.391831 | -0.0810077 | False |
| 329 | learned_ensemble21__semantic_context_h21_a1000__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.133085 | -0.449293 | -0.117335 | False |
| 330 | learned_ensemble21__semantic_context_h21_a1000__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.144301 | -0.436966 | -0.123257 | False |
| 331 | learned_ensemble21__semantic_context_h21_a1000__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0336594 | -0.390269 | -0.075781 | False |
| 332 | learned_ensemble21__semantic_context_h21_a1000__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.114429 | -0.445256 | -0.109454 | False |
| 333 | learned_ensemble21__semantic_context_h21_a1000__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.119768 | -0.422235 | -0.109307 | False |
| 334 | learned_ensemble21__semantic_context_h21_a1000__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.046463 | -0.389085 | -0.0855523 | False |
| 335 | learned_ensemble21__semantic_context_h21_a1000__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.12746 | -0.44501 | -0.126044 | False |
| 336 | learned_ensemble21__semantic_context_h21_a1000__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.14156 | -0.437574 | -0.131569 | False |
| 337 | learned_ensemble21__semantic_direct_h21_a1000__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0436784 | -0.395669 | -0.0839782 | False |
| 338 | learned_ensemble21__semantic_direct_h21_a1000__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.11575 | -0.452306 | -0.117547 | False |
| 339 | learned_ensemble21__semantic_direct_h21_a1000__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.126533 | -0.440286 | -0.126618 | False |
| 340 | learned_ensemble21__semantic_direct_h21_a1000__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0259348 | -0.396266 | -0.0770489 | False |
| 341 | learned_ensemble21__semantic_direct_h21_a1000__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.0896677 | -0.453944 | -0.103318 | False |
| 342 | learned_ensemble21__semantic_direct_h21_a1000__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.140362 | -0.445299 | -0.127984 | False |
| 343 | learned_ensemble21__semantic_direct_h21_a1000__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0484679 | -0.391389 | -0.0853875 | False |
| 344 | learned_ensemble21__semantic_direct_h21_a1000__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.127014 | -0.448901 | -0.120965 | False |
| 345 | learned_ensemble21__semantic_direct_h21_a1000__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.140683 | -0.437562 | -0.131638 | False |
| 346 | learned_ensemble21__semantic_residual25__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0466453 | -0.382118 | -0.0868133 | False |
| 347 | learned_ensemble21__semantic_residual25__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.122455 | -0.434674 | -0.125536 | False |
| 348 | learned_ensemble21__semantic_residual25__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.136945 | -0.427475 | -0.124097 | False |
| 349 | learned_ensemble21__semantic_residual50__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0487822 | -0.372384 | -0.0920164 | False |
| 350 | learned_ensemble21__semantic_residual50__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.118054 | -0.419157 | -0.128401 | False |
| 351 | learned_ensemble21__semantic_residual50__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.166225 | -0.420589 | -0.131512 | False |
| 352 | momentum126__learned_gate__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.210324 | -0.241666 | 0.00167795 | False |
| 353 | momentum126__learned_gate__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.247755 | -0.246376 | 0.00733158 | False |
| 354 | momentum126__learned_gate__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.250901 | -0.283023 | 0.000914425 | False |
| 355 | momentum126__rolling_news_context21__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.241457 | -0.223203 | 0.00472332 | False |
| 356 | momentum126__rolling_news_context21__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.291571 | -0.214659 | 0.0125283 | False |
| 357 | momentum126__rolling_news_context21__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.258863 | -0.243702 | 0.00228981 | False |
| 358 | momentum126__rolling_news_context21__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.217364 | -0.228207 | -0.00564386 | False |
| 359 | momentum126__rolling_news_context21__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.244885 | -0.22779 | -0.00702532 | False |
| 360 | momentum126__rolling_news_context21__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.20873 | -0.255611 | -0.0128734 | False |
| 361 | momentum126__rolling_news_context21__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.256289 | -0.222641 | 0.0107157 | False |
| 362 | momentum126__rolling_news_context21__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.297547 | -0.217152 | 0.0187881 | False |
| 363 | momentum126__rolling_news_context21__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.274201 | -0.241847 | 0.00747083 | False |
| 364 | momentum126__rolling_news_direct21__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.242524 | -0.226368 | 0.00605248 | False |
| 365 | momentum126__rolling_news_direct21__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.283813 | -0.218141 | 0.0115856 | False |
| 366 | momentum126__rolling_news_direct21__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.266989 | -0.242228 | 0.00848036 | False |
| 367 | momentum126__rolling_news_direct21__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.216045 | -0.236311 | 0.00140228 | False |
| 368 | momentum126__rolling_news_direct21__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.24442 | -0.236229 | 0.00352887 | False |
| 369 | momentum126__rolling_news_direct21__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.227141 | -0.259026 | -0.00577054 | False |
| 370 | momentum126__rolling_news_direct21__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.260691 | -0.220947 | 0.0142508 | False |
| 371 | momentum126__rolling_news_direct21__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.304718 | -0.213225 | 0.0226479 | False |
| 372 | momentum126__rolling_news_direct21__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.276323 | -0.242146 | 0.00790606 | False |
| 373 | momentum126__semantic_context_h21_a1000__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.238579 | -0.23097 | 0.00488259 | False |
| 374 | momentum126__semantic_context_h21_a1000__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.292014 | -0.221828 | 0.00660392 | False |
| 375 | momentum126__semantic_context_h21_a1000__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.280807 | -0.260175 | 0.00256831 | False |
| 376 | momentum126__semantic_context_h21_a1000__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.210324 | -0.241666 | 0.00221913 | False |
| 377 | momentum126__semantic_context_h21_a1000__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.247755 | -0.246376 | 0.00714454 | False |
| 378 | momentum126__semantic_context_h21_a1000__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.250901 | -0.283023 | 0.0019726 | False |
| 379 | momentum126__semantic_context_h21_a1000__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.253623 | -0.223064 | 0.0108563 | False |
| 380 | momentum126__semantic_context_h21_a1000__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.294165 | -0.218074 | 0.0172734 | False |
| 381 | momentum126__semantic_context_h21_a1000__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.286917 | -0.241231 | 0.00897722 | False |
| 382 | momentum126__semantic_direct_h21_a1000__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.251156 | -0.228078 | 0.0105867 | False |
| 383 | momentum126__semantic_direct_h21_a1000__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.287738 | -0.228058 | 0.0172185 | False |
| 384 | momentum126__semantic_direct_h21_a1000__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.311807 | -0.250088 | 0.0103493 | False |
| 385 | momentum126__semantic_direct_h21_a1000__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.210584 | -0.244972 | 0.00396988 | False |
| 386 | momentum126__semantic_direct_h21_a1000__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.24492 | -0.244445 | 0.00673466 | False |
| 387 | momentum126__semantic_direct_h21_a1000__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.269045 | -0.271914 | 0.00395098 | False |
| 388 | momentum126__semantic_direct_h21_a1000__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.257666 | -0.222741 | 0.0135538 | False |
| 389 | momentum126__semantic_direct_h21_a1000__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.298959 | -0.219213 | 0.0217676 | False |
| 390 | momentum126__semantic_direct_h21_a1000__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.281882 | -0.239168 | 0.00732586 | False |
| 391 | momentum126__semantic_residual25__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.257072 | -0.222116 | 0.00995963 | False |
| 392 | momentum126__semantic_residual25__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.303151 | -0.214954 | 0.0217154 | False |
| 393 | momentum126__semantic_residual25__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.319666 | -0.234923 | 0.017909 | False |
| 394 | momentum126__semantic_residual50__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.250351 | -0.215171 | 0.00444013 | False |
| 395 | momentum126__semantic_residual50__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.299633 | -0.205448 | 0.0147985 | False |
| 396 | momentum126__semantic_residual50__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.335141 | -0.235171 | 0.0184327 | False |
| 397 | momentum63__learned_gate__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.00500635 | -0.311087 | -0.018297 | False |
| 398 | momentum63__learned_gate__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.0705061 | -0.354213 | -0.027381 | False |
| 399 | momentum63__learned_gate__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.164336 | -0.318185 | 0.0229483 | False |
| 400 | momentum63__rolling_news_context21__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0565398 | -0.276485 | -0.019179 | False |
| 401 | momentum63__rolling_news_context21__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.0115964 | -0.303703 | -0.0271993 | False |
| 402 | momentum63__rolling_news_context21__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.162463 | -0.27631 | 0.0197864 | False |
| 403 | momentum63__rolling_news_context21__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0390013 | -0.272345 | -0.0271136 | False |
| 404 | momentum63__rolling_news_context21__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.0222714 | -0.297655 | -0.0423947 | False |
| 405 | momentum63__rolling_news_context21__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0864578 | -0.290173 | -0.00821599 | False |
| 406 | momentum63__rolling_news_context21__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0765556 | -0.275789 | -0.00801241 | False |
| 407 | momentum63__rolling_news_context21__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.0571068 | -0.291796 | -0.00691106 | False |
| 408 | momentum63__rolling_news_context21__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.194197 | -0.282002 | 0.0372864 | False |
| 409 | momentum63__rolling_news_direct21__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0600137 | -0.27556 | -0.0141307 | False |
| 410 | momentum63__rolling_news_direct21__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.0317747 | -0.297757 | -0.016361 | False |
| 411 | momentum63__rolling_news_direct21__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.145223 | -0.29002 | 0.0161596 | False |
| 412 | momentum63__rolling_news_direct21__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0397855 | -0.278004 | -0.0271432 | False |
| 413 | momentum63__rolling_news_direct21__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.010479 | -0.305478 | -0.0368389 | False |
| 414 | momentum63__rolling_news_direct21__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0728302 | -0.299156 | -0.0106676 | False |
| 415 | momentum63__rolling_news_direct21__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0767082 | -0.275149 | -0.0084617 | False |
| 416 | momentum63__rolling_news_direct21__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.0622128 | -0.289612 | -0.00560996 | False |
| 417 | momentum63__rolling_news_direct21__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.181712 | -0.286431 | 0.0329794 | False |
| 418 | momentum63__semantic_context_h21_a1000__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0468577 | -0.292648 | -0.0144632 | False |
| 419 | momentum63__semantic_context_h21_a1000__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.00156064 | -0.322119 | -0.0189269 | False |
| 420 | momentum63__semantic_context_h21_a1000__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.211753 | -0.289799 | 0.0421066 | False |
| 421 | momentum63__semantic_context_h21_a1000__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.00500635 | -0.311087 | -0.0176184 | False |
| 422 | momentum63__semantic_context_h21_a1000__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.0705061 | -0.354213 | -0.0281375 | False |
| 423 | momentum63__semantic_context_h21_a1000__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.164336 | -0.318185 | 0.020857 | False |
| 424 | momentum63__semantic_context_h21_a1000__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0736558 | -0.279876 | -0.00958752 | False |
| 425 | momentum63__semantic_context_h21_a1000__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.0552989 | -0.296201 | -0.00725825 | False |
| 426 | momentum63__semantic_context_h21_a1000__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.209121 | -0.282383 | 0.0424132 | False |
| 427 | momentum63__semantic_direct_h21_a1000__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0532472 | -0.291557 | -0.0140244 | False |
| 428 | momentum63__semantic_direct_h21_a1000__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.00253742 | -0.327219 | -0.0152193 | False |
| 429 | momentum63__semantic_direct_h21_a1000__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.181446 | -0.295551 | 0.0274886 | False |
| 430 | momentum63__semantic_direct_h21_a1000__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0297279 | -0.302562 | -0.0155367 | False |
| 431 | momentum63__semantic_direct_h21_a1000__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.0290509 | -0.339679 | -0.0163852 | False |
| 432 | momentum63__semantic_direct_h21_a1000__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.161841 | -0.314771 | 0.0205358 | False |
| 433 | momentum63__semantic_direct_h21_a1000__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0724562 | -0.281429 | -0.0109538 | False |
| 434 | momentum63__semantic_direct_h21_a1000__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.0538274 | -0.298336 | -0.00769832 | False |
| 435 | momentum63__semantic_direct_h21_a1000__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.208093 | -0.28147 | 0.0406733 | False |
| 436 | momentum63__semantic_residual25__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0661872 | -0.275903 | -0.0130439 | False |
| 437 | momentum63__semantic_residual25__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.0410419 | -0.292729 | -0.00861706 | False |
| 438 | momentum63__semantic_residual25__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.20277 | -0.278628 | 0.0399903 | False |
| 439 | momentum63__semantic_residual50__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0552679 | -0.274537 | -0.0187151 | False |
| 440 | momentum63__semantic_residual50__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.0321184 | -0.294105 | -0.0202561 | False |
| 441 | momentum63__semantic_residual50__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.2069 | -0.268193 | 0.0397934 | False |
| 442 | rolling_price_rank21__learned_gate__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.106933 | -0.301487 | -0.0230372 | False |
| 443 | rolling_price_rank21__learned_gate__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.065251 | -0.34709 | -0.0368867 | False |
| 444 | rolling_price_rank21__learned_gate__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0737218 | -0.324243 | -0.0354344 | False |
| 445 | rolling_price_rank21__rolling_news_context21__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.13913 | -0.275845 | -0.0327631 | False |
| 446 | rolling_price_rank21__rolling_news_context21__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.127945 | -0.300641 | -0.0551589 | False |
| 447 | rolling_price_rank21__rolling_news_context21__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0709683 | -0.304459 | -0.0346285 | False |
| 448 | rolling_price_rank21__rolling_news_context21__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.15006 | -0.262172 | -0.033169 | False |
| 449 | rolling_price_rank21__rolling_news_context21__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.152551 | -0.278166 | -0.0453783 | False |
| 450 | rolling_price_rank21__rolling_news_context21__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0111656 | -0.313789 | -0.0528838 | False |
| 451 | rolling_price_rank21__rolling_news_context21__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.14337 | -0.277872 | -0.0338485 | False |
| 452 | rolling_price_rank21__rolling_news_context21__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.0990486 | -0.310635 | -0.0610854 | False |
| 453 | rolling_price_rank21__rolling_news_context21__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0786779 | -0.309944 | -0.036376 | False |
| 454 | rolling_price_rank21__rolling_news_direct21__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.15539 | -0.274532 | -0.0262045 | False |
| 455 | rolling_price_rank21__rolling_news_direct21__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.146982 | -0.302656 | -0.0438687 | False |
| 456 | rolling_price_rank21__rolling_news_direct21__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0604255 | -0.315148 | -0.0376778 | False |
| 457 | rolling_price_rank21__rolling_news_direct21__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.168971 | -0.26489 | -0.023781 | False |
| 458 | rolling_price_rank21__rolling_news_direct21__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.198802 | -0.281597 | -0.0294181 | False |
| 459 | rolling_price_rank21__rolling_news_direct21__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0126018 | -0.324697 | -0.0538806 | False |
| 460 | rolling_price_rank21__rolling_news_direct21__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.141067 | -0.280304 | -0.0334171 | False |
| 461 | rolling_price_rank21__rolling_news_direct21__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.0987682 | -0.316662 | -0.0570481 | False |
| 462 | rolling_price_rank21__rolling_news_direct21__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0675512 | -0.313467 | -0.0395827 | False |
| 463 | rolling_price_rank21__semantic_context_h21_a1000__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.128721 | -0.291435 | -0.0221484 | False |
| 464 | rolling_price_rank21__semantic_context_h21_a1000__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.094414 | -0.329731 | -0.0407605 | False |
| 465 | rolling_price_rank21__semantic_context_h21_a1000__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0874569 | -0.311633 | -0.0270034 | False |
| 466 | rolling_price_rank21__semantic_context_h21_a1000__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.106933 | -0.301487 | -0.00965603 | False |
| 467 | rolling_price_rank21__semantic_context_h21_a1000__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.065251 | -0.34709 | -0.0084541 | False |
| 468 | rolling_price_rank21__semantic_context_h21_a1000__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0737218 | -0.324243 | -0.0242724 | False |
| 469 | rolling_price_rank21__semantic_context_h21_a1000__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.134987 | -0.284369 | -0.0323904 | False |
| 470 | rolling_price_rank21__semantic_context_h21_a1000__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.0918801 | -0.320034 | -0.0548249 | False |
| 471 | rolling_price_rank21__semantic_context_h21_a1000__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0887478 | -0.310311 | -0.0342463 | False |
| 472 | rolling_price_rank21__semantic_direct_h21_a1000__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.142401 | -0.292535 | -0.0279807 | False |
| 473 | rolling_price_rank21__semantic_direct_h21_a1000__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.122359 | -0.330114 | -0.0512567 | False |
| 474 | rolling_price_rank21__semantic_direct_h21_a1000__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.084565 | -0.321552 | -0.0310267 | False |
| 475 | rolling_price_rank21__semantic_direct_h21_a1000__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.131647 | -0.300557 | -0.0303772 | False |
| 476 | rolling_price_rank21__semantic_direct_h21_a1000__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.101843 | -0.344922 | -0.0521513 | False |
| 477 | rolling_price_rank21__semantic_direct_h21_a1000__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0330389 | -0.348245 | -0.0452608 | False |
| 478 | rolling_price_rank21__semantic_direct_h21_a1000__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.14024 | -0.283435 | -0.0360868 | False |
| 479 | rolling_price_rank21__semantic_direct_h21_a1000__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.104661 | -0.31682 | -0.0597068 | False |
| 480 | rolling_price_rank21__semantic_direct_h21_a1000__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0917916 | -0.309633 | -0.0344132 | False |
| 481 | rolling_price_rank21__semantic_residual25__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.152782 | -0.277166 | -0.0350361 | False |
| 482 | rolling_price_rank21__semantic_residual25__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.132912 | -0.312282 | -0.0603469 | False |
| 483 | rolling_price_rank21__semantic_residual25__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0914773 | -0.307317 | -0.034543 | False |
| 484 | rolling_price_rank21__semantic_residual50__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.152467 | -0.282792 | -0.0383041 | False |
| 485 | rolling_price_rank21__semantic_residual50__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.149895 | -0.313365 | -0.0622232 | False |
| 486 | rolling_price_rank21__semantic_residual50__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0896172 | -0.313713 | -0.0347902 | False |
| 487 | learned_ensemble21__sentiment_context_h21_a100__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0274147 | -0.385743 | -0.0819598 | False |
| 488 | learned_ensemble21__sentiment_context_h21_a100__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.10421 | -0.438402 | -0.120325 | False |
| 489 | learned_ensemble21__sentiment_context_h21_a100__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.11527 | -0.431747 | -0.126879 | False |
| 490 | learned_ensemble21__sentiment_context_h21_a100__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0152655 | -0.374947 | -0.0762524 | False |
| 491 | learned_ensemble21__sentiment_context_h21_a100__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.0438044 | -0.420648 | -0.109649 | False |
| 492 | learned_ensemble21__sentiment_context_h21_a100__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.106952 | -0.442214 | -0.137317 | False |
| 493 | learned_ensemble21__sentiment_context_h21_a100__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0455475 | -0.391246 | -0.0830553 | False |
| 494 | learned_ensemble21__sentiment_context_h21_a100__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.126632 | -0.450219 | -0.122443 | False |
| 495 | learned_ensemble21__sentiment_context_h21_a100__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.121836 | -0.432687 | -0.12648 | False |
| 496 | learned_ensemble21__tfidf_direct_h21__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0309379 | -0.392437 | -0.0877933 | False |
| 497 | learned_ensemble21__tfidf_direct_h21__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.106516 | -0.447693 | -0.13046 | False |
| 498 | learned_ensemble21__tfidf_direct_h21__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.131601 | -0.436138 | -0.120031 | False |
| 499 | learned_ensemble21__tfidf_direct_h21__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0108027 | -0.390653 | -0.0841328 | False |
| 500 | learned_ensemble21__tfidf_direct_h21__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.0679915 | -0.44395 | -0.126018 | False |
| 501 | learned_ensemble21__tfidf_direct_h21__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.143127 | -0.436689 | -0.118485 | False |
| 502 | learned_ensemble21__tfidf_direct_h21__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | -0.0486112 | -0.390649 | -0.0853277 | False |
| 503 | learned_ensemble21__tfidf_direct_h21__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.126379 | -0.444518 | -0.125909 | False |
| 504 | learned_ensemble21__tfidf_direct_h21__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | -0.147104 | -0.439144 | -0.133947 | False |
| 505 | momentum126__sentiment_context_h21_a100__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.239661 | -0.223428 | 0.00815965 | False |
| 506 | momentum126__sentiment_context_h21_a100__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.274281 | -0.217757 | 0.0172097 | False |
| 507 | momentum126__sentiment_context_h21_a100__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.30374 | -0.229615 | 0.0139136 | False |
| 508 | momentum126__sentiment_context_h21_a100__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.236489 | -0.216129 | 0.00772597 | False |
| 509 | momentum126__sentiment_context_h21_a100__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.271753 | -0.2098 | 0.0142386 | False |
| 510 | momentum126__sentiment_context_h21_a100__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.305882 | -0.232356 | 0.0116739 | False |
| 511 | momentum126__sentiment_context_h21_a100__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.254071 | -0.222856 | 0.0118866 | False |
| 512 | momentum126__sentiment_context_h21_a100__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.296106 | -0.216495 | 0.0213432 | False |
| 513 | momentum126__sentiment_context_h21_a100__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.291354 | -0.235903 | 0.0102249 | False |
| 514 | momentum126__tfidf_direct_h21__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.234161 | -0.236005 | 0.00525353 | False |
| 515 | momentum126__tfidf_direct_h21__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.266396 | -0.238436 | 0.00648413 | False |
| 516 | momentum126__tfidf_direct_h21__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.284735 | -0.250403 | 0.0115521 | False |
| 517 | momentum126__tfidf_direct_h21__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.191095 | -0.253077 | -0.00148714 | False |
| 518 | momentum126__tfidf_direct_h21__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.198073 | -0.268045 | -0.00488572 | False |
| 519 | momentum126__tfidf_direct_h21__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.198849 | -0.283349 | 0.000493643 | False |
| 520 | momentum126__tfidf_direct_h21__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.25328 | -0.224079 | 0.0121962 | False |
| 521 | momentum126__tfidf_direct_h21__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.297546 | -0.219226 | 0.0201669 | False |
| 522 | momentum126__tfidf_direct_h21__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.278821 | -0.244216 | 0.00854267 | False |
| 523 | momentum63__sentiment_context_h21_a100__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.067074 | -0.281073 | -0.00711845 | False |
| 524 | momentum63__sentiment_context_h21_a100__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.0287297 | -0.304123 | -0.0030335 | False |
| 525 | momentum63__sentiment_context_h21_a100__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.20147 | -0.27686 | 0.0425932 | False |
| 526 | momentum63__sentiment_context_h21_a100__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0481962 | -0.281674 | -0.00320975 | False |
| 527 | momentum63__sentiment_context_h21_a100__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.0116324 | -0.313537 | 0.00217497 | False |
| 528 | momentum63__sentiment_context_h21_a100__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.218351 | -0.262541 | 0.0381254 | False |
| 529 | momentum63__sentiment_context_h21_a100__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0728058 | -0.277298 | -0.00707471 | False |
| 530 | momentum63__sentiment_context_h21_a100__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.0486532 | -0.294188 | -0.00172216 | False |
| 531 | momentum63__sentiment_context_h21_a100__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.206027 | -0.278881 | 0.0430502 | False |
| 532 | momentum63__tfidf_direct_h21__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0431142 | -0.294454 | -0.0134392 | False |
| 533 | momentum63__tfidf_direct_h21__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.0119422 | -0.323957 | -0.015358 | False |
| 534 | momentum63__tfidf_direct_h21__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.195238 | -0.284331 | 0.0357525 | False |
| 535 | momentum63__tfidf_direct_h21__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.00180136 | -0.312546 | -0.019089 | False |
| 536 | momentum63__tfidf_direct_h21__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | -0.065694 | -0.345564 | -0.029133 | False |
| 537 | momentum63__tfidf_direct_h21__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.15521 | -0.30204 | 0.0266783 | False |
| 538 | momentum63__tfidf_direct_h21__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.0730156 | -0.279429 | -0.0100317 | False |
| 539 | momentum63__tfidf_direct_h21__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.0500862 | -0.296616 | -0.00666881 | False |
| 540 | momentum63__tfidf_direct_h21__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.195606 | -0.283469 | 0.0387995 | False |
| 541 | rolling_price_rank21__sentiment_context_h21_a100__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.137224 | -0.283768 | -0.0323017 | False |
| 542 | rolling_price_rank21__sentiment_context_h21_a100__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.104166 | -0.322414 | -0.0640056 | False |
| 543 | rolling_price_rank21__sentiment_context_h21_a100__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0881305 | -0.321439 | -0.0362361 | False |
| 544 | rolling_price_rank21__sentiment_context_h21_a100__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.141178 | -0.283991 | -0.0257146 | False |
| 545 | rolling_price_rank21__sentiment_context_h21_a100__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.124213 | -0.316193 | -0.0509277 | False |
| 546 | rolling_price_rank21__sentiment_context_h21_a100__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0626482 | -0.32485 | -0.050339 | False |
| 547 | rolling_price_rank21__sentiment_context_h21_a100__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.141179 | -0.281131 | -0.0341693 | False |
| 548 | rolling_price_rank21__sentiment_context_h21_a100__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.100631 | -0.315437 | -0.0606785 | False |
| 549 | rolling_price_rank21__sentiment_context_h21_a100__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0848323 | -0.317162 | -0.0388096 | False |
| 550 | rolling_price_rank21__tfidf_direct_h21__news15__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.143668 | -0.285959 | -0.0295272 | False |
| 551 | rolling_price_rank21__tfidf_direct_h21__news15__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.108624 | -0.320943 | -0.0461561 | False |
| 552 | rolling_price_rank21__tfidf_direct_h21__news15__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0729943 | -0.306639 | -0.0365484 | False |
| 553 | rolling_price_rank21__tfidf_direct_h21__news30__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.143792 | -0.290188 | -0.0319421 | False |
| 554 | rolling_price_rank21__tfidf_direct_h21__news30__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.13258 | -0.319216 | -0.0466292 | False |
| 555 | rolling_price_rank21__tfidf_direct_h21__news30__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 5.38132e-05 | -0.33133 | -0.0516022 | False |
| 556 | rolling_price_rank21__tfidf_direct_h21__news5__p00 | fusion | 1 | 21 | 0.1 | none | 10 | 0.142664 | -0.281951 | -0.0345472 | False |
| 557 | rolling_price_rank21__tfidf_direct_h21__news5__p01 | fusion | 2 | 21 | 0.1 | none | 10 | 0.102855 | -0.316408 | -0.0581303 | False |
| 558 | rolling_price_rank21__tfidf_direct_h21__news5__p02 | fusion | 2 | 5 | 0.1 | none | 10 | 0.0845244 | -0.309109 | -0.0355403 | False |


## Appendix M — Selected development candidates


Source: [results/improvement/selected_development_results.csv](results/improvement/selected_development_results.csv). Rows: 2. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| role | model_name | seen_2022_2023_net_return | seen_2022_2023_max_drawdown | seen_2022_2023_total_costs | selection_score |
| --- | --- | --- | --- | --- | --- |
| robust_primary | momentum63__sentiment_context_h21_a100__news5 | 0.206027 | -0.278881 | 3979.34 | 0.0430502 |
| seen_period_champion | momentum126__semantic_residual50 | 0.335141 | -0.235171 | 3201.44 | 0.0184327 |


## Appendix N — Later confirmation portfolio results


Source: [results/improvement/confirmation_portfolio_metrics.csv](results/improvement/confirmation_portfolio_metrics.csv). Rows: 7. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| role | net_return | max_drawdown | total_costs | sessions | excess_equal_monthly_pp | excess_spy_pp | daily_excess_ci_low | daily_excess_ci_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| equal_monthly_net | 0.164674 | -0.0715495 | 125.15 | 104 |  |  |  |  |
| equal_buyhold_net | 0.159059 | -0.0768531 | 99.9001 | 104 |  |  |  |  |
| spy_gross | 0.145247 |  |  |  |  |  |  |  |
| robust_primary | 0.149774 | -0.139351 | 1000.2 | 104 | -1.49004 | 0.452618 | -0.138173 | 0.108941 |
| robust_primary_price_ablation | 0.141559 | -0.140071 | 987.94 | 104 |  |  |  |  |
| seen_period_champion | 0.158409 | -0.153193 | 932.425 | 104 | -0.626473 | 1.31619 | -0.165678 | 0.150049 |
| seen_period_champion_price_ablation | 0.156212 | -0.153242 | 787.621 | 104 |  |  |  |  |


## Appendix O — News contribution under identical allocation


Source: [results/improvement/news_incremental_contribution.csv](results/improvement/news_incremental_contribution.csv). Rows: 4. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| role | period | fusion_return | price_ablation_return | news_increment_pp |
| --- | --- | --- | --- | --- |
| robust_primary | seen_2022_2023 | 0.206027 | 0.205682 | 0.034509 |
| seen_period_champion | seen_2022_2023 | 0.335141 | 0.28164 | 5.35007 |
| robust_primary | later_confirmation | 0.149774 | 0.141559 | 0.821477 |
| seen_period_champion | later_confirmation | 0.158409 | 0.156212 | 0.219762 |


## Appendix P — Seen ranking and daily-excess uncertainty


Source: [results/improvement/selected_seen_uncertainty.csv](results/improvement/selected_seen_uncertainty.csv). Rows: 2. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| role | population | rank | rank_ci_low | rank_ci_high | mean_daily_excess_pp | daily_excess_ci_low | daily_excess_ci_high | vs_spy_mean_daily_excess_pp | vs_spy_daily_excess_ci_low | vs_spy_daily_excess_ci_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| robust_primary | seen_2022_2023 | -0.0228944 | -0.108104 | 0.0637776 | 0.00485761 | -0.0548391 | 0.0671329 | 0.0342792 | -0.0333355 | 0.108544 |
| seen_period_champion | seen_2022_2023 | 0.0309546 | -0.049841 | 0.112161 | 0.0246393 | -0.0425439 | 0.0940663 | 0.0540609 | -0.0180223 | 0.13667 |


## Appendix Q — Later ranking uncertainty


Source: [results/improvement/confirmation_rank_metrics.csv](results/improvement/confirmation_rank_metrics.csv). Rows: 2. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| role | mean_daily_rank | rank_ci_low | rank_ci_high | company_days |
| --- | --- | --- | --- | --- |
| robust_primary | -0.0244079 | -0.228052 | 0.153061 | 4200 |
| seen_period_champion | -0.107622 | -0.287184 | 0.0376539 | 4200 |


## Appendix R — All 40 shuffled-correction controls


Source: [results/improvement/news_correction_placebos.csv](results/improvement/news_correction_placebos.csv). Rows: 40. Blank cells mean unavailable/not applicable. Numerical values are rounded here; source files preserve precision.


| role | seed | net_return | observed_fusion_return | definition |
| --- | --- | --- | --- | --- |
| robust_primary | 0 | 0.193548 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 1 | 0.183438 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 2 | 0.20338 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 3 | 0.201771 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 4 | 0.192114 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 5 | 0.206529 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 6 | 0.218689 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 7 | 0.215184 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 8 | 0.203415 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 9 | 0.194343 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 10 | 0.208405 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 11 | 0.198582 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 12 | 0.206924 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 13 | 0.194562 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 14 | 0.200165 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 15 | 0.204226 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 16 | 0.197294 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 17 | 0.21374 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 18 | 0.201863 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| robust_primary | 19 | 0.199849 | 0.206027 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 0 | 0.208737 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 1 | 0.244895 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 2 | 0.303473 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 3 | 0.258548 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 4 | 0.282867 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 5 | 0.249851 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 6 | 0.29537 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 7 | 0.201944 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 8 | 0.17243 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 9 | 0.232979 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 10 | 0.201631 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 11 | 0.250801 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 12 | 0.22838 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 13 | 0.259367 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 14 | 0.180185 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 15 | 0.245084 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 16 | 0.262465 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 17 | 0.228559 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 18 | 0.233378 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |
| seen_period_champion | 19 | 0.241977 | 0.335141 | within-date shuffled news-derived correction; exploratory, not a causal test |


## Appendix S — Original complete build log


Source: [docs/BUILD_LOG.md](docs/BUILD_LOG.md). Historical reserved-test statements below describe that earlier stage, not current test status.


````markdown
# BullsEye completion log

This log records the final system build. Machine-readable execution events are
written to `results/final_system/events.jsonl`; every development candidate and
its measured effect is written to `validation_experiments.csv`.

## Starting point: December 6, 2026

- Base: `integration/test-full-pipeline`, commit `0b320f1`.
- Working branch: `completion/full-system`.
- Existing real price results and historical experiments are preserved.
- Initial checks: 4 price tests, 4 fusion tests, and 13 simulator tests passed.
- The current news audit passed exact-grid, accepted-link, and five-session
  timing checks. 2021 has body coverage on 9,679 of 12,600 grid rows before
  target-boundary exclusions. Coverage is partial, not complete.
- No implemented news model, real news forecasts, final test comparison,
  dashboard, or final report was present in the integrated branch.

## Bounded experiment plan, before final testing

- Price: zero and scaled recent-trend controls, regularized price regressions
  with training-only scaling and company/SPY features. Preserve the older
  XGBoost/LSTM results as validation-only historical experiments.
- News: training-only TF-IDF vocabulary plus Ridge; frozen pretrained
  ProsusAI/finbert sentiment aggregated across eligible headlines plus Ridge.
- Fusion: equal averaging, a small predefined validation weight grid, an
  eight-unit neural combiner, and an eight-unit changing-weight gate. Learned
  combiners fit earlier-to-later out-of-fold forecasts from July-December 2020;
  each fold excludes training outcomes ending on or after its start date.
- Use only development outcomes to select models, weights, and trade settings.
- Freeze selected settings and hashes before evaluating 2022-2023 outcomes.
- Compare both the same news-covered company-days and the entire price grid
  with an explicit price fallback. Missing news is not a neutral sentiment.
- No promise of predictive or portfolio improvement. Negative findings remain
  findings and will be reported.

## Data and scope decisions

- Use the existing frozen, audited Yahoo-derived 2017-2023 price rebuild.
  It includes SPY inputs, entry/exit dates, and raw-source hashes. It is distinct
  from the original 2020-2026 wide CSV; no 2024-2026 rows enter this experiment.
- Headlines are the qualitative input. Article bodies establish eligibility but
  are not passed to the headline models. Duplicate normalized headlines are
  removed within each company-day window.
- FinBERT is an existing sentiment model, not a model trained from scratch here.
  The project trains the downstream return regressions and fusion selection.
- Price training may use 2017-2020; news training begins in 2020. Both use the
  same prediction target and evaluation keys; unequal available histories will
  be disclosed. 2021 is development data and has been examined repeatedly.
- Final 2022-2023 models are refit through 2021 with completed outcomes only.
- Dashboard is historical replay, not a live trading service.

## Implementation issues and resolutions

- Initial preparation reached the first result export before creating its
  directory. Added explicit output-directory initialization and reran preparation.
- A combined pytest collection exposed the pre-existing duplicate test module
  names. Use `--import-mode=importlib` for root-level collection.
- FinBERT initially failed because the machine's inherited torchvision 0.24.1
  was incompatible with torch 2.10. Installed matching torchvision 0.25.0+cu128
  inside this project's virtual environment; global packages were left intact.

## First measured validation pass

- All 96,338 distinct usable headlines were scored in about 49 seconds on the
  RTX 4060 GPU, using frozen FinBERT weights and a pinned model revision.
- Initial 2021 daily correlations: price Ridge +0.00172, TF-IDF +0.01170,
  FinBERT regression +0.01031 on their appropriate full/matched populations.
- Weighted fusion +0.00428 on the full grid; neural fusion -0.00280; gate
  +0.00366. All nominal 95% rank intervals included zero.
- Before any final test was opened, added two shallow XGBoost candidates (20
  and 60 rounds) so the final price branch also compares the existing boosted
  model family. Kept the initial metrics and experiment table under
  `results/final_system/development_round1/`. This is validation-driven
  development, not a new held-out test or evidence of a significant gain.

## Completed model experiment

- Final validation search: 18 candidates/control rows (5 price, 6 news, 3 fixed
  fusion weights, neural fusion, changing-weight gate, and 2 controls).
- Selected price: depth-two XGBoost, 20 trees; 2021 full-grid rank +0.01379.
- Selected news: TF-IDF Ridge, alpha 10; 2021 matched-news rank +0.01170.
- FinBERT Ridge alpha 10: 2021 matched-news rank +0.01031.
- Learned fusion fitted 4,200 purged out-of-fold 2020 examples. Both neural
  networks use 8 tanh units and 200 Adam epochs. Neural fusion led the fusion
  candidates on full-universe validation and was frozen as the combined model.
- Trade threshold selected only on validation: +/-0.10 percentage points; 10%
  purchase cap; 10 buy candidates per rebalance; 10 bps per side; $100,000 start.
- Frozen config hash:
  `731ea64d84bc53f3af86054474a0efd0b571578a44df13ff1c6d4de243d0229e`.
- 24,800 test forecasts across 496 dates were generated before opening targets.
  Final price/news training sets contain 61,729 / 17,228 examples respectively.
- Final full-grid rank: price -0.003165; selected combined -0.007467. All
  final nominal 95% rank intervals include zero. No model was reselected after
  these results. The gate's small positive test score does not justify switching.
- Final matched-news rows: 20,207; 81.5% of the full grid; median 41 companies
  per date. Uncovered rows use the exact price prediction.
- Combined-minus-price matched-news rank change: -0.008927, nominal paired
  95% interval [-0.075888, +0.060852]. No dependable improvement established.

## Completed portfolio and diagnostics

- Final replay net returns: combined 8.6061%, price 8.1057%, trend 15.0140%,
  zero 0%. Gross SPY reference 2.3251%; gross equal-weight reference 17.4284%.
- Combined replay: 756 trades, $533.34 modeled costs, largest fall 23.95%.
- Stored zero/10/20-bps cost sensitivity using the frozen strategy settings.
- Next-session execution and nonnegative cash/holdings checks passed.
- Daily price replay reproduces 24,533 development targets to a maximum
  difference of 0.000161 pp; ordinary AAPL/TSLA/NVDA/GE splits checked.
- Saved model inference reproduces exported forecasts; saved metrics recompute
  correctly. The 28 pipeline/simulator tests passed. Dashboard AppTest checked
  both periods, date/company changes, and comparison populations without errors.
- Visual browser review confirmed the real ranking and portfolio views. No
  synthetic forecasts enter the completed research tables.
- Qualitative review found broad headlines associated with target-company body
  mentions (e.g. competitor/industry stories). This is documented as a limitation,
  not silently cleaned after inspecting the final test. Structural link acceptance
  does not establish target-company sentiment relevance.
- The gate weights are not monotonic in headline count. Price forecasts are
  highly compressed and nearly always positive. The report includes these
  observations, monthly variability, and the largest errors.

## Deliverables

- Streamlit historical dashboard backed by real saved output.
- Eight-page academic final report with architecture, result tables, uncertainty
  plots, portfolio curves, failure analysis, and IEEE references; editable source.
- Compressed frozen price snapshots, model artifacts, cached asset exports,
  input/output hashes, experiment catalog, and reproduction instructions.
- A separate rebuild reproduced all 87,029 examples with the exact frozen
  SHA-256 hash. The command runner also resumed the final study without
  retraining or reopening the test. Review cases cover ordinary, after-close,
  midnight, holiday, split, no-news, duplicate, target, and split-boundary inputs.
- Binary Git attributes protect PDF, PNG, Parquet, joblib, and compressed
  snapshot bytes from Windows newline conversion.
- Optional proposal components not implemented: full-text/attention news encoder,
  industry-specific entity learning, FinBERT fine-tuning, live news and live trading.
  The report describes the implemented scope directly.
- A 27.9 MB portable submission archive includes the report, code, results,
  model artifacts, frozen price sources, and dashboard assets. It excludes API
  keys and private caches. Extracted-copy AppTest loaded both validation and
  test views with zero exceptions and no local daily-price cache. Archive
  integrity passed. Regenerate it with `python -m bullseye.submission`.

````


## Appendix T — Improvement plan written before confirmation


Source: [docs/IMPROVEMENT_PLAN.md](docs/IMPROVEMENT_PLAN.md). Historical reserved-test statements below describe that earlier stage, not current test status.


````markdown
# BullsEye improvement round

The original complete system is preserved at commit `910cdfe` and branch
`completion/full-system`. All new code and outputs live on
`improvement/robust-multimodal`, under `improvement/` and `results/improvement/`.

## Objective and evidence rules

Try to improve both prediction and net long-only portfolio performance relative
to SPY and equal amounts in the 50 companies. Improvement is not guaranteed.
The original 2022-2023 test is now **seen development data**. New comparisons on
those years are exploratory and will never be relabeled independent tests.
Investigate a later news source for a new confirmation period. If none is
usable, clearly separate price-only later confirmation from multimodal
development results rather than inventing a held-out fusion result.

## Experiment families

1. Audit benchmark definitions and separate model skill from allocation effects.
   Compare daily-rebalanced equal weight and equal-dollar buy-and-hold; report
   both gross references and cost-matched versions. No leverage or shorts.
2. Increase usable earlier news from the already downloaded raw FNSPID archive.
   Improve company relevance, body context, duplicate handling, and recency.
3. Compare frozen semantic embeddings and company-specific FinBERT sentiment
   with the earlier TF-IDF and averaged-sentiment representations.
4. Improve price learning with longer lookbacks, market/peer context, rolling
   refits, cross-sectional targets, ranking objectives, and regularization.
5. Combine only chronological out-of-fold forecasts. Test residual correction,
   rank fusion, confidence gating, and a joint price/news learner.
6. Compare the old cash/threshold rule with fully invested benchmark-anchored
   tilts and risk-aware exposure. Attribute changes to model vs portfolio rules.
7. Select on earlier-to-later development windows, freeze a bounded shortlist,
   and assess robustness across years, seeds, companies, and transaction costs.

## Records and plots

Every attempted configuration records input hashes, training end/label purge,
seed, forecast keys, ranking/error, net return, drawdown, cost, and benchmark
excess. Save all predictions and daily equity curves. Produce a progression
plot that distinguishes validation selection from seen-period replay and fresh
confirmation. Show unsuccessful attempts, not just the best curve.

No Benzinga API credentials are configured in this checkout. Start with local
raw sources and a bounded public-dataset availability probe; do not silently
assume missing news is neutral sentiment or reuse news from a different date.

## Later confirmation period fixed from coverage only

A bounded 1 GiB range of the public `edaschau/financial_news` Yahoo archive
provided company-specific headlines and text for all 50 companies in each
complete month from May through September 2024. This was chosen from news
coverage counts without looking at stock outcomes. The primary new confirmation
period is **May 1-September 30, 2024**. April and October are partial archive
months. Later 2024-2025 price-only/fallback replays may be reported separately,
but must not be described as complete-news tests. Freeze the shortlist before
reading these later outcomes. A short later confirmation period is an honest
limitation; it is not evidence of long-term generalization by itself.

````


## Appendix U — Complete improvement log


Source: [docs/IMPROVEMENT_LOG.md](docs/IMPROVEMENT_LOG.md). Historical reserved-test statements below describe that earlier stage, not current test status.


````markdown
# Improvement experiment log

## What changed, before later confirmation

- Preserved the complete original system at `910cdfe` and on
  `completion/full-system`. No original result files were overwritten.
- Reclassified 2022-2023 as seen development data, since its outcomes were
  already inspected. A better replay on those dates is exploratory evidence.
- Extracted 81,220 company-tagged rows from the existing raw FNSPID external
  archive, including years 2010-2019. Earlier sources are often headline-only;
  unlike the original pipeline, missing bodies do not automatically discard a
  valid dated headline.
- Added older headline records from the previously downloaded ashraq source.
- No Benzinga key was configured. A public dataset index initially returned
  503; its available converted Parquet shards stopped in April 2019.
- A bounded range probe of the public Yahoo archive showed later records.
  Downloaded exactly 1 GiB, not the complete 24.3 GB CSV. Filtered by explicit
  company names, valid publication dates, and canonical source URLs. Source
  revision and byte-range hash are recorded.
- Chose May-September 2024 as the primary new confirmation interval because all
  50 companies had news in every full month. This decision used coverage only,
  before examining outcomes. Coverage remains incomplete on individual days.
- Combined sources: 268,379 article-company rows before conservative duplicate
  handling; 240,344 afterward; 368,163 distinct headline/context texts. Full
  source, filtering, and coverage counts are in machine-readable manifests.
- Company-specific context extracts nearby text around a company mention.
  Direct-headline, context, and unfiltered-headline representations are distinct
  comparisons. Headline sentiment is not assumed to describe every body mention.
- Semantic features use frozen MiniLM embeddings; sentiment uses pinned frozen
  FinBERT. These retrospectively applied pretrained encoders are not claimed to
  have been deployable in 2010. The new confirmation dates postdate their release.

## Quantitative work

- Extended price input history and engineered 51 features, including longer
  relative trends, volatility, market state, and peer comparisons. Source
  adjustment overlap was checked. Normalized volume is not used in price fits.
- Tested 22 specifications across annual earlier-to-later folds for 2020-2023:
  six simple controls, six Ridge settings, four boosted regressions, two grouped
  ranking learners, two histogram learners, and two extra-tree models.
- Compared 5-session and 21-session targets explicitly; they are not mixed in
  ranking tables. Stronger regularization and date-centered targets reduce the
  old model's always-positive mean forecasts. Models train on completed outcomes.
- Retained failed and successful candidates, forecasts, training sizes, seeds,
  dates, and scores. Pure price models were also tested under 12 allocation
  policies, making 264 model/allocation trials.

## Portfolio controls and initial findings

- The old 17.4% equal-weight reference rebalanced daily; it was not an initial
  equal-dollar buy-and-hold portfolio. Both definitions are now reported.
- On 2022-2023, initial equal-dollar buy-and-hold returned about 12.7% net;
  equal-weight monthly rebalancing returned 18.2% net; the old gross daily
  reference was reproduced at 17.4284%. SPY gross was reproduced at 2.3251%.
- New allocation uses fully invested rank tilts, a 10% cap, fractional adjusted
  units, next-session opens, and 10 bps per side. Cash/risk filters are separate
  ablations. No short selling, negative holdings, or borrowing is permitted.
- A six-month trend ranking with strong monthly tilts reached about 30.0% net
  on the seen target period. A three-month trend with weekly tilts was stronger
  under the four-year robustness criterion. Neither is yet an independent finding
  or evidence that news helped. Learned price models generally remained weak.

## Implementation problems and fixes

- Corrected a Pandas 3 read-only boolean-mask error before resuming cached price
  trials. No completed trial had to be discarded or selectively rerun.
- Replaced slow per-article timestamp parsing and per-window index lookups with
  vectorized conservative calendar assignment and joins. An accidental duplicate
  preparation process was stopped; one complete preparation produced the cache.
- New portfolio tests verify tied-rank equality, feasible caps, nonnegative
  positions, next-open execution, costs, and equal buy-and-hold behavior.

Further machine-readable attempts and exact measurements are retained in
`results/improvement/events.jsonl`, per-candidate JSON, experiment CSVs, and
saved daily curves. Portfolio improvements will be separated from ranking
improvements, and news's incremental contribution will be measured directly.

## Shortlist locked before later outcomes

- Completed 25 quantitative specifications, 20 news specifications, two early
  fusion learners, and 84 late-fusion variants. The 300 price-allocation and
  258 fusion-allocation configurations are development comparisons, not 558
  independent statistical discoveries.
- Quarterly refits reduced some 2022 ranking failures but did not yield a
  stable improvement across years. More complex learned price models generally
  remained weaker than simple relative-trend controls.
- Encoded 368,163 texts: MiniLM took about 263 seconds, FinBERT about 1,060
  seconds. Model revisions and exact cache hashes are recorded.
- Robust primary: 95% three-month price rank + 5% company-context FinBERT
  regression rank; selected by a four-year annual-excess consistency score.
  Seen 2022-2023 return: 20.6027% net.
- Seen-period champion: six-month price rank plus half of a learned semantic
  residual correction. Seen 2022-2023 return: 33.5141% net, compared with
  28.1640% for that same price-only rule and allocation policy.
- Both use strong rank tilts, a 10% purchase-weight cap, weekly next-open
  rebalancing, and 10 bps per side. Neither uses shorts or borrowed money.
- The primary new confirmation period remains May-September 2024. Models are
  refit using completed pre-2024 outcomes and then held fixed during confirmation.
- Uncertainty uses 2,000 circular resamples of 21-session blocks, chosen before
  reading confirmation outcomes. The intervals are nominal and not adjusted for
  the development search. Both locked candidates will be reported without
  choosing a winner afterward.
- New outputs are 21-session **ranking scores**, not calibrated percentage
  return forecasts. Their scale must not be presented as expected returns or
  silently substituted into the old five-session forecast contract.
- Code checks added a missing-close and pre-listing case. Trading eligibility
  uses the known opening quote, and zero holdings in unlisted companies cannot
  produce NaN portfolio values. Complete-bar replay results are unchanged.

## Later confirmation and final findings

- Committed the two frozen finalists at `9048c1c` before examining later
  outcomes. Saved and hashed all confirmation predictions before scoring them.
- May–September 2024, 104 replay sessions: historical champion 15.8409% net,
  robust primary 14.9774% net, monthly equal-weight 16.4674% net, initial
  equal-dollar buy-and-hold 15.9059% net, SPY 14.5247% gross. Neither finalist
  beat equal weight. No candidate was reselected or tuned using these results.
- Under identical allocation rules, news added 5.3501 percentage points to the
  champion on seen 2022–2023, but only 0.2198 points later. The robust primary's
  news increments were 0.0345 and 0.8215 points. Positive increments do not
  establish a stable predictive advantage.
- All finalist mean-ranking and daily-excess confidence intervals included
  zero. The study does not establish statistically reliable index beating.
- Retained 20 shuffled-news corrections per finalist as exploratory controls.
  The champion exceeded all its shuffled runs on seen dates, but this follows
  development selection and is not an independent significance test.
- Published ten scientific figures, an eight-page report, all 558 allocation
  attempts, every candidate's company-date forecasts and daily replay curves,
  and a dashboard that separates development from later confirmation.

## Verification and preservation

- Six new improvement tests plus 28 existing price, fusion, final-system, and
  simulator checks passed: 34 tests total. Streamlit AppTest exercised both
  finalists, both periods, and company selection without exceptions. Visually
  inspected the dashboard and rendered report pages.
- Independently reproduced both finalists' seen and later returns from shipped
  compressed prices and forecast files. Saved fitted artifacts reproduced the
  confirmation scores, and frozen configuration/prediction hashes matched.
- Found Git line-ending normalization could change byte-hashed JSON on another
  checkout. Preserved exact bytes for new-study manifests using .gitattributes;
  verified the Git blob matches the frozen SHA-256. No settings/results changed.
- Added exact public source URLs, corpus hashes, pinned encoder revisions, and
  a source restore command. Raw multi-gigabyte news corpora remain local.
- Reproduction now explicitly uses the recorded encoder revisions, rather than
  resolving a moving model branch. Resuming one encoder retains the other's
  manifest. These changes do not alter completed embeddings or predictions.
- Extracted the 65 MB portable package into a separate folder without private
  caches. Both saved portfolio returns reproduced, and the dashboard passed
  both period/candidate selections and a company change without exceptions.
- Original `bullseye/` implementation, `results/final_system/`, original report,
  and original submission archive remain unchanged. The new ranking-score
  contract, simulator, dashboard, and report are separate for a safe fallback.
- The bounded improvement study is complete. Stronger development returns were
  achieved, but the later evidence does not support claiming the intended
  reliable superiority over equal weight or SPY. Further tuning would require
  another genuinely unused confirmation period, not reuse of these outcomes.

````


## Appendix V — Earlier current-50 price interpretation (historical)


Source: [results/price_only_current/README.md](results/price_only_current/README.md). Historical reserved-test statements below describe that earlier stage, not current test status.


````markdown
# Current 50-company price-only development run

This run uses the **same 50 tickers as the qualitative preparation branch**.
[`data/quantitative_dataset/dataset_summary.csv`](../../data/quantitative_dataset/dataset_summary.csv)
defines the company list; [`CURRENT_COMPANIES.csv`](../../CURRENT_COMPANIES.csv)
adds broad manually assigned business-area labels for the price model. The
earlier `results/price_only_v2/` run uses a different 50 and is archived.

## Data and split

The price-only rebuild uses Yahoo Finance adjusted daily open, high, low, and
close, plus reported volume, for these 50 companies and SPY. It constructs
30-session company and SPY windows and the same five-session excess-return
target as the existing quantitative file. Raw data and the 87,029-row derived
table from 2017–2023 stay under ignored `data_local/`. Source and dataset
SHA-256 values, retrieval settings, and row counts are in `source_manifest.json`
and `build_manifest.json`. Earlier 2017–2019 history exists for 49 companies;
PLTR begins in 2020.

The [data audit](data_audit.json) found exact agreement on 23,612 overlapping
2020–2021 company-day keys. Across those keys, the largest difference in
`target_excess_return` was 0.00000138 in decimal units (0.000138 percentage
points), consistent with small source revisions. It also checked four selected
split events and found no invalid daily source prices. The audit did not read
2022–2023 target values. Reported volume remains unchanged; its usefulness is
tested separately because the event checks do not settle every adjustment case.

The [qualitative grid audit](news_coverage_audit.json) confirms that the
prepared news and price grids have exactly the same company-date keys. This
does **not** mean every company has usable news. The current full-text coverage
flag is true for 29 tickers at some point in 2021 and 38 across 2020–2023.
Twelve tickers have no flagged full-text coverage in those four years. Another
1,256 company-days have article IDs while the coverage flag is false. The
qualitative team must resolve this before a fair price/news/fusion comparison.
The 2021 price-only metrics below cover all 50; future combined-model
comparisons must also show results on matched covered company-date keys.
The audit used the LFS company-day file on the
[`company-date/qualitative` branch](https://github.com/theGeekyBoi/BullsEye/tree/company-date/qualitative/data/qualitative_dataset)
with SHA-256 recorded in `news_coverage_audit.json`; it did not copy article
text into this results directory.

Model settings were chosen using rolling train-then-check folds ending in
2018, 2019, and 2020. The final models trained on 49,129 examples from
2017–2020, excluding outcomes that cross year boundaries. All 50 companies
had 12,350 validation examples across 247 dates in 2021. **The 2022–2023
final-test outcomes were not used for model choice or scoring.**

## 2021 validation

The main score is average daily Spearman correlation between predicted and
actual company rankings. Error is mean absolute forecast error in percentage
points. Values near zero in the ranking column show little evidence of useful
ordering.

| Model | Daily ranking score | Average error (pp) | Direction correct |
| --- | ---: | ---: | ---: |
| Predict zero | Undefined | **2.385** | 51.0%* |
| Recent price trend relative to SPY | **0.024** | 3.413 | 50.8% |
| Ridge, five-session summaries | 0.003 | 2.414 | 50.3% |
| XGBoost, seed 42 | 0.010 | 2.393 | 49.2% |
| XGBoost, seed 123 | 0.009 | 2.394 | 49.2% |
| LSTM, no volume, seed 42 | -0.018 | 2.390 | 48.6% |
| LSTM, no volume, seed 123 | -0.020 | 2.388 | 48.7% |
| LSTM, volume, seed 42 | 0.020 | 2.392 | 48.9% |
| LSTM, volume, seed 123 | -0.014 | 2.394 | 48.3% |

*The zero forecast is counted as nonpositive, so this direction score is the
share of nonpositive outcomes, not predictive skill.

Five-date block-resampled 95% ranking intervals include zero for every
learned method. The top-five versus middle-ten outcome differences also have
intervals spanning zero. The volume LSTM's ranking score even changes sign
between seeds. The results do **not** establish a dependable price-only
advantage. Monthly and company breakdowns are saved for inspection.

The illustrative long-only weekly rule buys up to five companies with
positive forecasts, weights them 5/15 through 1/15 by rank, leaves unused
weight in cash, and closes those shares after five sessions. It never shorts
or sells shares that are not held. At an assumed cost of 10 basis points per
side, the volume LSTM with seed 42 compounded to +40.9% in these 2021
intervals, versus +30.0% for SPY before costs. Its other seed reached +21.2%,
and its ranking interval includes zero. This one-year backtest is therefore
**not evidence that the strategy works reliably**. The evaluator also reports
0- and 20-basis-point scenarios and an equal-weight company comparator.

## Reproduce the run

From the repository root, using the dependencies in
[`requirements-price-only-v2.txt`](../../requirements-price-only-v2.txt):

```powershell
python -m price_only_v2.fetch_prices --companies CURRENT_COMPANIES.csv --output data_local/yahoo_adjusted_current_2016_2024.csv
python -m price_only_v2.build_dataset --snapshot data_local/yahoo_adjusted_current_2016_2024.csv --companies CURRENT_COMPANIES.csv --output data_local/price_current_50_2017_2023.csv
python -m price_only_v2.audit_current
python -m price_only_v2.train_tabular --data data_local/price_current_50_2017_2023.csv --companies CURRENT_COMPANIES.csv --output results/price_only_current/tabular --model-dir models/price_only_current/tabular
python -m price_only_v2.train_lstm --data data_local/price_current_50_2017_2023.csv --companies CURRENT_COMPANIES.csv --output results/price_only_current/lstm --model-dir models/price_only_current/lstm
python -m price_only_v2.evaluate --data data_local/price_current_50_2017_2023.csv --results-dir results/price_only_current
python -m price_only_v2.verify --data data_local/price_current_50_2017_2023.csv --companies CURRENT_COMPANIES.csv --results-dir results/price_only_current
python -m price_only_v2.verify_inference --data data_local/price_current_50_2017_2023.csv --results-dir results/price_only_current --model-dir models/price_only_current
```

A later Yahoo download can revise historical adjusted values. The manifests
identify the exact snapshot for these results. Saved shareable predictions
contain only `ticker,prediction_date,model_name,predicted_excess_return`;
actual targets are joined locally inside the evaluator.

````


## Appendix W — Earlier price-refinement interpretation (historical)


Source: [results/price_refinement/README.md](results/price_refinement/README.md). Historical reserved-test statements below describe that earlier stage, not current test status.


````markdown
# Price refinement and simulator handoff

## Meeting summary

The price pipeline runs end to end for all 50 project companies. The 2021
validation results do not establish a reliable price-only ranking or return
forecast. Use the simple trend ranking and zero forecast as comparison
baselines for Bryce's replay and Dhruv's evaluation. Keep Ridge as an
experimental comparison. The 2022–2023 outcomes were not used in this work.

| 2021 development method | Mean daily Spearman | Mean absolute error (percentage points) |
| --- | ---: | ---: |
| Zero forecast | Undefined (all companies tied) | 2.3855 |
| Original recent trend | +0.0243 | 3.4132 |
| Recent trend scaled to 5% | +0.0243 | 2.3858 |
| Earlier XGBoost, seed 42 | +0.0102 | 2.3929 |
| Ridge selected using 2018–2020 | −0.0122 | 2.4097 |
| New pairwise ranker, seeds 42 / 123 | +0.0102 / +0.0199 | 2.4020 / 2.3997 |
| Monthly Ridge refit, trailing 1 / 2 years | −0.0034 / −0.0144 | 2.4096 / 2.4136 |

The original XGBoost ranked companies over a narrow range. Its daily
predicted cross-company standard deviation averaged about 0.18 percentage
points, compared with about 3.32 in the outcomes. It also produced a positive
forecast about 95% of the time. Ridge's average daily ranking score fell
from +0.045 across the earlier folds to −0.012 in 2021. In 2021, the Ridge
top-five stocks beat the middle ten by 0.048 percentage points on average.
The 95% interval was −0.717 to +0.773 points. The trend ranking's 2021
95% interval was −0.030 to +0.074 and its score was negative in all three
earlier folds. These intervals resample ten-session blocks.

### What was tested

- Features from completed windows include SPY-relative returns, intraday and
  overnight changes, volatility, ranges, and drawdowns. Separate trials add
  same-day company ranks, sector-relative features, and normalized volume.
- Compared a fixed Ridge, Huber regression, recency-weighted Ridge, shallow
  XGBoost, a linear rank-target model, and date-grouped XGBoost pairwise
  ranking. Tried two random seeds for both boosted methods. Calibrated rank
  scores against completed returns from the last 63 prediction sessions
  within the training period. Tested two monthly refit schedules using only
  outcomes completed before the refit.
- Tested recent trend, one-session reversal, risk-adjusted trend, and low
  volatility rules. The fixed 5% trend multiplier preserves ordering and
  brings forecast size close to the zero benchmark in 2021. The multiplier
  is a conservative demonstration setting and has no independent validation.
- Fixed candidates were selected on earlier years. The 2020 Ridge forecasts
  use data through 2019 and selection folds from 2018–2019. The 2021 Ridge
  forecasts use data through 2020 and selection folds from 2018–2020.
  Boundary-crossing targets are excluded. The team had already seen 2021
  results, so the 2021 comparisons remain development results.

[Per-fold results](fold_metrics.csv) · [Run manifest and uncertainty](run.json) ·
[Monthly diagnostics](monthly_diagnostics_2021.csv) ·
[Company diagnostics](company_diagnostics_2021.csv) ·
[Sector diagnostics](sector_diagnostics_2021.csv) ·
[Prior quantitative report](../price_only_current/README.md)

## Prediction handoff

Use [predictions_2020_2021.csv](predictions_2020_2021.csv). It follows the
[shared prediction contract](../../EXPERIMENT_CONTRACT.md) and includes
price_refinement_candidate (Ridge), price_trend_shrunk, and price_zero.
Pick one model_name per replay. The 2021 files cover 247 eligible sessions
with 50 companies per session. PLTR enters the 2020 forecasts after enough
price history becomes available. Keep the prediction files on their original
date keys and intersect with eligible news keys for matched comparisons.

For the portfolio demo, use price_trend_shrunk as the price-only ranking and
price_zero as the no-signal control. Thresholds use decimal returns
(0.001 is 0.1 percentage points). A threshold sized for the original raw
trend will behave differently on the shrunk series. Record threshold and
cost assumptions during development and freeze them before the final test.

## Daily prices for Bryce

Run the daily export command below to generate data_local/daily_prices_replay.csv
from Yahoo Finance. The local table contains **89,124 rows**, the 50 companies
plus SPY, and sessions from January 3, 2017 to January 9, 2024. PLTR begins
on its first trading date, September 30, 2020. There are no missing sessions
after listing. The repo tracks the exporter, schema, [manifest](daily_prices_manifest.json)
and [audit](replay_audit.json). It keeps vendor price data in the local data folder.

| Columns | Use in replay |
| --- | --- |
| ticker, date | Unique price key |
| next_trading_date | Date of the fill after a signal at today's close |
| open, high, low, close | Prices on Yahoo's split-adjusted basis |
| volume | Reported source volume |
| dividend, capital_gain, cash_distribution | Cash distribution data on the source basis. Cash distribution is dividend plus capital gain. |
| adjusted_open, adjusted_close | Total-return price series for replay in fractional units or checking returns against the model target |
| split_ratio, non_standard_action | Audit fields. Five spin-off or special action rows are flagged. |

**Recommended for the class replay:** join predictions to prices on ticker
and prediction_date = date, then join to the same ticker on next_trading_date
to fill at adjusted_open. Value holdings at adjusted_close, use fractional
units and explicit trading costs, and apply the same basis to SPY. The
adjusted series embeds distributions and split effects. Leave the dividend
and split columns out of the ledger calculations in this mode. Label shares
as simulated units and report this price convention in the dashboard.

A separate cash-distribution replay can use the open/close pair with
cash_distribution. The units on that series are already split-adjusted.
The special action flags require manual review before treating it as an
actual-share ledger with all distributions accounted for.

The audit checked 24,533 development targets. All next-open dates matched.
The maximum absolute difference in excess return was 0.000162 percentage
points. Ordinary splits for AAPL, GE, NVDA and TSLA passed a continuity check.
The model uses the frozen earlier adjusted snapshot. Small revisions in a
later download can change adjusted prices.

[Yahoo adjusted-price definition](https://help.yahoo.com/kb/SLN28256.html) ·
[yfinance download options](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html) ·
[XGBoost learning to rank](https://xgboost.readthedocs.io/en/stable/tutorials/learning_to_rank.html)

## Reproduce from the repository root

~~~powershell
python -m pip install -r requirements-price-only-v2.txt
python -m price_only_v2.fetch_prices --companies CURRENT_COMPANIES.csv --output data_local/yahoo_adjusted_current_2016_2024.csv
python -m price_only_v2.build_dataset --snapshot data_local/yahoo_adjusted_current_2016_2024.csv --companies CURRENT_COMPANIES.csv --output data_local/price_current_50_2017_2023.csv
python -m price_refinement.experiment
python -m price_refinement.daily_prices
python -m price_refinement.audit_replay
~~~

The experiment saves the Ridge model locally. To predict from an input CSV
with ticker, prediction_date, sector and the 30 company and SPY OHLCV lags,
run:

~~~powershell
python -m price_refinement.predict --input data_local/inference_windows.csv --output data_local/price_forecasts.csv
~~~

The saved model bundle was fit through 2020. Use the published 2020
predictions for earlier dates. The inference entry point accepts feature-only
inputs and verifies that the dates follow the bundle's last training outcome.

````


## Appendix X — Larger-history price-study interpretation (historical)


Source: [results/price_study/README.md](results/price_study/README.md). Historical reserved-test statements below describe that earlier stage, not current test status.


````markdown
# Price model follow-up study

We tested whether BullsEye could rank its 50 companies more reliably by giving
the model more information or more training examples. The forecast target was
the same five-session return relative to SPY, from the next open to the fifth
close. The final 2022–2023 test stays reserved.

## Results

None of the 16 variants established a ranking advantage over random ordering
in 2021. The existing trend rule scored +0.0243, with a 95% interval from
−0.0241 to +0.0725. It scored below zero in 2018, 2019, and 2020.
Reference Ridge led the earlier folds but fell from +0.0447 on average to
−0.0122 in 2021. Its 2021 difference against trend was −0.0365 with a paired
95% interval from −0.1104 to +0.0347.

| Experiment | 2018–2020 average rank | 2021 rank | 2021 top five minus middle ten (pp) |
| --- | ---: | ---: | ---: |
| Scaled trend benchmark | −0.0274 | +0.0243 | +0.1535 |
| Reference Ridge | +0.0447 | −0.0122 | +0.0475 |
| Market-adjusted moves | +0.0415 | −0.0132 | −0.1939 |
| Market- and sector-adjusted moves | +0.0370 | −0.0185 | −0.2349 |
| Volatility interactions | +0.0404 | −0.0153 | −0.0835 |
| Earlier data for the same companies | +0.0349 | −0.0286 | −0.2125 |
| Broader universe, same training period | −0.0013 | −0.0061 | −0.1917 |
| Broader universe and earlier data | +0.0042 | −0.0089 | −0.1591 |
| Classifier for top and bottom companies | +0.0245 | −0.0045 | −0.0300 |

Training with more stocks reduced 2021 absolute error from 2.4097 pp
for reference Ridge to 2.3885 pp with the broader and earlier cohort,
still above 2.3855 pp for zero. It did not deliver a useful ranking. The
top-five gain for scaled trend and for reference Ridge had intervals that
included zero. The broad boosted tree tied every company on 119 of 247
validation sessions.

## Experiment log

The [full log](experiment_log.csv) reports each variant in 2018, 2019, 2020, and
2021, with its training size, coverage, daily Spearman rank correlation,
forecast error, direction accuracy, and the realized difference between the
top five and middle ten. [Daily metrics](daily_metrics.csv) and
[2021 uncertainty intervals](intervals_2021.csv) are also available.
[Run settings and input hashes](run.json) record the exact feature sets.

- **Reference:** Rebuilt the previous Ridge on the frozen 50-company grid.
  Compared it with zero excess return and the prior 5%-scaled trend rule.
- **Stock-specific movement:** Estimated each stock's normal response to SPY
  using 60 and 120 trailing sessions, then calculated how far its observed
  return was from that expectation. Added a separate experiment with a
  same-sector, equal-weight peer return that excludes the stock being scored.
  Summed the unexplained moves over 1, 5, and 20 sessions.
- **Market conditions:** Tested whether volatility alters recent momentum
  or reversal by multiplying short stock moves by SPY's 20-session volatility
  relative to its 120-session level. Tested volatility both with and without
  the market-and-sector features.
- **Longer history:** Compared the same Ridge using 2010–2020 training history
  versus 2017–2020 for the 2021 fold. Tested 60-, 120-, and 240-session
  trend features separately, so adding older training examples is distinguishable
  from adding longer input windows.
- **Broader training:** Added stock-days from historical S&P 500 membership.
  Tested breadth by itself and in combination with earlier data. The most
  extensive 2021 training set had 1,086,397 rows across 543 ticker strings.
  Every evaluation used only the original BullsEye companies.
- **Other objectives:** On the larger panel, tested Huber regression, Ridge
  trained on daily percentiles, and shallow boosted trees. Also tested
  logistic models on the 50-company and broader panels that learn to
  distinguish each day's top and bottom fifth, then mapped the resulting
  scores back to decimal returns on an internal chronological calibration
  window. This is closer to what the simulator does with the extremes.

## Comparison rules and limitations

- Trained each annual fold on earlier outcomes only. Every fitting or
  calibration period ends before the next one starts. All candidates are
  scored on the frozen development keys. Recomputed outcomes matched to
  within 5e-13 in decimal units.
- Factor coefficients use sessions strictly before each return being
  explained. On the forecast date, the model uses daily information
  through that close. New stocks without a long lookback retain eligibility
  on the 30-session grid. Missing longer-window features are filled with
  zero after feature calculation.
- The wider cohort uses a community reconstruction of historical S&P 500
  membership and the intersection with FNSPID price availability. It
  excludes known reused ticker strings and masks downward breaks in the
  archive's price adjustment factor. Unavailable former members and
  unresolved symbol changes can still bias this sample. The
  [membership coverage log](membership_coverage.csv) lists the gaps. The
  processed supplemental panel had 498 ticker strings including the
  2009 warm-up period. The earliest fitted models start in 2010, so they
  use only the eligible subset of those rows.
- A model with a constant prediction on a given date has no Spearman score
  for that date. The log reports the number of ranked sessions so a tree
  with many ties cannot appear to cover the entire period. Top-five
  calculations average tied groups.
- The 95% intervals use blocks of 20 nearby trading sessions to account
  for overlapping five-day outcomes. They are exploratory development
  intervals. 2021 had already been inspected before this study.

## Team handoff

Keep the [scaled trend and zero forecasts](../price_refinement/predictions_2020_2021.csv)
as the simulator and fusion baselines. The [new candidate forecasts](predictions_2020_2021.csv)
follow the same four-column contract. They are available as an experimental
comparison. The 2020 and 2021 models were each selected using only the
earlier folds. Compare price, news, and fusion on the same eligible
company-date keys, then freeze the comparison rules before opening 2022–2023.
All 12,350 development predictions in 2021 join to the current news grid.
In 2020, 10,762 of the 12,183 price predictions join, with 1,421
earlier dates outside the prepared grid. A joined row can still have no
usable news. Apply the project's news coverage rules before training fusion.

The simulator can continue using the existing
[daily price export](../price_refinement/README.md#daily-prices-for-bryce).

For the final project, the most direct next comparison is news-only versus
price-only versus combined on the same keys. Keep the price-only fallback
on dates with missing news. Report ranking results and the simulator's
after-cost results separately. Price-only training can use the older
history. Fusion still requires price predictions generated before the
outcomes of its training rows were known.

## Verification

All nine existing unit tests passed. I checked the rolling residuals against
explicit historical regressions and verified that both saved models reproduce
all 24,533 published forecasts from daily price data alone. Removing all
prices after the forecast close produced the same scores for that date.
The stock-specific features were motivated by earlier research on
[residual momentum](https://pure.eur.nl/ws/files/46882404/ResidualMomentum-2011.pdf),
and the volatility experiment by research on
[short-term reversals](https://www.nber.org/system/files/working_papers/w17653/w17653.pdf).

## Reproduce

From the repository root, install the dependencies and prepare the frozen
price snapshot and company-day dataset using the
[prior reproduction steps](../price_refinement/README.md#reproduce-from-the-repository-root).
The study fetches the extra inputs when they are absent. It keeps vendor
prices and trained weights in the local ignored directories.

~~~powershell
python -m price_refinement.study
~~~

For inference, supply the daily, dividend- and split-adjusted OHLCV panel
with ticker, date, open, high, low, close, and volume. Include SPY and the
full project universe available at the requested date. Input data through
the requested close is sufficient. Keep at least 30 sessions of history
and include up to 240 prior sessions for complete longer-window features.

~~~powershell
python -m price_refinement.study_predict --input data_local/adjusted_ohlcv.csv --start 2021-01-04 --end 2021-12-23 --output data_local/price_study_forecasts.csv
~~~

[Historical membership source](https://github.com/fja05680/sp500/tree/a2430f2af0c79ddf0748e91de11bdeb1616ab5a7) ·
[FNSPID price archive](https://huggingface.co/datasets/Zihan1004/FNSPID/tree/main/Stock_price) ·
[Yahoo Finance download options](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)

````


## Appendix Y — IEEE reference lists from the report drafts

Check the final manuscript numbering after combining sources. These are the drafts' recorded references, not newly verified citations.



### BullsEye_Final_Report




[1] R. Aroussi, "yfinance documentation." [Online]. Available: https://ranaroussi.github.io/yfinance/. Accessed: Dec. 6, 2026.

[2] Z. Dong, X. Fan, and Z. Peng, "FNSPID: A comprehensive financial news dataset in time series," arXiv:2402.06698, 2024. [Online]. Available: https://arxiv.org/abs/2402.06698.

[3] Benzinga, "Newsfeed API documentation." [Online]. Available: https://docs.benzinga.com/. Accessed: Dec. 6, 2026.

[4] T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining, 2016, pp. 785-794, doi: 10.1145/2939672.2939785.

[5] Scikit-learn developers, "TfidfVectorizer." [Online]. Available: https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html. Accessed: Dec. 6, 2026.

[6] Scikit-learn developers, "Ridge." [Online]. Available: https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html. Accessed: Dec. 6, 2026.

[7] D. Araci, "FinBERT: Financial sentiment analysis with pre-trained language models," arXiv:1908.10063, 2019. [Online]. Available: https://arxiv.org/abs/1908.10063.

[8] ProsusAI, "finbert," Hugging Face. [Online]. Available: https://huggingface.co/ProsusAI/finbert. Accessed: Dec. 6, 2026.

[9] S. Hochreiter and J. Schmidhuber, "Long short-term memory," Neural Computation, vol. 9, no. 8, pp. 1735-1780, 1997, doi: 10.1162/neco.1997.9.8.1735.

[10] BullsEye project, "Source code and experiment records." [Online]. Available: https://github.com/theGeekyBoi/BullsEye/tree/completion/full-system. Accessed: Dec. 6, 2026.



### BullsEye_Improvement_Report




[1] R. Aroussi, "yfinance documentation." [Online]. Available: https://ranaroussi.github.io/yfinance/. Accessed: Dec. 6, 2026.

[2] Z. Dong, X. Fan, and Z. Peng, "FNSPID: A comprehensive financial news dataset in time series," arXiv:2402.06698, 2024. [Online]. Available: https://arxiv.org/abs/2402.06698.

[3] ashraq, "financial-news," Hugging Face Datasets. [Online]. Available: https://huggingface.co/datasets/ashraq/financial-news. Accessed: Dec. 6, 2026.

[4] edaschau, "financial_news," Hugging Face Datasets, rev. 321ec6a1673905bd2444c18992939ba1ab2e09b8. [Online]. Available: https://huggingface.co/datasets/edaschau/financial_news.

[5] Sentence Transformers, "all-MiniLM-L6-v2," Hugging Face. [Online]. Available: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2. Accessed: Dec. 6, 2026.

[6] D. Araci, "FinBERT: Financial sentiment analysis with pre-trained language models," arXiv:1908.10063, 2019. [Online]. Available: https://arxiv.org/abs/1908.10063.

[7] ProsusAI, "finbert," Hugging Face. [Online]. Available: https://huggingface.co/ProsusAI/finbert. Accessed: Dec. 6, 2026.

[8] T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in Proc. 22nd ACM SIGKDD, 2016, pp. 785-794, doi: 10.1145/2939672.2939785.

[9] D. H. Bailey, J. M. Borwein, M. Lopez de Prado, and Q. J. Zhu, "The probability of backtest overfitting," working paper. [Online]. Available: https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf.

[10] BullsEye project, "Improvement research and results." [Online]. Available: https://github.com/theGeekyBoi/BullsEye/tree/improvement/robust-multimodal. Accessed: Dec. 6, 2026.
