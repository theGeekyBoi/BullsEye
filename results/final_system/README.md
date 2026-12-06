# Completed BullsEye research run

All model-comparison figures here use real prepared news and frozen historical
prices. Synthetic adapter demonstrations from earlier branches are excluded.

## Main findings

| Population / method | 2022-2023 daily ranking correlation | 95% block interval |
| --- | ---: | ---: |
| Full universe: price XGBoost | -0.003165 | [-0.061368, +0.053272] |
| Full universe: selected neural fusion | -0.007467 | [-0.027843, +0.013008] |
| Matched news: TF-IDF news | -0.000177 | [-0.032358, +0.033002] |
| Matched news: FinBERT regression | -0.015049 | [-0.049578, +0.018318] |

There is no established ranking advantage. The changing-weight gate had a small
positive test score but was not selected on validation; no post-test switch was
made. The selected combined portfolio returned 8.6061% after modeled costs,
compared with 17.4284% for the gross equal-weight reference. Portfolio growth
does not prove predictive skill.

## Files

- `validation_experiments.csv`: all 18 final development candidates and controls.
- `development_round1/`: retained results before adding shallow XGBoost.
- `all_development_experiments.csv`: 191 historical/final log rows, including
  multiple folds and repeated configurations. These are not 191 independent
  model discoveries or independent statistical replications.
- `validation_metrics.csv` / `test_metrics.csv`: matched and full comparisons.
  `period=all` is the aggregate; 2022/2023 rows are descriptive subperiods.
- `test_predictions.csv`: four-column forecasts for all reported models.
- `combined_predictions_test.csv`: final full-universe simulator handoff.
- `test_company_days.csv`: actual outcomes, component forecasts, missing-news
  flags, and experimental gate weights for audit/dashboard use.
- `test_unscored_*`: the predictions saved before opening final outcomes.
- `fusion_training_oof.csv`: 4,200 honest earlier-to-later 2020 forecasts used
  to fit the neural combiner and gate.
- `frozen_config.json` / `.sha256`: selected settings frozen before testing.
- `test_started.json`: prediction hash and final training/test sizes.
- `paired_rank_differences.csv`: paired ten-session block intervals.
- `portfolio/`: real validation/test trades, holdings, equity, and benchmarks.
- `portfolio_test_cost_sensitivity.csv`: 0/10/20-bps-per-side scenarios.
- `prediction_behavior.csv`, `*_gate_diagnostics.csv`, `test_monthly_metrics.csv`,
  `test_company_metrics.csv`, and `*_largest_errors.csv`: descriptive diagnosis.
- `review_examples.json`: concrete time, split, duplicate, and fallback checks.
- `data_manifest.json`, `finbert_manifest.json`, `environment.json`: provenance.
- `verification.json`: saved-output/model inference checks.
- `events.jsonl`: actual execution events, including both validation passes.
- `dashboard_*.parquet`: compact real data for displaying the saved run.

The main report is [BullsEye_Final_Report.pdf](../../output/pdf/BullsEye_Final_Report.pdf).
Use [RUN_FINAL_SYSTEM.md](../../RUN_FINAL_SYSTEM.md) for setup and reproduction.
