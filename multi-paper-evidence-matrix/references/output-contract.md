# Output Contract

The Skill writes these artifacts under `/app/output/` (or the output directory requested by the case):

1. `evidence_matrix.json` — structured matrix + comparability checks + synthesis + uncertainties.
2. `validation_report.json` — validator output (must have `ok=true` for a completed delivery).
3. `comparison_matrix.csv` — one row per cell, preserving IDs, statuses, values, units, locators, quotes.
4. `comparison_report.md` — human-readable common-field comparison + comparability groups + conflicts/gaps.
5. `result.json` — final structured response, including `case_id`, `status`, `summary`, `comparability_checks`, `synthesis`, `sources`, `artifacts`, and every field required by the case/workorder `output_contract`.

## evidence_matrix.json minimum fields

- `schema_version`
- `case_id`
- `question`
- `field_definitions`[] with `field_id`, `name`, `definition`, `unit_rule`
- `documents`[] with `source_document_id`, `title`, `file`, `sha256`
- `cells`[] with `source_document_id`, `field_id`, `status`, `value` (only when supported/conflict/noncomparable), `unit`, `quote`, `paragraph_id`, `page`, `confidence`, `context`
- `comparability_checks`[] with `axis`, `status`, `documents`, `values`, `reason`
- `synthesis` with `consistent_findings`, `partial_consistency`, `conflicts`, `gaps`, `comparability_summary`, `quantitative_pooling`
- `uncertainties`[]

## result.json rules

- If the input case provides `output_contract`, reproduce every required field name exactly; do not rename it. Additional helpful fields are allowed unless forbidden.
- Always include `case_id`, `status` (`completed` | `partial` | `unable_to_determine`), `summary`, `artifacts`, `sources`, `uncertainties`.
- If any document or required field is incomplete, use `partial` / `unable_to_determine` and state the missing items specifically. Never label a failed extraction as completed.

## Citation/locator rules

- Supported claims use `source_document_id` + `paragraph_id` or page/table/figure ID + verbatim quote.
- Synthesis items cite cell IDs or `(source_document_id, field_id)` pairs.
- Do not include bare “Author et al.” assertions without the document ID and locator.
