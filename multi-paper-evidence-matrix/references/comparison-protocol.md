# Comparison Protocol

## 1. Unit of analysis

- Primary unit: document (paper/report/table) identified by `source_document_id`.
- Comparison unit: `(source_document_id, field_id)`.
- Evidence anchor: `paragraph_id` or exact page/table/figure locator plus verbatim `quote`.
- Every quantitative comparison includes metric, unit, material/dataset, pollutant (when applicable), budget/scale (when applicable), and method/conditions.

## 2. Common-field definition rules

1. Write the definition before reading for values; do not adapt definitions after peeking at convenient numbers.
2. Record `unit_rule` and `missing_rule` for every field.
3. Keep original units; convert only with a documented exact conversion and store both original and normalized values.
4. “Not reported”, “not measurable”, and “not comparable” are three different states:
   - `not_reported`: checked the document, field absent;
   - `unclear`: text/table/OCR ambiguous or conflicting;
   - `noncomparable`: value exists, but definition/unit/dataset/material/condition prevents comparison.

## 3. Comparability axes (mandatory for this task family)

| Axis | Compatible when | Incompatible examples | Required action |
|---|---|---|---|
| task | same research question/task definition | different target task or outcome framing | split tasks; no pooled claim |
| metric | same measured outcome & definition | removal efficiency vs adsorption capacity; accuracy vs F1 | separate metrics |
| unit | same unit or exact documented conversion | mg/g vs %; μg/L vs mg/L without conversion | convert or mark noncomparable |
| material | same material class/composition | different adsorbents/catalysts/composites | do not pool materials |
| pollutant | same pollutant/dye/analyte | methylene blue vs methyl orange or unlike dyes | do not pool unlike dyes |
| budget | same budget/scale/cost basis | per kg vs per g; differing cost/time budgets | split or normalize explicitly only if exact |

Also record any workorder-specific axes: dataset version, population/sample, species/strain, temperature/pH, dose, instrumentation, baseline model, etc.

## 4. Matrix status vocabulary

- `supported`: non-empty value + verbatim quote + exact locator + source_document_id
- `not_reported`: checked full document; no value
- `unclear`: ambiguous/conflicting/OCR issue; no fabricated value
- `noncomparable`: value exists but excluded from common comparison; include context and reason
- `conflict`: supplied source or reviewers disagree; preserve both anchors
- `failed`: document unavailable/unparseable; record reason

## 5. Conflict attribution

Classify conflict into one or more supplied reasons:

- sample/population difference;
- method/setup or condition difference;
- material/pollutant/dataset difference;
- metric/unit/definition difference;
- budget/scale difference;
- insufficient reporting (cannot attribute).

Only state a reason if the supplied documents support it. Otherwise write “无法根据所给材料归因”.

## 6. Synthesis rules

- First list comparable groups and their documents.
- Then state consistent / partial / conflicting / gaps with cell citations.
- Never pool across incompatible axes; if no subgroup is comparable, `quantitative_pooling.performed=false` with blocking axes.
- Keep negative and non-significant results separate from “no effect”.
- Do not generalize from one material/pollutant/dataset to all.
