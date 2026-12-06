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
