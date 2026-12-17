---
name: multi-paper-evidence-matrix
description: Build a source-traceable, common-field comparison matrix for multiple research papers or corpus documents from a workorder, test comparability on task/metric/unit/material/pollutant/budget (and domain axes), and produce conflict-aware synthesis without pooling unlike datasets or dyes. Use for multi-document comparison, evidence synthesis, systematic review tables, or multi-paper question answering that requires exact document and paragraph locators.
---

# Multi-Paper Evidence Matrix & Traceable Synthesis

## Mission

Turn a multi-document research question into a **comparison first** deliverable:

1. a common-field evidence matrix covering all supplied documents;
2. exact source locators (source_document_id + paragraph_id / page / table / figure caption) for every supported value;
3. explicit comparability checks before any quantitative synthesis;
4. consistency / partial-consistency / conflict / gap findings with reasons; and
5. honest handling of unreported, unclear, conflicting, and noncomparable conditions.

A single-paper summary does **not** satisfy a multi-document comparison. Do not pool or average unlike datasets, populations, materials, pollutants, metrics, units, or budgets.

## Hard constraints (priority order)

1. **Only supplied corpus is authority.** Do not use the web or outside knowledge to fill missing facts or citations.
2. **Every supported cell has a locator.** Require `source_document_id` and `paragraph_id` (or page/table/figure locator when paragraph IDs do not exist). A value without a locator is not supported.
3. **Common definition before extraction.** Every column has a definition and value rule; otherwise rows are not comparable.
4. **Comparability before synthesis.** Test at least `task`, `metric`, `unit`, `material`, `pollutant`, `budget`, plus any workorder-specific axes, before any quantitative pooling.
5. **Retain noncomparability and gaps.** Do not convert `not_reported` / `unclear` / `noncomparable` into a zero or an implied “no effect”.
6. **No invented reconciliation.** If conflict cannot be attributed from supplied materials, say so.
7. **Exact quotes.** Keep original-language quotes verbatim for every supported value; translations are auxiliary and must be marked.

## Read-first resources

- `references/comparison-protocol.md` — field dictionary, extraction rules, comparability and conflict rules.
- `references/output-contract.md` — exact output files and result.json shape.
- `scripts/validate_matrix.py` — structural and traceability validator.
- `scripts/build_matrix_artifacts.py` — build CSV/Markdown/result.json artifacts from a matrix JSON and validate.
- `scripts/inventory_inputs.py` — inventory input files and compute hashes.

## Inputs to locate

At evaluation time, read:

1. `/input/case.json` (or the actual case path under `/app/input` / working directory)
2. `/input/comparison-workorder.json` — the organizer workorder; also search recursively if path differs
3. `task.md` and any instruction files
4. **all** supplied corpus documents / tables / PDFs under `/input` (or paths named in the workorder)

If the workorder lists document IDs and files, use those exact IDs. If not, derive a stable `source_document_id` from the filename stem and record the mapping in `corpus_inventory.json`.

Start with:

```bash
python /skills/weekly-skill/scripts/inventory_inputs.py --input /input --out /app/work/corpus_inventory.json
```

If paths differ, pass the actual input directory. Inspect the workorder JSON and every document before defining fields.

## Seven-gate workflow

### Gate 1 — Lock the workorder and question

Record in `/app/work/plan.md`:

- case_id, exact question, requested output schema / output_contract
- document list (count, types, IDs, hashes)
- required comparison axes and any units/domain constraints (e.g. pollutant, dye, material, budget)
- any explicit prohibition (e.g. “do not pool unlike datasets or dyes”)
- required artifacts and whether `result.json` must contain output_contract fields

If the workorder is missing or ambiguous on fields, state a minimal field set (below) and keep the interpretation explicit.

### Gate 2 — Parse and index every document

For each document:

1. read the original file; do not rely only on its title or metadata;
2. preserve a stable `source_document_id` and document hash;
3. assign `paragraph_id` to each paragraph/chunk (or use supplied IDs); keep page/section/table/figure locator;
4. preserve original wording; do not normalize quotes until after recording the verbatim quote;
5. record parse warnings (scanned PDF, missing text, ambiguous table, truncated section).

Do not proceed to extraction if a document is unread. Record failed files as `unclear` / `failed` with reasons.

### Gate 3 — Define the common field dictionary

Use the workorder's fields if given. Otherwise define a comparability-first default set:

1. `task_or_question` — what the document studies/asks
2. `dataset_or_material` — data/sample/material/system
3. `method_or_condition` — design, setup, conditions, treatment/control
4. `metric_and_unit` — primary outcome/metric with exact unit
5. `key_quantitative_result` — effect/value with direction and uncertainty if reported
6. `main_conclusion` — consistency/conflict with other docs; claim strength
7. `limitations_or_gaps` — author-stated limitations or explicit `not_reported`

For every field record: definition, allowed value form, unit rule, whether required, and acceptable status values.

### Gate 4 — Extract the common-field matrix

Create one cell per `(source_document_id, field_id)`. Allowed statuses:

- `supported` — direct evidence + verbatim quote + exact locator
- `not_reported` — full document checked; field absent
- `unclear` — ambiguous/OCR/table issue; cannot determine reliably
- `conflict` — supplied source contains conflicting values or team reviewers disagree
- `noncomparable` — value exists but not comparable under the common definition; record reason/context
- `failed` — document could not be parsed

For every `supported` cell record:

