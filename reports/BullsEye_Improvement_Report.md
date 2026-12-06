# BullsEye: Expanded News, Conservative Fusion, and Controlled Portfolio Experiments

ECE 5424 - Advanced Machine Learning | Research improvement study | December 6, 2026

## Abstract

The original BullsEye system showed little ranking skill and returned 8.6% in its 2022-2023 portfolio replay. We preserved that result and expanded the research with earlier company headlines, targeted article context, frozen semantic embeddings, alternative price learners, quarterly refits, and benchmark-relative allocations. The new search contains 25 price, 20 news, two early-fusion, and 84 late-fusion specifications, with 558 model/allocation configurations. A selected historical fusion candidate returned 33.5% net in 2022-2023 versus 17.4% for the original gross daily equal-weight reference and 2.3% for SPY. Since those dates were already seen, we treated this as development and froze two candidates before evaluating a coverage-selected May-September 2024 interval. The historical champion then returned 15.8%, compared with 16.5% for cost-matched monthly equal weight and 14.5% for gross SPY. News added a modest return relative to price-only ablations, but reliable ranking skill and dependable benchmark outperformance were not established.

## 1. Research objective and scope

We seek a long-only system that combines past prices and company news to rank companies and improve investment decisions. This study separates changes in forecasting from changes in allocation. It compares five-session and 21-session targets, then uses a 21-session ranking signal for the shortlisted strategies. These are dimensionless ranking scores, not calibrated percentage-return forecasts. The original five-session system and report remain unchanged.

Figure 1. Expanded workflow. Representations, learning methods, fusion, and allocation are compared separately; missing news falls back to the price signal.

![Figure 1. Expanded workflow. Representations, learning methods, fusion, and allocation are compared separately; missing news falls back to the price signal.](../results/improvement/figures/architecture.png)


---

## 2. Data expansion and information timing

The company universe remains the current 50-company list. Prices use frozen Yahoo-derived histories [1], with earlier observations extending to 2010 and longer lookbacks where available. The source overlap was checked before joining adjustment bases. We engineered 51 features; learned price fits exclude the volume-surprise field because of unresolved historical volume semantics. No 2024 confirmation outcome was used to select the shortlist.

| News source | Role and measured size |
| --- | --- |
| Prepared FNSPID/Benzinga tables [2] | 146,663 article-company records after combined duplicate handling; current 2020-2023 company links and timing rules. |
| FNSPID external archive [2] | 81,220 extracted company-tagged rows before subsequent filtering/deduplication; many are headline-only and add earlier years. |
| Earlier headline archive [3] | Previously downloaded financial headlines; 15,910 retained source records after combined cleaning. |
| Public Yahoo-news archive [4] | Exactly 1 GiB of a pinned public file was downloaded by byte range. The combined corpus retained 19,117 later company records. |

Across sources, 268,379 article-company records became 240,344 after conservative URL/headline duplicate handling, producing 368,163 distinct headline or context texts. A valid dated headline is now usable even when an article body is absent. Direct-headline and context-only variants explicitly test whether broad source tags dilute company relevance.

Figure 2. Usable company-day news coverage. Earlier years remain incomplete. The 2024 archive slice covers part of the year; it supplies no 2025 news.

![Figure 2. Usable company-day news coverage. Earlier years remain incomplete. The 2024 archive slice covers part of the year; it supplies no 2025 news.](../results/improvement/figures/coverage_history.png)

Publication metadata is mapped to trading sessions using market closes. After-close stories enter the next session; date-only or timezone-ambiguous records use a conservative next-session rule. Windows contain at most five completed eligible sessions, with recency weighting and per-window headline deduplication. Later copied text is not assigned to an earlier source date. These checks cannot independently verify every website's original publication history.


---

## 3. Price, news, and fusion models

Price comparisons include relative-trend and volatility controls, regularized Ridge, shallow boosted regression, date-grouped pairwise ranking, histogram boosting, and extra trees [8]. Inputs cover short and long price changes, volatility, moving-average comparisons, market state, and sector peers. Date-centered outcomes and percentile targets reduce the old model's nearly always-positive common forecast. Annual fits are compared with scheduled quarterly refits and recency weighting.

News comparisons use training-only TF-IDF vocabulary, frozen MiniLM semantic embeddings [5], and frozen FinBERT sentiment [6], [7]. MiniLM retains a 384-number representation of headline or company context. FinBERT supplies tone probabilities. Company context is a local span around a verified name mention, rather than a generic introduction about a competitor. Regression layers are trained on the project outcomes. Encoder weights are not fine-tuned.

Figure 3. Fixed representative 21-session comparisons. Performance changes sign across years; richer representations and quarterly refits do not consistently solve the problem. Complete H5/H21 grids are retained separately.

