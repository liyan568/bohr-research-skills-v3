# Output Contract

Write under `/app/output/` (or the output path required by the case):

1. `analysis_report.md` — human-readable report with methods, results, figures, limitations, reproducibility.
2. `result.json` — machine-readable final result.
3. `cleaned_data.csv` (and/or per-table cleaned files) — processed data, column names and rules documented.
4. `figures/` (or individual figure files) — PNG/SVG/PDF figures referenced in the report.
5. `cleaning_log.json` and `cleaning_log.md` — rules and before/after counts.
6. `analysis_log.json` — executed commands/scripts, package versions, key checks.
7. `validation_report.json` — output from validate_report.py.
8. copy of the executed analysis script under `artifacts` or `analysis.py`.

## result.json fields

Required minimum:

- `case_id` (from case.json)
- `status`: completed | partial | unable_to_determine
- `summary`: concise factual summary with the main result(s)
- `data_summary`: input files/tables, hashes, n rows, columns/types
- `quality_checks`: missing/duplicates/outliers/other data issues
- `cleaning_log`: list of rules with before/after counts
- `results` / `metrics`: all computed numbers (nested dictionaries/lists are fine)
- `artifacts`: list of relative file paths that exist
- `sources`: input files with hashes
- `uncertainties` and `limitations`
- `analysis_log`: scripts, commands, package versions, assumptions

If `case.json` contains `output_contract`: include every required field name exactly as specified, even if the value is null or a partial result. Extra fields are allowed unless prohibited.

## Report rules

- Clearly separate observed results, interpretation, and limitations.
- State exact test names, group n, effect size with CI, p-values and multiple-comparison correction.
- Include figure captions with error-bar definition and n.
- Mention all cleaning decisions and dropped/imputed rows.
- Do not claim causality from observational data or equivalence from p>0.05.
- Do not include account secrets, API keys or tokens.

## Validation

Run `python /skills/weekly-skill/scripts/validate_report.py --out-dir /app/output --case /input/case.json`.
The validator checks required files, result.json fields, output_contract keys, artifact existence, and flags report numbers not found in result.json (warnings).