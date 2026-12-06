# BullsEye: Combining Price History and Company News for Stock Ranking

ECE 5424 - Advanced Machine Learning | Final research report | December 6, 2026

Aaditya Sharma, Adam Eshaq, Bryce Pollak, and Dhruv Naidu

## Abstract

BullsEye tests whether company news improves short-term stock rankings beyond price history alone. The system uses 30 completed price sessions and headlines available within the latest five sessions to predict a stock's five-session return minus SPY over the same interval. We prepared inputs for 50 companies, extracted frozen FinBERT sentiment for 96,338 unique headlines, and compared price regression, text regression, fixed averaging, a neural combiner, and a changing-weight gate. Models were selected on 2021 validation data; settings were locked before opening 2022-2023 outcomes. The final evaluation contains 24,800 company-days across 496 dates. Price-only and the selected combined model achieved mean daily ranking correlations of -0.0032 and -0.0075. Their uncertainty intervals include zero. The combined portfolio returned 8.6% after modeled costs, but this does not establish forecasting skill. The completed contribution is a reproducible multimodal comparison, explicit missing-news handling, a historical dashboard, and a documented negative result.

## 1. Research question and implemented system

The question is whether two imperfect sources of information work better together: recent prices and company news. A useful model should rank companies correctly on later dates, not merely fit historical outcomes. We compare simple methods with more complex ones and keep forecast accuracy separate from portfolio performance.

Figure 1. Implemented workflow. Every branch predicts the same numerical target. Missing usable news triggers an explicit price-only fallback.

![Figure 1. Implemented workflow. Every branch predicts the same numerical target. Missing usable news triggers an explicit price-only fallback.](../results/final_system/figures/architecture.png)

The final dashboard shows saved real forecasts, rankings, source headlines, observed outcomes, model comparisons, and portfolio trades. It is a historical replay; it does not ingest live news or execute trades.


---

## 2. Data, target, and preparation

Each example is one company at the close of one trading session. The input contains its previous 30 completed sessions, the corresponding SPY history, and eligible company headlines from the latest five sessions. The target is the company's return from the next session's open to the fifth session's close, minus SPY's return over the same entry and exit. SPY is used as a practical reference for the broader market. A prediction of 0.01 means an expected advantage of one percentage point; it does not mean a one-percent chance of success.

Prices come from the existing frozen Yahoo Finance snapshot obtained through yfinance [1]. News comes from the prepared FNSPID tables [2], supplemented by the repository's Benzinga backfill [3]. The source catalog contains 126,253 articles. A separate company-link table and five-session window table determine which stories enter each example. We use the current 50-company list, not the earlier proposal list.

| Year | Price-grid examples | With usable headlines | Coverage |
| --- | --- | --- | --- |
| 2020 | 12,433 | 7,741 | 62.3% |
| 2021 | 12,600 | 9,679 | 76.8% |
| 2022 | 12,550 | 10,072 | 80.3% |
| 2023 | 12,500 | 10,213 | 81.7% |

Table 1. Input-grid coverage before outcome-boundary exclusions. Empty news inputs remain in the full-universe experiment; they are not assigned neutral sentiment.

Preparation checks unique company-date keys, the agreed company universe, known article IDs, accepted company links, and eligible-session timing. Within each company-day window, identical normalized headlines are counted once. HTML entities and whitespace are normalized. An article needs a usable body and a nonempty headline to qualify, although only the headline is modeled. This yielded 96,338 distinct normalized headlines and 691,412 usable headline-window occurrences. Removed occurrences include both unavailable text and duplicate headlines; this is not solely a duplicate count.

Price features use split/dividend-adjusted prices consistently. Volume is excluded from the final price search because the historical adjustment interpretation remained uncertain. The separate replay table uses adjusted opens and closes in total-return units. A development audit checked 24,533 outcomes: entry dates matched, and the largest rebuilt-return difference was 0.000161 percentage points. Four ordinary split cases were also checked.

Important coverage limits remain. BRK-B and META have no usable prepared text during 2020-2023; AVGO also has none in 2021. The headline requirement removes a small additional subset of the body-coverage grid. Company associations are inherited from the source and preparation rules. Broad stories can mention the target company in their bodies while their headlines focus on another company; structural checks do not prove that headline sentiment describes the target company.


---

## 3. Models and fusion strategies

