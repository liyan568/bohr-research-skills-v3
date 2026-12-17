# SUBMISSION｜Multi-Paper Evidence Matrix & Traceable Synthesis

## 好任务

多篇论文的“比较与整合”不是把每篇论文各写一段摘要。真实困难包括：

- 不同论文使用不同任务定义、指标、单位、材料、污染物/染料、数据集、预算与实验条件，直接合并会制造假结论；
- 同一字段在不同论文中口径不一（如去除率 vs 吸附容量、不同染料、不同数据集版本），需要先做共同字段定义与可比性判定；
- 需要把每个取值回到 **具体 source_document_id + paragraph_id/page/quote**，而不是只留一句笼统结论；
- 还需要明确区分“未报告”“材料不清”“存在冲突”和“不可比”，并把冲突归因到具体条件差异。

本 Skill 适用于组织方提供的 3 个多文献比较固定案例以及同类综述/证据矩阵任务；按 `/input/comparison-workorder.json` 与全部语料文档工作，不把单篇摘要冒充多文档整合。明确不处理：用外部知识补全缺失数据、合并不可比数据集/染料/污染物/单位、把非显著写成等效、编造引文位置。

为什么值得做：它把多文献比较的顺序强制为“共同字段 → 逐格原文提取 → 可比性测试 → 分组综合”，从源头防止把不可比数字混在一起。

## 好作品

入口 `SKILL.md` 定义八道门槛：

1. **Lock workorder**：读取 `case.json`、`comparison-workorder.json`、task.md 与全部语料；记录文档清单与哈希。
2. **Parse & index**：为每篇文档保留稳定 `source_document_id`、段落/页码/表图定位与原文引用；记录解析异常。
3. **Common field dictionary**：按 workorder 定义字段；若无，则建立任务/数据或材料/方法条件/指标+单位/关键定量结果/结论/局限的最小共同字段集合。
4. **Evidence matrix**：逐 `(source_document_id, field_id)` 抽取，状态为 supported / not_reported / unclear / noncomparable / conflict / failed；supported 必须有 verbatim quote + 精确 locator + 单位与上下文。
5. **Comparability first**：强制检查 `task`、`metric`、`unit`、`material`、`pollutant`、`budget` 及 workorder 其他轴；先划可比子集，再讨论综合。
6. **Conflict-aware synthesis**：输出 consistent / partial / conflicts / gaps / comparability_summary；不能归因时明确说“无法根据所给材料归因”；不合并不可比数据集或不同染料。
7. **Build & validate**：运行 `scripts/validate_matrix.py` 与 `scripts/build_matrix_artifacts.py`，生成 `evidence_matrix.json`、CSV、Markdown 报告、`validation_report.json` 与 `result.json`；如有 output_contract 字段则保留。
8. **Self-audit**：检查覆盖、状态语义、六轴可比性、禁止跨不兼容条件 pooling、引文定位与多文档综合。

配套资源：

- `references/comparison-protocol.md`：字段定义、状态词表、可比性轴、冲突归因与综合规则。
- `references/output-contract.md`：输出文件与 result.json 契约。
- `scripts/inventory_inputs.py`：输入清单与哈希。
- `scripts/validate_matrix.py`：结构/锚点/六轴/跨不兼容 pooling 拦截校验器。
- `scripts/build_matrix_artifacts.py`：从矩阵 JSON 生成 CSV、Markdown 报告、validation_report 与 result.json。
- `examples/README.md`：合成示例，明确标注非正式答案。

所有脚本仅用 Python 标准库；没有凭据与网络依赖；资源为 UTF-8 文本。

## 好效果

实际本地验证（合成数据，不是固定案例答案）：

- 构造 D1/D2 两篇合成研究：同任务、同指标（去除率%）、同单位、同材料、同投加量，但污染物分别为亚甲基蓝与甲基橙。
- `validate_matrix.py` 返回 `ok=true`：2 篇文档 × 3 个字段 = 6 个单元格全部覆盖，supported 均有原文 quote、paragraph_id 与上下文，六个必需可比性轴全部出现。
- `build_matrix_artifacts.py` 成功生成 5 个输出文件；报告与 result.json 明确 `quantitative_pooling.performed=false`，原因是 pollutant 轴不兼容，未对 82% 与 34% 做平均。
- 校验器在设计中还会拦截：跨 incompatible 轴的 quantitative pooling、缺失必需轴、supported 缺 locator/quote、对 not_reported/unclear 填值、重复单元格与未知文档 ID（见 SKILL.md 与校验器代码）。

诚实限制：

- 固定 3 个正式案例的真实论文与目标值只在评测时提供；本包未伪造其语料或结果，也未声称任何固定案例得分。
- 本 Skill 的字段抽取与冲突归因仍需要执行 Agent 真正阅读材料并判断语义；校验器保证结构与可比性约束，不替代领域理解。
- 未提供公开 PDF 解析脚本以外的外部网络检索；解析失败按 unclear/failed 记录并在 result.json 中说明。
