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