The price branch converts the 30-session company and SPY windows into 54 features: short price changes, within-session changes, price ranges, volatility summaries, company-versus-SPY changes, and sector indicators. We tested Ridge regression with training-only standardization and shallow XGBoost [4]. XGBoost with 20 trees and depth two was selected. Zero forecasts and a recent-trend rule provide controls. The trend forecast is scaled by 0.05 to keep its magnitude conservative; that positive scaling preserves its ranking and was inherited from development work.

| Component | Input / learned model | Candidate settings |
| --- | --- | --- |
| Price | 54 price/SPY/sector features; Ridge or XGBoost | Ridge alpha 10, 100, 1000; XGBoost 20 or 60 trees, depth 2 |
| Text baseline | Mean headline TF-IDF vectors; Ridge | Unigrams/bigrams; up to 15,000 features; alpha 1, 10, 100 |
| FinBERT news | Frozen sentiment probabilities; six aggregate features; Ridge | Alpha 1, 10, 100; training-only feature scaling |
| Fixed fusion | Convex average of price and news forecasts | Price weights 0.25, 0.50, 0.75; equal average reported separately |
| Neural fusion | Five forecast/coverage inputs; 8 tanh units; scalar output | 200 epochs; Adam 0.005; weight decay 0.01; seed 5424 |
| Changing-weight gate | Same five inputs; 8 tanh units; sigmoid price weight | Same training settings; output constrained between the two forecasts |

TF-IDF [5] learns vocabulary and inverse-frequency weights only from articles appearing in training windows, then averages article vectors within each example. It is a useful comparison because word patterns can matter even when a headline's positive or negative tone does not. Ridge [6] learns a mapping from those features to the numerical return target. The final TF-IDF model uses alpha 10.

FinBERT [7], [8] is an existing pretrained sentiment model, not a language model trained from scratch in this project. We pinned model revision 0bc2ac10dda6, truncated headlines to 128 tokens, and scored batches of 64 on an RTX 4060 GPU. Inference took 49.4 seconds. The regression inputs are average positive/negative probabilities, variation in signed sentiment, average sentiment uncertainty, log headline count, and newest-story age. The small return regression is trained on our examples; FinBERT weights remain frozen.

The neural combiner receives price and news forecasts, their absolute disagreement, log headline count, and newest-story age. It may change forecast magnitude. The gate uses these inputs to learn a convex price/news balance. For every fusion method, missing news returns the price forecast exactly. No model learns article-to-company matching, article attention, or causal explanations in this implementation.


---

## 4. Training, selection, and verification

| Stage | Dates and treatment |
| --- | --- |
| Development training | Price: 2017-2020. News: 2020. Fit all preprocessing on these training inputs only. |
| Fusion training | Purged expanding folds: July-August, September-October, November-December 2020. Underlying models fit only earlier completed outcomes. |
| Validation | 2021, 247 eligible dates and 12,350 company-days. Choose model settings, fusion method, and portfolio threshold here. |
| Final refit | Price through 2021: 61,729 examples. News through 2021: 17,228 usable-news examples. Learned combiners remain fitted on the 2020 out-of-fold examples. |
| Final test | 2022-2023, 496 dates and 24,800 company-days. Models remain fixed. Generate forecasts before reading outcomes. |

Training examples are excluded when their five-session outcomes extend beyond a split boundary. At each fusion-training fold, both base learners train only on examples whose exit is strictly earlier than the fold start. The combiner therefore receives forecasts made on dates the base learners did not train on. Feature scaling for neural fusion is fitted to these out-of-fold inputs. No random company-day split is used.

Price candidates are selected by average daily ranking correlation across the full validation universe. News candidates are selected on usable-news validation rows. Fusion candidates are compared on the full validation grid with fallback. The selected price model is shallow XGBoost, the selected news model is TF-IDF Ridge, and the selected fusion is the neural combiner. A SHA-256-locked configuration records these choices before final scoring. All test forecasts are saved and hashed before the code opens their outcome values.

The primary metric is the mean of daily Spearman correlations between predicted and observed company rankings. Constant predictions have no defined ranking score. We also report mean absolute error in percentage points, positive-versus-nonpositive direction accuracy, the observed return difference between the top five and middle ten, and coverage. A zero forecast's direction score is merely the proportion of nonpositive outcomes, not learned skill.

