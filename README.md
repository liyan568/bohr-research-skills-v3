# Bohr Research Skills v3 (December 2026)

Three reusable text-only Skills for the December 2026 Bohrium AI Product Challenge.

## Skills

1. [discussion-drafting-prevention](./discussion-drafting-prevention/)  
   Drafts a complete scientific Discussion from an evidence record and an outline while preventing unverified outline questions from becoming false defects, preserving boundaries/negative/power/scope information, and avoiding empty defensive language.

2. [multi-paper-evidence-matrix](./multi-paper-evidence-matrix/)  
   Builds a common-field, source-traceable comparison matrix for multiple documents, validates task/metric/unit/material/pollutant/budget comparability before synthesis, and blocks pooling across incompatible datasets or dyes.

3. [research-data-analysis-ledger](./research-data-analysis-ledger/)  
   Runs reproducible multi-step tabular analysis from CSV/TSV/SQLite: profiling, audited cleaning, assumption-aware statistics, honest visualization, report generation and output validation.

## Shared conventions

- Each Skill is self-contained with `SKILL.md`, references, scripts, `SUBMISSION.md` and `GITHUB_URL.txt`.
- All resources are UTF-8 text files; no credentials, API keys or binary artifacts are included.
- Synthetic examples in the repositories are explicitly marked as illustrative and are not formal case answers.
- The numeric boards and fixed evaluation cases remain provided by the platform; local authoring did not fabricate hidden case results or benchmark scores.

## Local validation summary

- `discussion-drafting-prevention`: synthetic case script run returned `ok=true` with evidence-number coverage and outline-risk prompts.
- `multi-paper-evidence-matrix`: synthetic two-document matrix passed 6/6 cells and 6 mandatory comparability axes; an incompatible-pollutant pooling case was rejected by the validator.
- `research-data-analysis-ledger`: profile script validated on synthetic CSV + SQLite inputs; report validator returned `ok=true` with all synthetic report numbers traceable to `result.json`.
