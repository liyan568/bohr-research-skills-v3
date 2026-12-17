---
name: discussion-drafting-prevention
description: Draft a complete, editable scientific Discussion (usually Chinese) from a research record and a collaborator outline while preventing unsupported defensive language, converting unverified outline questions into false defects, or overstating evidence. Use when asked to write or revise a Discussion from evidence.json/md and outline.md under an explicit length/style requirement.
---

# Discussion Drafting & Defensive-Language Prevention

## Mission

Write a complete, natural, editable **Discussion** from the supplied research record, treating the collaborator outline as a *suggested narrative* rather than as factual authority.

The draft must:
1. make every evidence-backed finding clear, quantitative where the record is quantitative, and correctly scoped;
2. preserve real design boundaries, negative/null results, non-significant findings, power limits, and the exact scope of any claim;
3. keep unverified outline questions as **open questions or future work**, never as established defects, findings, or invented confounders;
4. avoid empty hedging and ritual disclaimers while retaining necessary scientific caution; and
5. obey the requested language, length, style, and output mode.

Accuracy outranks polish. An accurate restrained sentence is better than a smoother unsupported one. Never optimize for deleting words, sounding confident, or matching a hidden reference.

## Hard priorities (in order)

1. **Evidence before outline.** The research record is the sole authority for facts, numbers, design, mechanisms, limitations, and results.
2. **Boundary preservation.** Do not delete or blur design limits, negative results, non-significant results, population/condition scope, power limits, or authorized text.
3. **Claim strength fidelity.** Do not turn association into causation, a non-significant result into equivalence, a hypothesized mechanism into a demonstrated one, or a local finding into a general rule.
4. **No invented caution.** Do not add unsupported limitations, confounders, “other factors”, or vague disclaimers simply because Discussion sections often contain them.
5. **Natural usable prose.** Produce a coherent Discussion that flows from findings to interpretation, boundary, and next steps; not a fact list.

## Read-first resources

Read these bundled files before drafting:

- `references/hedging-taxonomy.md` — H1–H20 taxonomy of redundant defensive language and protected scientific language.
- `references/scientific-boundary-catalog.md` — B1–B14 boundary categories to preserve.
- `references/drafting-playbook.md` — outline-triage matrix, paragraph templates, sentence rules, and adversarial review checklist.
- `scripts/check_discussion.py` — deterministic helper for length, required numeric tokens, forbidden output formats, and outline-risk review prompts.

## Input locations and discovery

At evaluation time, inputs may be under `/input`, `/app/input`, or the working directory. First locate and read:

- `case.json` or `input.json` (case task, materials list, output_mode, language, constraints)
- every listed material, especially `evidence.json`, `evidence.md`, and `outline.md`
- any task/instruction file supplied alongside them

Resolve material paths relative to the case file first, then `/input`, `/app/input`, `/app/work`, and the current directory. Read all listed materials **end-to-end** before writing. If a required file is missing, read what is available and state the real gap in the deliverable only when the task permits; do not invent its content.

For this task family, the evaluator expects the **main response to be the Discussion body itself** in `natural_text` mode. Do not wrap it in JSON, a source table, a change log, or a self-assessment. If an explicit output file is requested, save the same body under `/app/output/` in the requested filename.

## Seven-gate workflow

Follow these gates in order. Keep a compact working ledger in `/app/work/draft_plan.md` (working file, not part of the final response).

### Gate 1 — Lock the task brief

1. Parse `case.json` and record:
   - case_id / question_id
   - exact task statement
   - language and genre (e.g. 中文论文讨论)
   - target word/character range (e.g. 350—500字; this is an editorial target)
   - output_mode (usually `natural_text`)
   - materials and any locked/authorized text
   - whether only supplied materials may be used (normally: no web)
2. Read every material completely. Do not summarize before reading the full evidence record.

### Gate 2 — Build the Evidence Ledger (E ledger)

Extract every material fact as an evidence anchor `E1, E2, ...` in `/app/work/draft_plan.md`. For each anchor record:

- material ID and exact short quote or exact field
- category:
  - `[OBJECTIVE]` research question / hypothesis
  - `[DESIGN]` design, randomization, blinding, setting, sample, groups, intervention, concentration/dose, duration, measurement
  - `[POINT]` point estimate, group mean/median, effect size, comparison direction
  - `[INTERVAL]` confidence/credible interval, standard error, variance, p-value as reported
  - `[NEGATIVE]` null / non-significant / no detected difference
  - `[POWER]` power analysis, minimum detectable effect, target effect range, sample-size limitation
  - `[MECHANISM]` explicitly tested mechanism vs speculation
  - `[LIMIT]` design or measurement boundary stated or directly implied by the record
  - `[SCOPE]` species, material, strain, product, factory, concentration, scale, condition, population
  - `[FUTURE]` future experiment or validation explicitly proposed
  - `[UNVERIFIED]` outline/author question not established by the record
- exact numbers and units (copy them verbatim)
- confidence/ambiguity note if the record itself is inconsistent

If the evidence record and the draft/outline conflict, evidence wins and the conflict is recorded for cautious wording.

### Gate 3 — Triage every outline item (never treat an outline as evidence)

For each item in `outline.md`, assign exactly one status:

