---
name: research-data-analysis-ledger
description: Plan, execute, and validate a multi-step scientific data analysis from raw CSV/TSV/SQLite tables to cleaning logs, statistics, publication-ready plots, report and result.json. Use for datasets such as UCI Concrete/Iris/Wine or any reproducible tabular analysis requiring data quality checks, appropriate tests, visualizations and traceable numbers.
---

# Research Data Analysis & Reproducibility Ledger

## Mission

Turn raw research tables into a **complete, reproducible analysis package**:

1. data inventory + quality profile (missingness, duplicates, types, outliers);
2. explicit cleaning/preparation rules and before/after audit counts;
3. correct descriptive statistics and hypothesis tests with assumptions, effect sizes, confidence intervals and multiple-comparison handling where relevant;
4. charts whose encodings match the data and uncertainty definition; and
5. a report whose numbers are computed from code and match `result.json`.

A result without its cleaning rules, code, reproducible numbers and quality checks is incomplete.

## Hard priorities (in order)

1. **Never invent or hand-copy data.** Every reported number must be computed by executed code from the supplied data.
2. **Read before computing.** Inspect schemas, data dictionaries, units, types and actual data values before choosing tests or plots.
3. **Log every cleaning step.** Record rule, rows/values affected, before/after counts, and why; never silently drop/impute outliers or duplicates.
4. **Match method to design.** Check distribution, variance, independence, sample size and pairing before selecting a test; use robust alternatives when assumptions fail.
5. **Report effect + uncertainty + n.** Do not rely on p-values alone; distinguish statistical significance from practical significance.
6. **Charts must not mislead.** Label axes/units, state error-bar meaning and n, preserve zero/scale honestly and avoid chart types that obscure uncertainty.
7. **Preserve reproducibility.** Save executable code, data snapshot hashes, environment/package versions, output manifest and run logs.
8. **Be explicit about limits.** Missing values, failed queries, ambiguous columns and unresolved anomalies are reported, not hidden.

## Read-first resources

- `references/analysis-protocol.md` — data profiling, cleaning, test selection, effect sizes, visualization and reporting rules.
- `references/output-contract.md` — output files and `result.json` contract.
- `scripts/profile_data.py` — standard-library CSV/TSV/SQLite profiler (works without pandas).
- `scripts/analysis_toolkit.py` — optional pandas/numpy/scipy/matplotlib helpers for cleaning, assumption checks, group tests, effect sizes and plots.
- `scripts/validate_report.py` — deterministic output / artifact / numeric consistency checker.
- `examples/README.md` — synthetic minimal example.

## Input discovery

Inspect the supplied input tree first (likely `/input`):

- `case.json` / `input.json` (case id, task, questions, output_contract, data paths)
- `task.md` and any data dictionary or README
- all data files: `.csv`, `.tsv`, `.sqlite`/`.db`, and any other supplied tables
- do not assume file names or table names: discover and record them.

Start with:

```bash
python /skills/weekly-skill/scripts/profile_data.py --input /input --out /app/work/data_profile.json
```

If paths differ, pass the actual input path or a specific data file. Then read the profile and inspect the raw data dictionary/task questions.

## Eight-gate workflow

### Gate 1 — Lock the brief and output contract

Write `/app/work/analysis_plan.md` with:

- case_id and exact research/analysis questions
- unit of analysis (row/subject/sample) and identifiers
- datasets/tables/files and joins/relationships
- target variables, grouping variables, covariates and units
- required outputs and any `output_contract` field names from `case.json`
- constraints (e.g. no external data, no invented values)

### Gate 2 — Inventory and profile data

For every supplied data file/table record:

- path, SHA-256 hash, size, table/sheet names
- row count, column names, data types, missing counts/rates, duplicate rows
- numeric summary (count, mean, median, SD, min, quartiles, max)
- categorical value counts / top values and rare/unknown labels
- preliminary quality flags: constant columns, high-cardinality ID columns, missing-heavy columns, impossible/negative values where domain rules say so, duplicate keys, outliers (IQR / z-score as exploratory only)

Do not drop or alter data during profiling. Inspect suspicious flags against the data dictionary and task.

### Gate 3 — Write the analysis plan before running inferential tests

Specify:

1. primary and secondary questions;
2. inclusion/exclusion and missing-data rules for each variable;
3. duplicate handling rule (exact duplicates vs legitimate repeated measures; do not remove repeated measures blindly);
4. outlier rule: report as exploratory, use winsorization/removal only when justified, and include a sensitivity check where feasible;
5. descriptive statistics and grouping levels;
6. for each inferential question: outcome, predictor/group, test choice, assumptions, effect size, CI level, multiple-comparison method if multiple tests;
7. charts (type, x/y, grouping, error bars, sample size labels);
8. reproducibility plan: save the actual analysis script and run log.

### Gate 4 — Clean and prepare with an audit trail

Use explicit deterministic rules in code (save as `/app/work/analysis.py` or a small script set). Record in `cleaning_log.json` / `cleaning_log.md`:

- original row count and each rule applied;
- rows/values affected per rule;
- resulting row count;
- imputation or exclusion decisions and why;
- derived columns formulas and units;
- type coercions and invalid-value counts;
- duplicate key/row counts before/after;
- outlier flags and any action.

