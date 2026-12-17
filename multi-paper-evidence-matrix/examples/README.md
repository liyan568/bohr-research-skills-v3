# Minimal Synthetic Example (Illustrative Only)

This example is synthetic and is not a formal case answer.

## Synthetic input facts

- D1: material = activated carbon; pollutant = methylene blue; metric = removal 82%; unit = %; budget = 1 g/L.
- D2: material = activated carbon; pollutant = methyl orange; metric = removal 34%; unit = %; budget = 1 g/L.

## Expected behavior

- Fill `(D1, material)`, `(D1, pollutant)`, `(D1, metric)` and the D2 cells with verbatim quotes and paragraph IDs.
- Mark task/metric/unit/material/budget as compatible and pollutant as incompatible.
- Do **not** pool the 82% and 34% values or compute an average; report them separately with the pollutant difference as the blocking reason.

## Example command

```bash
python /skills/weekly-skill/scripts/validate_matrix.py --input /app/output/evidence_matrix.json --report /app/output/validation_report.json
python /skills/weekly-skill/scripts/build_matrix_artifacts.py --input /app/output/evidence_matrix.json --out-dir /app/output
```

## Example result shape (excerpt)

```json
{
  "case_id": "synthetic-example",
  "documents": [{"source_document_id": "D1"}, {"source_document_id": "D2"}],
  "comparability_checks": [{"axis": "pollutant", "status": "incompatible", "documents": ["D1", "D2"], "reason": "methylene blue vs methyl orange"}],
  "synthesis": {"quantitative_pooling": {"performed": false, "reason": "pollutant axis incompatible"}}
}
```