News-only and fusion comparisons use identical news-covered company-days. A separate full-universe comparison evaluates deployable price and fallback-enabled fusion forecasts. The final matched population contains 20,207 company-days; daily coverage has a median of 41 companies. Across test dates, 81.5% of company-days use news.

Nominal 95% intervals use 2,000 circular moving-block resamples of ten consecutive dates, retaining all companies for each sampled date. Paired comparisons resample the same dates for both models. These intervals address local time dependence but do not adjust for the many development experiments. The final test was not used for model or threshold reselection.

Verification includes 7 new pipeline tests, 4 existing price tests, 4 fusion tests, and 13 simulator tests. Saved-model inference reproduces saved forecasts; recomputed metrics match the exported tables; fallback equality, unique keys, purged out-of-fold boundaries, next-open trades, and nonnegative holdings/cash are checked.


---

## 5. Prediction results

| Method | 2021 rank | Test rank | Test rank 95% interval | Test MAE (pp) |
| --- | --- | --- | --- | --- |
| Recent trend | 0.0241 | 0.0059 | [-0.034, +0.046] | 2.506 |
| Price / XGBoost | 0.0303 | 0.0000 | [-0.061, +0.059] | 2.504 |
| News / TF-IDF | 0.0117 | -0.0002 | [-0.032, +0.033] | 2.513 |
| News / FinBERT | 0.0103 | -0.0150 | [-0.050, +0.018] | 2.504 |
| Equal average | 0.0101 | -0.0010 | [-0.037, +0.035] | 2.505 |
| Weighted average | 0.0133 | -0.0006 | [-0.042, +0.039] | 2.504 |
| Neural combiner | 0.0121 | -0.0089 | [-0.032, +0.015] | 2.523 |
| Changing-weight gate | 0.0100 | 0.0057 | [-0.040, +0.053] | 2.503 |

Table 2. Matched-news comparison: 9,487 validation and 20,207 test company-days. The selected combined model is the neural-combiner row. Every method in this table is evaluated on the same rows within each period.

Figure 2. Final matched-news ranking results. Every interval includes zero; small differences do not establish dependable ordering skill.

![Figure 2. Final matched-news ranking results. Every interval includes zero; small differences do not establish dependable ordering skill.](../results/final_system/figures/test_rank_intervals.png)

Across the full 50-company test universe, XGBoost scored -0.0032; selected fusion scored -0.0075. Their MAEs were 2.608 and 2.624 pp, compared with 2.607 pp for zero. On matched rows, the selected news model scored -0.0002. Neither news representation demonstrated reliable ranking skill.

The paired matched-news change from price to selected fusion was -0.0089, with a 95% interval [-0.0759, +0.0609]. The gate had a slightly positive test score, but it was not the validation-selected model. Selecting it after observing test performance would invalidate the intended selection protocol. The result does not establish that changing weights improves fixed averaging.


---

## 6. Historical portfolio replay

The simulator ranks forecasts after each signal-day close and executes at the next session's open, every five sessions. It buys only positive-threshold candidates using linearly decreasing rank weights, limits each purchase to remaining room under a 10% position cap, and allows at most ten buy candidates per rebalance. Negative-threshold signals reduce or close owned units; neutral holdings remain unchanged. Market movement can take an existing position above the purchase cap. There is no short selling or borrowing.

The neutral band was selected on 2021 combined-strategy Sharpe from 0, 0.10, 0.25, and 0.50 pp, then frozen at +/-0.10 pp. All final strategies use this same configuration, $100,000 initial capital, and 10 basis points (0.10%) of modeled cost per side (5 commission + 5 slippage). This is a signal-based holdings policy, not a rule that forcibly closes every position after five sessions. Prices represent total-return-adjusted units rather than literal historical share counts.

| Strategy | Return | Sharpe | Largest fall | Trades | Costs |
| --- | --- | --- | --- | --- | --- |
| Zero forecast | 0.0% | N/A | 0.0% | 0 | $0 |
| Recent trend | 15.0% | 0.45 | -24.5% | 1662 | $2,817 |
| Price / XGBoost | 8.1% | 0.28 | -43.8% | 62 | $100 |
| Selected combined | 8.6% | 0.29 | -23.9% | 756 | $533 |
| SPY reference (gross) | 2.3% | - | - | - | - |
| Equal weight (gross) | 17.4% | - | - | - | - |

