# Run the completed BullsEye system

Use branch **`completion/full-system`**. The default dashboard uses real saved
2021 validation and 2022-2023 test forecasts. No API key or training run is
needed to view it.

## 1. Install and launch

From the repository root, in PowerShell:

```powershell
git lfs install
git lfs pull
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-final.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

For dashboard viewing only, install `requirements-dashboard.txt` instead of the
full training requirements. Its saved assets work without the large news CSVs.

Open **http://localhost:8501**. On this machine, the completed environment and
server are already set up. `Start-BullsEye.ps1` also launches the existing
environment. Python 3.14 was used for the recorded run; package versions are in
`results/final_system/environment.json`. CPU inference works; GPU inference is
optional. For GPU torch 2.10, use matching torchvision 0.25 if torchvision is
installed. FinBERT does not require vision features, but an incompatible inherited
torchvision installation can prevent Transformers from loading BERT.

## 2. Open the submission material

- Final PDF: `output/pdf/BullsEye_Final_Report.pdf` (8 pages).
- Portable submission: `output/BullsEye_Submission.zip` (generated locally;
  recreate with `python -m bullseye.submission`).
- Editable report: `reports/BullsEye_Final_Report.md`.
- Build decisions and issues: `docs/BUILD_LOG.md`.
- Concrete review cases: `docs/REVIEW_EXAMPLES.md`.
- Every development candidate: `results/final_system/validation_experiments.csv`.
- Historical + completion attempts: `results/final_system/all_development_experiments.csv`.
- Machine-readable stage log: `results/final_system/events.jsonl`.
- Final metrics: `results/final_system/test_metrics.csv`.
- Paired uncertainty estimates: `results/final_system/paired_rank_differences.csv`.
- Saved test forecasts: `results/final_system/test_predictions.csv`.
- Combined simulator handoff: `results/final_system/combined_predictions_test.csv`.
- Real simulator outputs: `results/final_system/portfolio/test/`.
- Data/model hashes: `results/final_system/data_manifest.json`,
  `finbert_manifest.json`, `frozen_config.json`, and `test_started.json`.

The older `fusion.run --demo` path is still a synthetic connection check. It
is not the final experiment. Use the `bullseye` pipeline for the real results.

## 3. Restore the exact frozen prices and trained artifacts

```powershell
.\.venv\Scripts\python.exe -m bullseye.bootstrap
```

This expands the compressed frozen sources under `data/reproducibility`, builds
the original 30-session price examples if necessary, checks hashes, and restores
saved model artifacts from `artifacts/final_system` into ignored `models/`.
It does not fetch updated Yahoo history. Headlines and article references are
read from the existing prepared Git LFS news tables.

## 4. Reproduce training in a separate run

Use a **new study name** so the original frozen test is preserved:

```powershell
.\.venv\Scripts\python.exe -m bullseye.bootstrap
.\.venv\Scripts\python.exe -m bullseye.run --study reproduction_01
```

This prepares inputs, extracts FinBERT features, tries the bounded candidate
settings, trains honest chronological fusion examples, chooses validation
settings, freezes them, generates test forecasts before reading test targets,
runs the long-only replay, and verifies the output. New artifacts go under
`results/reproduction_01`, `data_local/reproduction_01`, and
`models/reproduction_01`. GPU numerical behavior can introduce small differences;
use the committed forecasts for the exact reported figures. A reproduction is
not a new independent held-out test and must not become a tuning opportunity.

Use `--stop-after validation` to inspect development results before continuing.
The runner resumes completed stages. A test-start marker blocks an accidental
second evaluation after a partial test; diagnose a partial run without deleting
the original evidence. A genuinely new experiment requires a new study name.

To verify the existing final run after restoring its caches:

```powershell
.\.venv\Scripts\python.exe -m bullseye.prepare
.\.venv\Scripts\python.exe -m bullseye.sentiment
.\.venv\Scripts\python.exe -m bullseye.verify
```

Do not call `train validation` or `portfolio freeze` to overwrite the completed
study: those commands intentionally refuse once frozen. Rebuilding deterministic
input caches does not retrain or select models.

## 5. Tests and report generation

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_final_system.py fusion/tests price_only_v2/tests --import-mode=importlib -q
Push-Location simulator
..\.venv\Scripts\python.exe -m pytest tests -q
Pop-Location
.\.venv\Scripts\python.exe -m bullseye.report
```

The test suites cover 28 checks. Saved-model verification separately recomputes
metrics, checks forecast keys and fallback behavior, verifies chronological
fusion boundaries, and checks saved model inference. The report generator reads
the saved final run; it never selects or refits models.

## Final input/output contract

Each model example is keyed by `ticker` and `prediction_date`, with 30 completed
company/SPY price sessions and the eligible five-session company news window.
Every shared forecast CSV uses exactly:

```text
ticker,prediction_date,model_name,predicted_excess_return
```

Forecasts are decimal returns. Convert to percentage points once for display or
the simulator. No usable news produces a price fallback, not zero sentiment.
Rankings sort the combined forecast descending; thresholds create buy, neutral,
and reduce-if-owned zones. A reduction signal is not a short position. The
dashboard and simulator use the same saved forecasts.

## Results to state accurately

Final full-universe ranking correlations: price **-0.0032**, selected neural
fusion **-0.0075**. Neither interval excludes zero. The gate has a small positive
test score but was not the validation-selected method. No final-test result
justifies a model switch or a claim of reliable prediction skill.

The combined strategy returned **8.6%** after modeled costs in 2022-2023; the
equal-weight gross reference returned **17.4%**. Portfolio growth alone does not
demonstrate prediction accuracy. The research result is an implemented,
reproducible comparison with negative predictive findings.