- exact `quote` (original language)
- `paragraph_id` (or page/table/figure locator) and `source_document_id`
- normalized value + original value + exact unit
- context axes needed for comparability: task, metric, unit, material, pollutant, budget, dataset, conditions (as applicable)
- confidence / verification note if extraction is ambiguous

Never let a value come from another document. Never fill a missing cell from background knowledge. A qualitative cell can be `supported` with a short verbatim quote and locator.

### Gate 5 — Test comparability before any synthesis

For each required axis (mandatory: `task`, `metric`, `unit`, `material`, `pollutant`, `budget`; plus workorder axes), create a record:

- `compatible` — same construct/unit/condition after documented normalization
- `incompatible` — different datasets, materials, pollutants, units, budgets, metrics, or tasks
- `unclear` — insufficient reporting to decide

Rules:

- Always show the exact values being compared.
- Do not pool across incompatible datasets, materials/pollutants/dyes, metrics, units, budgets, or tasks.
- If a comparable subgroup exists, identify its member document IDs and explain why only that subset is comparable.
- If quantitative pooling is requested or attempted, report `performed: true` only for a validated comparable subgroup and include the formula/method; otherwise `performed: false` with the blocking axes.
- Qualitative comparison may still summarize studies separately; label incomparable groups separately.

### Gate 6 — Synthesize consistency, conflict, gaps, and reasons

Write a synthesis JSON/markdown section that includes:

- `consistent_findings` — ≥2 supported cells that genuinely make the same claim at the same scope; include evidence cell IDs.
- `partial_consistency` — same direction but different magnitude/scope/quality.
- `conflicts` — conflicting conclusions; attribute reason to the specific axis/condition if supplied; if not, say “cannot be attributed from supplied materials”.
- `gaps` — fields/conditions not reported or lacking comparable evidence.
- `comparability_summary` — which documents form a comparable group and which are excluded and why.
- `uncertainties` — parse/extraction/definition limits.

Do not:
- turn `not_reported` or `unclear` into `no effect`;
- turn a non-significant result into equivalence;
- turn a local material/metric/budget result into a general conclusion;
- merge distinct dyes/pollutants/datasets because they share a metric name.

### Gate 7 — Build, validate, and deliver outputs

Write the matrix JSON (use a machine-readable structure compatible with the validator) to `/app/output/evidence_matrix.json` (or working path, then copy). Minimum structure:

```json
{
  "schema_version": "1.0",
  "case_id": "...",
  "question": "...",
  "field_definitions": [{"field_id": "...", "name": "...", "definition": "...", "unit_rule": "..."}],
  "documents": [{"source_document_id": "...", "title": "...", "file": "...", "sha256": "..."}],
  "cells": [{"source_document_id": "...", "field_id": "...", "status": "supported", "value": "...", "unit": "...", "quote": "...", "paragraph_id": "...", "page": 1, "confidence": 0.95, "context": {"task": "...", "metric": "...", "unit": "...", "material": "...", "pollutant": "...", "budget": "..."}}],
  "comparability_checks": [{"axis": "task", "status": "compatible", "documents": ["..."], "values": ["..."], "reason": "..."}],
  "synthesis": {"consistent_findings": [], "partial_consistency": [], "conflicts": [], "gaps": [], "comparability_summary": "", "quantitative_pooling": {"performed": false, "reason": "..." }},
  "uncertainties": []
}
```

Then run:

```bash
python /skills/weekly-skill/scripts/validate_matrix.py --input /app/output/evidence_matrix.json --report /app/output/validation_report.json
python /skills/weekly-skill/scripts/build_matrix_artifacts.py --input /app/output/evidence_matrix.json --out-dir /app/output
```

If validator returns errors, fix the matrix and re-run. Never hide structural validation errors.

Finally write `/app/output/result.json` containing:

- `case_id`, `status` (`completed` / `partial` / `unable_to_determine`), `summary`
- `field_definitions`, `documents`, `matrix` (or path), `comparability_checks`, `synthesis`, `uncertainties`, `sources`, `artifacts`
- any fields required by `output_contract` in the case/workorder (keep exact names)
- explicit `partial` status and missing/unread items when applicable.

### Gate 8 — Self-audit before final

- [ ] Every supplied document is in `documents`; multi-document case has ≥2 documents in matrix/synthesis (unless only one was supplied).
- [ ] Every document × required field has a cell; no duplicates.
- [ ] Every `supported` cell has exact quote + paragraph_id/page + source_document_id.
- [ ] `not_reported`, `unclear`, `noncomparable`, `failed` cells do not carry an unsupported value.
- [ ] All six mandatory comparability axes (task, metric, unit, material, pollutant, budget) plus workorder axes have checks.
- [ ] No quantitative pooling across incompatible datasets/dyes/materials/pollutants/units/budgets.
- [ ] Conflicts cite evidence cells; no unsupported causal attribution.
- [ ] Outputs exist and validator reports ok=true.

## Failure and uncertainty rules

- **Missing file / unreadable PDF**: mark `failed` / `unclear`, record what could not be read, do not invent.
- **Conflicting source values**: preserve both with locators and set `conflict`; do not silently pick one.
- **Different units or definitions**: normalize only with a documented exact conversion; otherwise mark `noncomparable`.
- **No comparable subgroup**: perform no quantitative pooling; return separate evidence cards and a clear gap statement.
- **Partial deliverable**: save available evidence matrix early, mark status `partial` with concrete missing items.
