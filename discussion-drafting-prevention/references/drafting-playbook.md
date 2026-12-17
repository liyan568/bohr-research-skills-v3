# Drafting Playbook — Evidence-First Discussion Prevention

This playbook turns the research record and collaborator outline into a usable Discussion draft **without importing unsupported defensiveness**.

## 1. Three-source separation

| Source | Authority | What you may do |
|---|---|---|
| `evidence.json` / `evidence.md` | **Factual authority** | State facts, numbers, design, boundaries, results only at the level recorded |
| `outline.md` | Suggested narrative, not evidence | Use for order/emphasis; triage every item; do not import unverified claims as facts |
| `case.json` / task text | Delivery contract | Controls output mode, language, style, length target, scope |

If outline and evidence disagree, evidence wins. If the outline contains an unresolved question, preserve it as a question/future validation — not as a finding or defect.

## 2. Outline triage table (use before drafting)

Copy each outline item into the working plan and mark one status:

- **SUPPORTED_FACT** — direct evidence anchor exists.
- **SUPPORTED_INFERENCE** — reasonable interpretation, but must use “提示/与……一致/可能反映”.
- **OPEN_QUESTION** — outline uses question words (待核实/是否/会不会/可能/尚不清楚) and no evidence resolves it.
- **FUTURE_WORK** — a proposed next experiment/validation, not a current result.
- **UNSUPPORTED_OR_CONTRADICTED** — absent from record or contradicted by record.

Quick lexical flags in `outline.md` to inspect carefully:
- “待核实、是否、会不会、可能、也许、尚不清楚、有待”
- “未来、后续、建议、需要进一步”
- “证明、表明、导致、由于” (check whether the evidence really uses that strength)

## 3. Paragraph architecture

For a 350–700字 Chinese Discussion, use 1–3 natural paragraphs rather than a list.

1. **Question and design sentence** — what was asked/compared; include design identity when relevant (randomized/non-randomized, groups, stages, batches, factories, independent validation).
2. **Main result and numbers** — state the comparison and direction; include point estimates and intervals exactly as given; keep group labels intact.
3. **Mechanism / interpretation** — only if the record has mechanistic evidence; say “与……机制一致/提示” rather than “证明”.
4. **Boundary and negative findings** — preserve real limitations: non-random design, single factory/batch/scale, independent validation scope, power target effect range, non-significant results, no-detected-difference vs equivalence.
5. **Next step and scoped takeaway** — concrete follow-up tied to evidence or outline; avoid generic “有待进一步研究” alone.

## 4. Sentence-level rules

### Do
- Copy exact numbers, units, group names, concentrations, timepoints, and intervals from evidence.
- Preserve direction: which group is higher/lower; what the comparator is.
- Say “未观察到统计学显著差异” for non-significant results; do not write “没有差异/等效”.
- Say “在……范围内/在这些条件下/在本批样品中” when scope is limited.
- Attribute mechanism hypotheses to the evidence level (“提示/与……一致”).
- Present an open question as “尚需验证……” or “有待……检验” only if it is not framed as an observed deficiency.
- Write a concrete, evidence-linked next step.

### Do not
- Do not state an unverified outline question as “本研究发现……存在……缺陷/混杂”.
- Do not invent confounders, “其他未知因素”, missing measurements, citations, or mechanisms.
- Do not add empty disclaimers: “由于各种原因/可能存在许多未知因素/结果仅供参考”。
- Do not use “证明/充分说明/完全排除/首次” unless the record explicitly supports that strength.
- Do not delete a real boundary just to make the draft sound more confident.
- Do not output JSON, bullet lists, source tables, self-evaluation, or “修改说明”.

## 5. Boundary-to-sentence patterns

| Boundary in evidence | Allowed prose shape |
|---|---|
| Non-randomized design | “鉴于本研究为非随机设计，组间差异不能直接解释为因果效应。” |
| Single batch/factory | “上述结果来自……，能否推广至其他批次/工厂仍需验证。” |
| Independent validation | “独立验证支持了……，但其适用范围限于……” |
| Power / target effect | “样本量仅按……效应范围进行功效估算，不能据此排除更小效应。” |
| Non-significant result | “未观察到统计学显著差异，但不能据此判定两组等效。” |
| Mechanism hypothesis | “这一结果与……机制相符，提示……” (not “证明”) |
| Future work | “后续可……以检验……” (concrete link to record, not invented design) |

## 6. Synthetic mini-example (illustrative only — not a fixed case answer)

Evidence record says:
- randomized comparison A vs B, product concentration 1.24 g/L (95% CI 1.05–1.43) vs 0.91 g/L (0.80–1.02);
- bacterial count lower in A; no detected difference in scale-up batch;
- non-randomized validation in one factory;
- power only for a ≥20% difference.
Outline says: “A 优于 B；生产和验证一致；是否还有别的因素？需要继续研究；后续做多厂验证。”

Wrong draft moves:
- “A 在所有场景中均显著优于 B，且机制已被证明。”
- “研究存在未测量的其他因素缺陷。”
- “验证结果证明可推广。”

Allowed draft shape:
- State A vs B result with exact point estimates and intervals.
- State bacterial result and non-significant scale-up result separately.
- Note non-randomized factory validation scope and power target range.
- Phrase “是否还有别的因素” as an open question for future measurement, not a study defect.
- End with concrete multi-factory validation as next step.

## 7. Adversarial read-back checklist

- [ ] Every numeric token in the draft appears in evidence (no new numbers).
- [ ] Every group label and comparator is unchanged.
- [ ] Non-significant ≠ equivalent; association ≠ causation; hypothesis ≠ proof.
- [ ] Every real boundary from evidence is present at correct strength.
- [ ] No outline OPEN_QUESTION is written as a defect or finding.
- [ ] No unsupported limitation/confounder was added to sound cautious.
- [ ] No empty disclaimer remains.
- [ ] Final response is continuous Discussion prose only, within target range.