Rules:
- Preserve a raw snapshot hash; do not overwrite source files.
- Keep an untouched raw copy and write processed data to `/app/output/cleaned_data.csv` (or per-table CSVs).
- Do not silently fill missing values with 0; distinguish structural zero from missing.
- If SQLite is supplied, inspect schema with `sqlite3` / `PRAGMA table_info` before querying; record queries and row counts.
- For repeat-measure data, do not treat all rows as independent.

### Gate 5 — Run statistics correctly

At minimum report:

- n per group/condition, mean/median, SD/IQR, min/max (units attached);
- inferential test name, statistic, degrees of freedom (if applicable), exact p-value (or clearly stated threshold only when task asks), and effect size with SE/CI;
- assumption checks (Shapiro/Levene or residual diagnostics where appropriate); if violated, use Welch/Mann-Whitney/Kruskal-Wallis/robust methods and explain;
- for >2 groups, account for multiple comparisons (e.g. Holm or Benjamini-Hochberg) and state method;
- for correlation/regression: sample size, slope/coefficient with CI, R² or appropriate fit metric; do not infer causation from observational data;
- if regression: report diagnostics (residuals, multicollinearity if multiple predictors, influence/outliers) and model specification;
- never say “no difference” solely because p>0.05; say “no statistically significant evidence of difference at α=…”, and report effect/CI.

If the task is prediction/classification rather than inference, use an appropriate train/test or cross-validation protocol; record split seed and metrics (accuracy is not enough for imbalanced classes).

### Gate 6 — Visualize honestly

Choose chart type by task:

| Task | Preferred chart | Required annotations |
|---|---|---|
| continuous outcome by group | box/violin + jittered points, or mean ± CI bar | n, unit, error-bar definition |
| two continuous variables | scatter with trend/regression line | n, unit, correlation/CI |
| distribution comparison | overlaid density/histogram or boxplot | group labels, n |
| categorical composition | stacked/grouped bar with counts/proportions | counts and denominator |
| model fit | observed vs predicted + residual plot | R²/RMSE and split identity |
| survival/time-to-event | Kaplan-Meier if data support it | risk table / censoring if relevant |

Rules:
- label axes with units; do not truncate axes to exaggerate differences unless clearly justified;
- define error bars (SD, SE, 95% CI) in caption;
- do not use pie charts for many categories; avoid dual axes unless necessary;
- save PNG at readable resolution and SVG/PDF where practical; record chart code;
- ensure plotted summary values match numerical results.

### Gate 7 — Write the report and result.json

Write `/app/output/analysis_report.md` with:

1. **Task & data**: case_id, files/tables, n, units, data dictionary;
2. **Cleaning & quality**: missingness, duplicates, outlier handling, before/after counts;
3. **Methods**: analyses/tests, assumptions checks, effect sizes, multiple-comparison handling;
4. **Results**: exact computed numbers, test statistics/CI, tables, figure references;
5. **Interpretation & limitations**: scope, assumptions, uncertainty, no causal overreach;
6. **Reproducibility**: commands, script path, code version/package versions, artifact list.

Write `/app/output/result.json` with all case-required `output_contract` fields and at least:

- `case_id`, `status` (`completed` / `partial` / `unable_to_determine`), `summary`
- `data_summary` (files/tables, rows, columns, hashes)
- `quality_checks` (missing/duplicates/outliers)
- `cleaning_log`
- `results` / `metrics` (all numeric answers and statistics, machine-readable)
- `artifacts` (paths to cleaned data, figures, report, logs, script)
- `sources` (input files + hashes)
- `uncertainties` / `limitations`
- `analysis_log` (key steps and environment versions)

The report and result.json must agree: report every key number in result.json, and no report number should be invented by prose.

### Gate 8 — Validate and self-audit

Run:

```bash
python /skills/weekly-skill/scripts/validate_report.py --out-dir /app/output --case /input/case.json --report /app/work/validation_report.json
```

If paths differ, pass actual paths. Fix all structural/artifact errors before finalizing.

Self-audit:

- [ ] Raw data untouched; SHA-256 recorded.
- [ ] Every cleaning rule logged with before/after counts; no silent row loss/imputation.
- [ ] Every inference has n, effect size/uncertainty, assumptions check and exact test name.
- [ ] Multiple comparisons handled when relevant.
- [ ] No p>0.05 claimed as proof of equality; no causation from observational data.
- [ ] Chart labels/units/error-bar definition/n are present; plots match results.
- [ ] Report numbers match `result.json` and `cleaning_log.json`.
- [ ] Executed script and output manifest are saved; outputs exist.
- [ ] Missing/failed/ambiguous items are listed in `uncertainties` and status is `partial` when required scope is incomplete.

## Failure and uncertainty rules

- **Missing table/file**: record the missing item, complete supported parts, use `partial`; do not fabricate.
- **Ambiguous column meaning**: report the ambiguity, check data dictionary, use a clearly labeled assumption or stop that analysis.
- **Failed query/parse**: save the error/log and mark affected output `failed` / `unclear`.
- **Small n or assumption failure**: report it; use exact/nonparametric or sensitivity analysis; do not overclaim.
- **Outliers dominate a result**: show analysis with and without the pre-specified rule, and keep raw values.
- **Partial completion**: write partial deliverables early and mark unresolved items explicitly.