![Figure 3. Fixed representative 21-session comparisons. Performance changes sign across years; richer representations and quarterly refits do not consistently solve the problem. Complete H5/H21 grids are retained separately.](../results/improvement/figures/representative_rank_grid.png)

| Fusion family | What is learned or combined |
| --- | --- |
| Fixed rank fusion | Price and news percentile ranks; news weights 5%, 15%, or 30%; exact price fallback without usable news. |
| Earlier-only learned weight | Estimate a conservative correction toward news from earlier completed out-of-fold outcomes; constrain news weight to 5%-30%. |
| Semantic residual correction | Ridge learns what an earlier price rank missed from company semantic features plus the price rank. Corrections are clipped and shrunk. |
| Early fusion | Training-only PCA of semantic features is joined to price features; Ridge or shallow boosting learns the company rank directly. |

Most learned price models remained weaker than simple trend controls. Selecting a simple quantitative branch is an empirical result, not evidence that the more complex models were successful. The selected historical champion still contains a trained semantic correction and a trained fusion stage.


---

## 4. Experiment design and safeguards

| Stage | Procedure |
| --- | --- |
| Seen development: 2020-2023 | Annual and quarterly earlier-to-later forecasts. Training excludes outcomes ending on or after each next forecast interval. These years are used for improvement selection. |
| Fusion training | Learned fusion uses earlier out-of-fold forecasts and completed outcomes. The first development year can use a fixed or price-only warmup. |
| Candidate selection | One candidate maximizes mean annual log excess over equal weight minus half its across-year variability. A second maximizes seen 2022-2023 return among nonnegative consistency scores. |
| Locked later confirmation | May 1-September 30, 2024 was chosen from news coverage counts only. Final learners use completed pre-2024 outcomes. Both candidates are held fixed; neither is reselected afterward. |
| Uncertainty | 2,000 circular resamples of 21-session date blocks. Intervals are nominal and do not adjust for the development search. |

Because 2022-2023 outcomes had already been examined in the original project, further improvement on those dates cannot be called a new untouched test. We recorded the coverage-based confirmation interval, candidate settings, and input hashes before opening later outcomes. The frozen shortlist was committed at 9048c1c before confirmation. All later forecasts were saved and hashed before the confirmation evaluation began.

Figure 4. All allocation attempts and the best seen replay so far. This is a development-search progression, not a sequence of independent discoveries or a deployment history.

![Figure 4. All allocation attempts and the best seen replay so far. This is a development-search progression, not a sequence of independent discoveries or a deployment history.](../results/improvement/figures/attempt_progression.png)

The search contains many related settings, overlapping outcomes, and correlated candidates. A best-so-far curve is therefore optimistic. Selection was bounded before later confirmation; a better later-performing candidate was not substituted afterward. Source-text versions, current-company selection, and pretrained encoder history remain limitations [9].


---

## 5. Historical replay: substantial development improvement

| 2022-2023 strategy | Total return | Interpretation |
| --- | --- | --- |
| Original combined system | 8.6% net | Original five-session forecast and cash/threshold holdings rule. |
| Equal-dollar initial buy/hold | 12.7% | All available companies bought equally once; initial modeled costs. |
| Original daily equal-weight reference | 17.4% | Gross daily-rebalanced benchmark used by the original report. |
| Monthly equal-weight control | 18.2% | Next-open rebalancing and costs, matched to the new engine. |
| Frozen robust primary | 20.6% | 95% three-month price rank + 5% context FinBERT rank. |
| Frozen seen-period champion | 33.5% | Six-month price rank + shrunk learned semantic residual. |
| SPY reference | 2.3% | Gross broad-market comparison over matching dates. |

Figure 5. The new historical replay materially exceeds the original combined curve, but the horizon and allocation policy also changed. It is seen development data.

![Figure 5. The new historical replay materially exceeds the original combined curve, but the horizon and allocation policy also changed. It is seen development data.](../results/improvement/figures/seen_equity_comparison.png)

The new simulator remains long-only: sell only owned adjusted units, never borrow cash, and trade at the next session's open. Fully invested rank tilts replace the old neutral-band cash rule. Weights are capped at 10%, with weekly or monthly schedules and 10 basis points (0.10%) per side. Fractional total-return-adjusted units make controls comparable. No final liquidation cost is charged. Capital growth must not be attributed solely to forecasting: market exposure, concentration, and allocation also changed.

The champion's maximum decline was -23.5%, with $3,201 in modeled costs. Its average 21-session daily ranking correlation was +0.031; the 95% interval [-0.050, +0.112] includes zero. A large historical return gap is not a statistically established ranking advantage.


