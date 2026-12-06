# Improvement study outputs

The original system remains on `completion/full-system` at `910cdfe`.
Start with [the guide](../../RUN_IMPROVEMENT_STUDY.md) and the
[report](../../reports/BullsEye_Improvement_Report.md).

| Output | What it records |
| --- | --- |
| `all_portfolio_attempts.csv` | All 558 model/allocation development trials, in recorded attempt order |
| `price_experiments.csv`, `news_experiments.csv` | Annual ranking results for 25 price and 20 news specifications |
| `joint_experiments.csv`, `fusion_prediction_experiments.csv` | Two early-fusion and 84 late-fusion variants |
| `all_*_forecasts.parquet` | Saved company-date forecasts for every model attempted |
| `curves/` and `trials/` | Per-attempt daily replay curves and exact settings/results |
| `frozen_shortlist.json` and `.sha256` | Two finalists fixed before later outcomes were examined |
| `confirmation_started.json` | Hash of the later predictions written before scoring |
| `confirmation_*metrics.csv` | Later portfolio and ranking results, including uncertainty |
| `news_incremental_contribution.csv` | News versus identical price-only allocation rules |
| `news_correction_placebos.csv` | Exploratory shuffled-news corrections; not independent significance tests |
| `events.jsonl` | Timestamped research and engineering log |
| `figures/` | Ten report-ready plots/diagrams |
| `verification.json` | Frozen-hash, return-replay, and model-inference checks |

The champion earned 33.51% after costs in **already seen 2022–2023**,
versus 28.16% without news and 18.20% for monthly equal weight.
In the later May–September 2024 confirmation it earned **15.84%**, versus
15.62% without news, **16.47% for equal weight**, and 14.52% for SPY gross.
Neither finalist demonstrated a reliable advantage over equal weight later.
The later results were not used to reselect the finalists.

New predictions are **21-session ranking scores**, not percentage-return
forecasts. Allocation changes contribute to the improvement over the original
five-session system. All comparisons must retain their stated dates, costs,
benchmark definitions, and development/confirmation labels.