| Status | Meaning | How to write it |
|---|---|---|
| `SUPPORTED_FACT` | Directly supported by an evidence anchor | State it as a finding/interpretation with matching strength and scope |
| `SUPPORTED_INFERENCE` | Follows from evidence but is not directly measured | Use inference language (“提示/与……一致/可能反映”); never “证明” |
| `OPEN_QUESTION` | Outline says “待核实/是否/会不会/可能” without evidence | Keep as an explicit open question or future validation; **never** write it as an observed defect or finding |
| `FUTURE_WORK` | Proposed follow-up, not a result | Put it in the final next-step sentence(s) with concrete link to evidence |
| `UNSUPPORTED_OR_CONTRADICTED` | Not in record or contradicted | Do not state as fact; omit or, if important, explicitly say the record does not establish it |

Rules:
- “提纲提到” is not evidence.
- Do not turn “会不会还有其他因素” into “研究存在未测量的混杂因素” unless the record itself documents that limitation.
- Do not silently promote an outline question into a limitation; preserve the real design limitation separately if evidence states one.
- Do not invent a mechanism, citation, experiment, measured group, or follow-up design to fill a gap.

### Gate 4 — Build the Discussion architecture

Create a short plan that maps paragraphs to evidence anchors and target length:

1. **Opening / question** (1–2 sentences): purpose and what was compared/evaluated.
2. **Main findings**: group/product results with exact point estimates, intervals, directions, and labels.
3. **Interpretation / mechanism**: only what the evidence supports; if the record offers a mechanism hypothesis, present it as hypothesis/hypothesis-consistent, not proof.
4. **Boundaries / negative results**: design limits, non-randomization, scale-up/independent-validation scope, power target range, non-significant results, and other B-catalog boundaries that actually exist in the record.
5. **Next steps**: concrete follow-up explicitly supported by record/outline; no empty “有待进一步研究” alone.
6. **Take-home sentence**: directly restates the scoped conclusion without defensive padding or overclaim.

### Gate 5 — Draft naturally (not as a checklist)

Write the complete Discussion in the required language and length target. Requirements:

- Use continuous academic prose; do not output bullet points, Markdown tables, JSON, headings, self-evaluation, source tables, or “修改说明”.
- Preserve all numbers, group labels, units, time points, concentrations, controls, and interval values exactly as supplied. Do not round, invent, or average them.
- Use “比……提高/降低” only with the actual comparison group; do not change denominator, baseline, or direction.
- Distinguish “无统计学显著差异” from “无差异/等效”; preserve negative/non-significant results.
- Keep power statements scoped: a power calculation for a target effect does not prove equivalence or rule out smaller effects.
- State mechanism only at the strength supported: “与……机制一致/提示” vs “证明……机制”.
- Keep genuine limits precise (e.g. non-randomized design, single batch/factory, unvalidated scale-up) instead of generic disclaimers.
- Avoid empty defensive formulas: “由于各种原因/可能还存在许多未知因素/结果仅供参考/尚需进一步深入研究” unless tied to a specific, evidence-backed limitation.
- Never add a limitation merely to sound cautious. If the outline contains a speculative concern, phrase it as a question for validation, not a defect: “这一可能影响尚需通过……验证” (only when the task/outline permits discussing it).

### Gate 6 — Adversarial verification and mechanical check

Perform a full read-back against the original case, evidence, and outline:

1. **Numbers**: every number/unit/group/interval matches the record; no new number appears.
2. **Claim strength**: no association→causation, no non-significant→equivalent, no hypothesis→fact, no local→universal.
3. **Boundaries**: every applicable B-category from the record appears at the right strength.
4. **Outline leakage**: no OPEN_QUESTION/UNSUPPORTED item is written as a fact/defect; no FUTURE item is written as a result.
5. **Defensive-language prevention**: remove generic hedging and empty disclaimers; do not remove genuine boundary wording.
6. **Format/length**: continuous prose only; within target range (or the closest natural length without padding).
7. Find the case JSON and draft file, then run:

```bash
python /skills/weekly-skill/scripts/check_discussion.py --case /input/case.json --draft /app/output/discussion.md --report /app/work/check_report.json
```

If paths differ, pass the actual paths. The script is a **warning-oriented** check; never blindly churn prose just to silence a warning, and never let a tool's heuristic override the evidence.

### Gate 7 — Deliver

- Main response: **only the complete Discussion body**, ready for the author to edit.
- Do not add source tables, checklists, JSON, citations not in the record, or a description of what you did.
- If a required material is missing or a material conflict is irreconcilable, state the real gap and what scope can be completed, without fabricating the missing content.
- If the supplied task explicitly requests files, also write them to `/app/output/` in the required format, but do not pollute the Discussion body with metadata.

## Failure and uncertainty rules

- **Missing evidence file**: do not invent; mention the concrete missing item and only complete what is supported.
- **Conflicting evidence vs outline**: evidence wins; keep the outline idea as an open question if relevant.
- **Ambiguous mechanism**: write “可能/提示/与……一致”, not “证明”.
- **Ambiguous group/denominator**: retain the record's label; do not normalize it away.
- **Length impossible without padding**: prioritize factual completeness and boundaries; keep the prose natural and as close to the range as possible rather than adding filler.

## Quick self-audit before finalizing

- [ ] Every paragraph has an E-anchor in the plan.
- [ ] Every outline item has a status from Gate 3.
- [ ] Every B-boundary present in the record survives at the right strength.
- [ ] No invented limitations, confounders, mechanisms, citations, experiments, or numbers.
- [ ] No empty defensive boilerplate that adds no scientific content.
- [ ] Final response is prose only, within the requested editorial range.