Figure 3. Final test replay, January 2022-December 2023. Model strategies include costs; SPY and the daily-rebalanced equal-weight basket are gross reference curves.

![Figure 3. Final test replay, January 2022-December 2023. Model strategies include costs; SPY and the daily-rebalanced equal-weight basket are gross reference curves.](../results/final_system/figures/portfolio_test.png)

The selected combined portfolio grew 8.6%, compared with 2.3% for SPY and 17.4% for the equal-weight reference. The trend strategy also performed well despite a near-zero ranking score. These outcomes reflect market exposure, cash usage, and holding rules as well as forecasts. They do not establish statistically dependable predictive value or future profitability. Zero, 10, and 20 basis-point scenarios are saved without changing the frozen settings.


---

## 7. Diagnostics, earlier attempts, and limitations

Figure 4. Monthly ranking scores vary in sign. Overall averages conceal substantial changes across periods.

![Figure 4. Monthly ranking scores vary in sign. Overall averages conceal substantial changes across periods.](../results/final_system/figures/monthly_rank.png)

Earlier price work already tested Ridge, Huber regression, shallow boosting, pairwise ranking, monthly refitting, market/sector context, and LSTM variants with and without volume [9]. A broader-history study included up to 1,086,397 training examples across 543 ticker strings. None of its 16 follow-up variants established a dependable 2021 ranking advantage. For example, the volume LSTM scored +0.0199 with seed 42 but -0.0143 with seed 123. These are earlier development findings, not final-test results for those architectures.

The first completion-pass price model was Ridge, with 2021 rank +0.00172. Adding the two additional shallow boosted candidates before opening the test increased price validation rank to +0.01379. This improvement did not persist in final testing. TF-IDF performed slightly better than the FinBERT regression on validation. The neural combiner led the fusion candidates on validation but failed to improve final ranking. More complexity did not solve the weak signal.

Forecast compression is substantial. The price model's average daily cross-company prediction standard deviation was only 0.084 pp, and 100.0% of its test forecasts were positive. This explains why a small positive mean can produce holdings while offering little daily separation between companies. The gate's average price weights were about 0.71-0.76 across headline-count bins; more headlines did not produce a monotonic reduction in price weight.

An illustrative failure is NFLX on 2022-04-13: selected fusion predicted +0.10 pp but the later relative outcome was -36.58 pp. No usable news appeared in that input window, so it used the price fallback. Neighboring examples share the same five-session event; they are not independent failures. The report does not infer the cause of that movement from the model output.

Limitations include a fixed present-day company selection, incomplete historical news, broad or imperfect company associations, exact rather than semantic deduplication, potentially revised source text and adjusted prices, only one news-training year for validation, and repeated use of 2021 during development. Timestamp checks validate the prepared eligibility rules, not a separately archived first-publication history. There is no separate sentiment benchmark or claim to have independently tested FinBERT on its original training corpus. Learned combiners remain trained on 2020 forecast distributions after base-model refitting, which can introduce distribution shift.


---

## 8. Dashboard, reproducibility, and conclusion

The Streamlit dashboard provides date/company selection, a daily ranked table, separate price/news/combined forecasts, neutral and reduction signals, the last 30 adjusted closing prices, example source headlines, and later observed outcomes. Portfolio views show value, cash, holdings, trades, and modeled costs. Evaluation views distinguish validation from final test and matched-news from full-universe populations. Displayed examples are not attention weights or evidence that a story caused a return.

Source code, machine-readable experiment events, candidate settings, saved predictions, paired intervals, monthly/company diagnostics, fitted artifacts, and frozen-source hashes are retained. Compressed frozen price snapshots avoid silently downloading revised prices for reproduction. News preparation remains in the repository and its large CSVs use Git LFS. RUN_FINAL_SYSTEM.md documents setup, reproduction, dashboard launch, and final-test safeguards. The report is generated from result files rather than manually transcribed numbers.

BullsEye is complete as a research system: both modalities produce a shared numerical forecast, three fusion strategies can be evaluated, and a dashboard connects predictions to a historical long-only replay. The evidence does not show reliable ranking skill or a dependable benefit from adding the current news representation. The useful outcome is a fair, reproducible negative result and a clear diagnosis of what future work must improve: company-specific text relevance, coverage, robust training across different periods, and uncertainty-aware evaluation. Future improvements need a new validation/test design; the present final test should not become a tuning set.

## References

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
