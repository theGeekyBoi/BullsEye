# Final report handoff

Everything is consolidated on [Final-Bullseye-Implementation](https://github.com/theGeekyBoi/BullsEye/tree/Final-Bullseye-Implementation).

Start with [FINAL_IMPLEMENTATION_AND_REPORT_GUIDE.md](FINAL_IMPLEMENTATION_AND_REPORT_GUIDE.md).
It explains the full system, data, every experiment family, all results, tests,
limitations, and which plots/tables to use. It includes the complete experiment
tables and development logs as appendices.

Both PDF reports and editable drafts are included:

- [Original system PDF](output/pdf/BullsEye_Final_Report.pdf) / [Markdown](reports/BullsEye_Final_Report.md).
- [Improvement PDF](output/pdf/BullsEye_Improvement_Report.pdf) / [Markdown](reports/BullsEye_Improvement_Report.md).

The branch also contains the code, dashboards, saved models, forecasts, replay
results, all 558 improvement configurations, 14 main research figures, older
proposal/handoff material, portable packages, and verification logs.

The key result: fusion improved to **33.51% on already seen 2022–2023 data**,
but returned **15.84% in the later 2024 check**, below monthly equal weight at
**16.47%**. News added 5.35 percentage points historically but only 0.22 later.
Do not call 33.51% an untouched-test result or claim reliable market beating.

Use both report drafts to write one final paper. The main guide gives a suggested
structure, exact result sources, figure captions, reference lists, and a final
submission checklist. All 34 automated checks passed, both saved-output verifiers
passed, and both dashboards passed their completed smoke checks. The initial
dashboard timeout is retained in the verification folder for transparency.

Clone with `git clone --branch Final-Bullseye-Implementation https://github.com/theGeekyBoi/BullsEye.git`.
Run `git lfs install` and `git lfs pull` for the prepared data. The dashboards
can display the committed saved results without retraining or raw-news downloads.
