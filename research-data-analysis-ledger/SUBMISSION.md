# SUBMISSION｜Research Data Analysis & Reproducibility Ledger

## 好任务

科研表格分析不是“跑一个 p 值”或“画一张图”。真实任务通常从原始 CSV/SQLite 表开始，依次涉及字段与类型核对、缺失/重复/异常处理、描述统计、假设检查、组间或相关/回归分析、图表选择、报告回填与可复算记录。任何一步口径不清，后面的数字和图形都会失真；失败后常常只能重来，也说不清洗掉了多少行、按什么规则筛的、异常值怎么定。

本 Skill 面向组织方固定案例（如 UCI Concrete、Iris、Wine 的快照与 SQLite 数据库）以及同类多步骤科研数据分析任务，要求把“导入 → 清洗 → 统计 → 可视化 → 报告 → 验证”串成同一环境中的可复核链路。明确不处理：伪造数据/结果、静默丢行或填 0、无依据选择检验、把 p>0.05 说成等效、从观察性相关推到因果、只给截图不给代码和规则。

为什么值得做：它把可复现性变成每个步骤的硬约束，让报告中的每个数字都能回到代码、清洗规则与原始数据哈希。

## 好作品

入口 `SKILL.md` 采用八道门槛：

1. **Lock brief**：解析 `case.json`、问题、单位、数据结构、`output_contract` 与约束。
2. **Profile**：运行 `scripts/profile_data.py`（标准库，CSV/TSV/SQLite），记录行数、列、类型、缺失率、重复行、数值分布、IQR 异常、类别稀有值、SQLite 表结构；只做探查，不改数据。
3. **Plan first**：在 `/app/work/analysis_plan.md` 写清变量/单位/分组、纳入排除、缺失/重复/异常规则、主要与次要分析、检验与效应量、多重比较、图表与复现计划。
4. **Clean with audit**：保存原始哈希与清洗脚本；每条规则记录 rows_before / rows_after / affected / reason；不清洗后覆盖原文件；不静默丢行、不把缺失当 0、不重复把重复测量当独立样本。
5. **Statistics**：按数据设计选择 Welch t / Mann-Whitney / ANOVA / Kruskal-Wallis / 配对检验 / 卡方或 Fisher / Pearson 或 Spearman / 回归；报告 n、统计量、自由度、精确 p、效应量与 CI、假设检验，必要时做多重比较校正与敏感性分析；不夸大显著性。
6. **Visualization**：按任务选择箱线/小提琴+散点、均值+CI、散点+趋势、分布、堆叠/分组柱、观察值 vs 预测和残差图；标注轴单位、n 与误差棒含义；保留真实尺度，不用图表掩盖差异。
7. **Report + result.json**：生成 `analysis_report.md`、`result.json`（含 case_id/status/summary/data_summary/quality_checks/cleaning_log/results/artifacts/sources/uncertainties/analysis_log 及 output_contract 字段）、清洗后数据、图表、清洗日志、执行脚本和运行日志；报告数字来自代码并回写。
8. **Validate**：运行 `scripts/validate_report.py` 检查 result.json 字段、output_contract 键、产物存在、报告数字与 result.json 对应；发现问题先修复再交付。

配套资源：

- `references/analysis-protocol.md`：数据画像、清洗、检验选择表、效应量、可视化与数字回填规则。
- `references/output-contract.md`：输出文件与 result.json 契约。
- `scripts/profile_data.py`：纯标准库 CSV/TSV/SQLite 画像器。
- `scripts/analysis_toolkit.py`：可选 pandas/numpy/scipy/matplotlib 工具，包含分组摘要、Shapiro/Levene 假设检查、Welch t/Mann-Whitney/多组检验与效应量、相关分析、箱线图和散点图保存。
- `scripts/validate_report.py`：产物/字段/报告数字一致性校验。
- `examples/README.md`：合成最小示例，非正式答案。

所有交付资源均为 UTF-8 文本；无账号凭据；脚本按可用环境库运行，不依赖未说明的个人文件。

## 好效果

实际做过的本地验证：

- 在合成 CSV（6 行，含缺失值）与 SQLite（4 行，含高缺失列与单值列）上运行 `profile_data.py`：正确输出两个数据集的行列数、类型推断、数值摘要、IQR 异常计数、缺失率、重复行、SQLite 表结构与 quality_flags（高缺失、单值列）。
- 在合成输出目录上运行 `validate_report.py`：成功识别 result.json 的 case_id/status、output_contract 两个键、3 个 artifact、analysis_report.md 与 cleaning_log.json，报告中的 n=3、1.27、2.20、0.03 均在 result.json 中找到，返回 `ok=true`、errors=[]、warnings=[]。
- `SKILL.md` 内置固定案例不可见时的诚实约束：未提供固定案例数据或在本地预先伪造其结果，不声称未做过的对照或得分。

诚实限制：

- 固定 UCI Concrete/Iris/Wine 案例的原始快照与 SQLite 数据库只在评测时提供；本包未在本地取得或伪造它们，也不声称固定案例得分。
- `analysis_toolkit.py` 需要环境中已有 pandas/numpy/scipy（绘图另需 matplotlib）；若评测环境缺少某库，可改用 `profile_data.py` 与标准库/环境中已装工具，仍按 SKILL.md 规则完成。
- 统计分析选择必须由执行 Agent 结合题目和实际数据结构判断，工具函数只提供可复现的计算与记录框架，不能替代科学判断。
