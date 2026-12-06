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
