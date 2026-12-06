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
