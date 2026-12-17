# Minimal Synthetic Example (Illustrative Only)

This is a synthetic example for invocation testing; it is not a formal case answer.

## Synthetic data

Six rows in an `example.csv` with columns `group` (A/B) and `response` (continuous).

## Expected workflow

1. `profile_data.py --input /input` reports 6 rows, 2 columns, no missing/duplicates.
2. Clean: no rows dropped; log before=after=6.
3. Compare A vs B: report n per group, mean/median/SD or IQR, an appropriate test, effect size and CI; if n is too small, state insufficiency rather than overclaim.
4. Save `cleaned_data.csv`, `figures/response_by_group.png`, `analysis_report.md` and `result.json`.
5. Run `validate_report.py --out-dir /app/output`.

## Example command

```bash
python /skills/weekly-skill/scripts/profile_data.py --input /input --out /app/work/data_profile.json
python /skills/weekly-skill/scripts/validate_report.py --out-dir /app/output --case /input/case.json
```

Do not copy this example as a fixed answer.