---

## 6. Later confirmation: the benchmark advantage did not persist

| May-September 2024 | Return | Largest decline |
| --- | --- | --- |
| Robust primary | 15.0% | -13.9% |
| Seen-period champion | 15.8% | -15.3% |
| Monthly equal weight, net | 16.5% | -7.2% |
| Equal-dollar buy/hold, net | 15.9% | -7.7% |
| SPY reference, gross | 14.5% | Not tabulated here |

Figure 6. Fixed later confirmation over 104 replay sessions. Neither finalist beats cost-matched equal weight; the candidates were not reselected after this result.

![Figure 6. Fixed later confirmation over 104 replay sessions. Neither finalist beats cost-matched equal weight; the candidates were not reselected after this result.](../results/improvement/figures/confirmation_equity.png)

The champion returned 15.8% versus 16.5% for monthly equal weight, a difference of -0.63 percentage points. It exceeded gross SPY by +1.32 points. The robust primary exceeded SPY by only +0.45 points and also trailed equal weight. These short-period results do not support dependable benchmark outperformance.

For the champion, the nominal 95% interval for mean daily excess return over equal weight was [-0.166, +0.150] percentage points. This measures average arithmetic daily excess, not an interval for the terminal wealth difference. All finalist daily-excess and ranking intervals include zero. The champion's later 21-session ranking correlation was -0.108; only outcomes completed inside the confirmation window were scored.

The confirmation interval is short and source-limited, and uses a different news archive from much of training. Its purpose is to test whether a seen-period improvement carries forward, not to establish universal profitability. Further tuning on this interval would turn it into additional development data.


---

## 7. Did news add value beyond the price strategy?

Figure 7. News contribution relative to each candidate's own price-only ablation. Allocation, schedule, caps, and costs are identical within each comparison.

![Figure 7. News contribution relative to each candidate's own price-only ablation. Allocation, schedule, caps, and costs are identical within each comparison.](../results/improvement/figures/news_contribution.png)

| Candidate | Period | Fusion minus price |
| --- | --- | --- |
| Robust primary | Seen 2022-2023 | +0.035 pp |
| Champion | Seen 2022-2023 | +5.350 pp |
| Robust primary | Later confirmation | +0.821 pp |
| Champion | Later confirmation | +0.220 pp |

News improved the replay return of both selected candidates relative to their own price-only versions. The champion's improvement fell from about 5.35 percentage points on seen development dates to about 0.22 points later. The robust model's later increment was about 0.82 points. These are useful ablations, but small selected-sample differences do not prove a stable predictive effect.

Figure 8. Twenty within-date shuffled-correction controls per finalist, on seen dates only. Shuffling the learned correction is an exploratory diagnostic, not a causal or search-adjusted significance test.

![Figure 8. Twenty within-date shuffled-correction controls per finalist, on seen dates only. Shuffling the learned correction is an exploratory diagnostic, not a causal or search-adjusted significance test.](../results/improvement/figures/news_placebo.png)

None of the champion's 20 shuffled corrections matched its observed seen-period return, whereas 30% did for the robust candidate. The finalist itself was selected after a large search, so this is not a valid independent p-value. The later failure to beat equal weight is the stronger practical limit. Full unsuccessful price/news grids, quarterly-refit results, per-candidate forecasts, all equity curves, and training dates are retained for inspection.


---

## 8. Interpretation, reproducibility, and conclusion

The improvement effort succeeded in producing a substantially stronger historical portfolio demonstration and in isolating a measurable news contribution under identical trading rules. It did not establish a reliable forecasting or index-beating system. The highest-return development candidate failed to beat equal weight later, and its ranking intervals remain wide. Reporting that distinction is essential: optimizing a replay can improve its curve without solving prediction.

Important limitations are the fixed present-day company universe, incomplete earlier news, imperfect company association, source and text-version uncertainty, a change from five-session return forecasts to 21-session ranking scores, and a short later confirmation interval. Pretrained encoders are applied retrospectively to older data; this is not a claim of historical deployability. The 558 related allocation configurations create selection optimism. Portfolio costs are estimates, adjusted units are a modeling convention, and positive returns can reflect market exposure rather than forecast skill.

The original system remains on completion/full-system at 910cdfe. New code, data manifests, frozen settings, all attempted forecasts, portfolio ledgers, daily curves, ablations, placebo controls, and report figures live on improvement/robust-multimodal [10]. The improvement dashboard separates seen development from later confirmation and labels ranking scores correctly. Raw 1 GiB news bytes and large embedding caches are local; exact source revision, byte range, source URLs, and hashes support regeneration. The final selected models and compact dashboard assets are preserved.

## References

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
