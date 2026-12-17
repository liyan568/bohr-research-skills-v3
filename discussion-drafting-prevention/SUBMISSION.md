# SUBMISSION｜Discussion Drafting & Defensive-Language Prevention

## 好任务

本 Skill 面向科研论文 **Discussion 起草**：作者已有研究记录（evidence）和合作者提纲（outline），需要从材料直接形成一版完整、可继续编辑的讨论正文。真实困难在于：提纲常包含“待核实/会不会”之类尚未验证的担忧，直接写作时容易被改写成研究已存在的缺陷；另一方面，为了显得谨慎，模型又常堆叠无资料支持的退让、其他因素或“仅供参考”等空泛措辞，稀释有依据的发现。

本 Skill 明确处理：C01 基础、C02 进阶、C03 挑战一类的中文论文讨论起草任务——要求准确保留研究设计、分组、点估计、区间、阴性/非显著结果、功效所针对的效应范围、机制证据强度和放大/独立验证边界，并按指定字数交付完整正文。明确不处理：编造未提供的文献/数据/机制、把待核实问题写成事实、无依据地增加混杂因素或限制、越过给定材料作外部检索。

为什么值得做：它把“谨慎写作”从笼统语气偏好变成可复核的证据约束，让作者拿到一版能直接继续修改、且不会在起稿阶段偷换事实或边界强度的正文。

## 好作品

入口为 `SKILL.md`，采用七道门槛：

1. **Lock the brief**：解析 `case.json`、任务、语言、字数、输出模式、材料范围。
2. **Evidence Ledger（E 锚点）**：把研究记录拆成 OBJECTIVE / DESIGN / POINT / INTERVAL / NEGATIVE / POWER / MECHANISM / LIMIT / SCOPE / FUTURE / UNVERIFIED 类别，数字与单位逐字保留。
3. **Outline triage**：把提纲逐项标成 SUPPORTED_FACT / SUPPORTED_INFERENCE / OPEN_QUESTION / FUTURE_WORK / UNSUPPORTED_OR_CONTRADICTED；提纲不是事实来源，待核实问题只能保留为开放问题或未来验证，不能写成研究缺陷。
4. **Architecture**：按“问题与设计 → 主要结果与数字 → 机制/解释（按证据强度）→ 边界/阴性结果/功效范围 → 具体下一步”的段落结构规划；每个段落绑定 E 锚点。
5. **Drafting**：自然学术中文正文；不使用 JSON、表格、清单、来源表或自评表；不改写数字、分组、方向、单位；区分“未观察到统计学显著差异”和“无差异/等效”；区分机制“一致/提示”与“证明”。
6. **Adversarial read-back + mechanical check**：逐项复核数字、边界、claim strength、提纲泄漏、空泛防御；运行 `scripts/check_discussion.py` 检查字数目标、证据数字覆盖、输出格式与风险提示。
7. **Deliver**：主响应只输出完整 Discussion 正文；材料缺失或矛盾时如实说明真实缺口，不编造。

配套资源：

- `references/drafting-playbook.md`：提纲状态矩阵、段落模板、逐句规则、边界句式、合成小例与复核清单。
- `references/hedging-taxonomy.md`、`references/scientific-boundary-catalog.md`：复用并扩展自本人此前提交的 `bohr-evidence-faithful-hedging-editor`（V1 得分 76.75，V2 得分 75.33）；本次新增的是“起草预防 + outline 三源分离”流程，不再只是事后删除。
- `scripts/check_discussion.py`：只读、警告导向的确定性检查器，标准库即可运行。

适用与复用：换一个案例只需提供新的 `case.json` + evidence + outline；所有规则不依赖固定案例答案。资源均为 UTF-8 文本，无网络与个人凭据依赖。

## 好效果

实际做过的本地验证：

- 用自建合成案例（非固定案例答案）测试 `check_discussion.py`：脚本正确解析 350—500 字目标、找到 materials/evidence/outline、识别 10 个证据数字并在草稿中覆盖全部数字、提示字数低于目标、提示“证明”需要按证据强度复核、列出 outline 中的开放问题行；输出 `ok=true`，无误报硬错误。
- 对同一合成证据与提纲按本 Skill 流程起草：保留 1.24 g/L（95% CI 1.05–1.43）、0.91 g/L（95% CI 0.80–1.02）、P<0.05、P=0.21、≥20% 等数字与设计边界；将“会不会还有其他未知因素”保留为后续验证问题而非研究缺陷；未加入资料外的混杂因素或机制断言。

诚实限制：

- 固定案例 C01–C03 的 evidence/outline 原文只在评测时提供，本地没有伪造其材料或输出，因此不声称任何固定案例得分。
- 脚本只做确定性格式/数字/风险提示，不能替代语义与证据强度判断；最终仍需按 SKILL.md 的 Gate 2–6 人工式回读。
- 主要语言面向中文论文 Discussion；英文草稿可按同一流程处理，但本包只对中文合成样例做了机械自测。
