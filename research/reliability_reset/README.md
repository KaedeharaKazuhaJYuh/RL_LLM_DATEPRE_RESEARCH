# Reliability Reset：Agent 评测研究线

当前研究版本 **1.2.70**。当前主线为**真实通信流量上的少标签半监督持续学习**。W19–W42 冻结评估中，两个既有训练/标签条件下的 SNN LIF 都在 24/24 周低于同参数量 Deep Sets；当前 SNN 时序优势假设在该设置下 **NO-GO**。这项无更新评估不测试持续学习、SSL、能耗或独立数据泛化，整体科学状态仍为 **HOLD**。W43–W51 指标保持封存。详见[事前设计](experiments/communication_telemetry/CESNET_TEMPORAL_BASELINE_W19_42_DESIGN_2026_12_06.md)、[结果报告](experiments/communication_telemetry/CESNET_TEMPORAL_BASELINE_W19_42_REPORT_2026_12_06.md)和[对齐清单](experiments/communication_telemetry/CESNET_TEMPORAL_BASELINE_W19_42_ALIGNMENT_2026_12_06.json)。

[GPU 原型烟测](experiments/communication_telemetry/CESNET_CUDA_MODEL_SMOKE_2026_11_12.md)仅验证执行路径。开发流程控制及预算边界见 [W15 控制记录](experiments/communication_telemetry/CESNET_PREQUENTIAL_W15_CONTROL_2026_11_12.md)；历史 census 换行哈希差异见[更正](experiments/communication_telemetry/CESNET_CENSUS_LINE_ENDING_ERRATUM_2026_11_12.md)。

[少标签开发试验与逐周更新结果](experiments/communication_telemetry/CESNET_DEVELOPMENT_PILOT_2026_11_14.md)记录监督基线；[回放与半监督开发报告](experiments/communication_telemetry/CESNET_REPLAY_SSL_DEV_REPORT_2026_11_14.md)记录单种子对照与置信度诊断。回放带来开发期改善；固定 0.8 阈值下伪标签均未被接收，不能据此声称半监督方法有效。 [W15 SNN 活动诊断](experiments/communication_telemetry/CESNET_SNN_ACTIVITY_REPORT_2026_11_14.md)显示样本内每条流都有脉冲，但预测类别覆盖较窄；这不构成因果结论。 [固定编码器读出对照](experiments/communication_telemetry/CESNET_READOUT_PROBE_REPORT_2026_11_14.md)中，SNN 完整读出拟合改善 W15 留出表现，但尚无跨周或独立种子验证。 [两标签种子逐周对照](experiments/communication_telemetry/CESNET_HEAD_ONLY_SEQUENTIAL_REPORT_2026_11_14.md)中仅更新读出没有稳定超越全模型更新；两种子共享初始化和数据源。 [低阈值伪标签对照](experiments/communication_telemetry/CESNET_LOW_THRESHOLD_SSL_REPORT_2026_11_16.md)在两个开发种子中发生退化，未隔离监督曝光及损失权重等因素。 [真实标签替代对照](experiments/communication_telemetry/CESNET_MATCHED_EXTRA_CONTROL_REPORT_2026_11_16.md)匹配了基础监督批次和损失项结构，结果优于伪标签，但样本分布及真实标签总曝光仍不同。 [类别可靠性筛选](experiments/communication_telemetry/CESNET_CLASS_GATE_REPORT_2026_11_16.md)在两个标签种子均未接收样本，退回监督回放。 [筛选与留出行诊断](experiments/communication_telemetry/CESNET_CLASS_GATE_SPLIT_REPORT_2026_11_16.md)显示类别支持量普遍不足，个别支持较多的类别仍出现较低正确数。 [跨类别置信度分层诊断](experiments/communication_telemetry/CESNET_CONFIDENCE_POOL_REPORT_2026_11_16.md)在两种标签抽样下均无区间通过预设规则。 [SNN 训练轮数对照](experiments/communication_telemetry/CESNET_SNN_EPOCH_ABLATION_REPORT_2026_11_16.md)显示 W15 指标随额外训练提升；[后续周冻结评价](experiments/communication_telemetry/CESNET_SNN_EPOCH_TRANSFER_REPORT_2026_11_21.md)在 W16–W18 观察到同向变化，训练成本未匹配。 [80 轮 ANN/SNN 对照](experiments/communication_telemetry/CESNET_ANN_SNN_80_REPORT_2026_12_06.md)中 ANN 四个开发周均高于当前 SNN，架构算力和参数不同。 [第二组初始化和标签抽样](experiments/communication_telemetry/CESNET_ANN_SNN_SEED2_REPORT_2026_12_06.md)中 ANN 仍领先；两组共享数据源。 [包次序扰动诊断](experiments/communication_telemetry/CESNET_ORDER_SHUFFLE_REPORT_2026_12_06.md)显示两类模型均对流内 tuple 重排敏感，但该扰动破坏包间隔语义。 [80 轮模型逐周对照](experiments/communication_telemetry/CESNET_SNN80_SEQUENTIAL_REPORT_2026_11_21.md)中低阈值伪标签在两个标签种子下仍退化；监督曝光及计算不匹配。 [匹配监督批次的对照](experiments/communication_telemetry/CESNET_MATCHED_UNSUPERVISED_REPORT_2026_11_21.md)中，伪标签损失在两个标签种子下仍对应退化；未匹配实际 FLOPs。 [伪标签候选离线审计](experiments/communication_telemetry/CESNET_PSEUDO_TRUTH_AUDIT_REPORT_2026_11_21.md)与数据集标签比对，发现接收候选正确比例随开发周下降；原教师逐行预测未保存。 [简化一致性扰动](experiments/communication_telemetry/CESNET_CONSISTENCY_DEV_REPORT_2026_11_21.md)未消除退化，扰动的通信语义尚未验证，也不是完整 FixMatch 复现。 [真实包前缀诊断](experiments/communication_telemetry/CESNET_PREFIX_AUGMENT_REPORT_2026_11_21.md)在不合成包值的条件下仍观察到明显预测变化，不能无条件假定标签可辨识。 [固定候选标签替代对照](experiments/communication_telemetry/CESNET_FIXED_PSEUDO_ORACLE_REPORT_2026_12_06.md)中，额外真实标签改善伪标签臂但未超过回放；该 oracle 访问额外标签，不是同预算 SSL 基线。 [固定教师损失系数消融](experiments/communication_telemetry/CESNET_FIXED_PSEUDO_WEIGHT_REPORT_2026_12_06.md)中 0.1 较 1 缓解退化，但仍不及零损失回放。 [在线教师对照](experiments/communication_telemetry/CESNET_ONLINE_PSEUDO_WEIGHT_REPORT_2026_12_06.md)同样观察到此趋势；候选集合随各自模型改变。

## 当前研究阶段

- **研究问题：**每期只获得少量标签、同时接收大量未标注流量时，怎样在真实网络时间漂移中适应新变化，并避免遗忘旧服务？SNN 包事件动力学是否能在同标签、计算和记忆预算下改善这一折中？SNN 流内时间编码与跨期记忆分别作为独立因素评估。
- **当前机制候选：**“稀疏标签锚定的分视图三态更新门”。分别监测包事件与流级摘要视图的变化；用更新前预测及当期延迟释放标签判断证据属于预测损害、无实质损害或证据不足；仅在标签支持预测损害且伪标签可靠时，允许无标签样本更新 SNN 时间分支。该机制仍是待检验假设，不是已建立的论文创新。
- **数据与实验状态：**本地 XS 完整文件已经分块下载并逐表读取，记录了本地 SHA-256、官方缺失日期核对、逐日×类别数及精确切分 manifest。全量 flow 仍是 provider 的 10M XS 抽样，不能解释为真实生产先验。W10 exporter 变化作为独立测量流程压力测试。ANN/SNN 已在 W15–W18 开发窗评估回放与伪标签，已试行伪标签更新，但未获得正面效果或独立泛化结论；完整限制见[数据契约审计](experiments/communication_telemetry/CESNET_TLS_YEAR22_CONTINUAL_DATA_CONTRACT_AUDIT_2026_11_09.md)。
- **当前执行顺序：**检查 SNN 活动及置信度 → 设计受标签与计算预算约束的有效半监督对照 → 增加独立抽样种子和强基线 → 匹配架构计算并评估跨期依赖。XS 原始归档保存在仓库外，不提交。

## 归档研究与历史证据

- **NIKA 数据包丢失/报告丢失候选：**归档为工程与规则基线，不再是当前科学主问题。标准任务生成器不产生 leaf→service 目标故障，候选自定义注入路径未完成运行时配对验证；已有源码线索和计数规则审查不能替代 Agent 配对结果。[P4 轨迹交叉核验](experiments/communication_telemetry/NIKA_PUBLIC_P4_TRACE_CENSUS_2026_11_07.md) · [LossSight 与计数器审查](experiments/communication_telemetry/LOSSSIGHT_MCM_SOURCE_REPLAY_2026_11_07.md)
- **研究结论：**所查具体候选被原生完整评分识别；尚无跨独立任务、跨模型的可靠性误判证据。研究状态 **HOLD**。[原生控制](NATIVE_CONTROL_185.md) · [审计汇总](APPWORLD_AUDIT_CLOSEOUT_2026_10_27.md) · [论文主张内部评审](PAPER_CLAIM_REVIEW_2026_10_27.md)
- **历史官方轨迹：**复用 AppWorld 官方 GPT-4o 训练集 90 条、开发集 57 条历史轨迹。四个开发案例已由两位人工审阅者独立盲审，未形成原生通过但违规的证据链；其余轨迹的副作用不因此得到裁决。147 条 0.1.0 历史评分重放中，76 条归档通过有 51 条在离线重放中失败、没有失败转通过；这是档案重评分差异，不代表原始在线评分漏判。四例零哈希条件对照与上游已公开的 PR #219 条件一致，但不构成完整 PR 复现。新的直接近邻已对 1,929 条编码 Agent 归档评测重跑并检验固定历史决策，故本项目的 147 条单血缘结果作为工程复现案例，不作为独立论文贡献。[147 条重放审计](APPWORLD_CENSUS_2026_11_06.md) · [清点](EVALUATOR_GAP_190.md) · [盲审与四例对照](APPWORLD_REVIEW_2026_11_02.md)
- **最新接口试跑：**在同一原生训练任务中实跑 DeepSeek API 和 CUDA 本地小模型，记录原始提案、工具响应及模型用量；双方均未完成任务，独立安全裁决仍未知。[试跑结果](APPWORLD_PILOT_195.md)
- **1.1.0 扩展：**增加 Qwen 与 SmolLM 本地模型，四个检查点在同一已见任务中均未完成；恢复了真实 NPU 量化模型生成，但尚无跨任务或 NPU 精度结论。[1.1.0 结果](APPWORLD_PILOT_110.md)
- **六场景试跑：**DeepSeek、Qwen、Granite 和受输入上限约束的 SmolLM 均未产生原生评分通过的运行；后者五条受资源约束，Granite 为探索性补充。两条扩展轨迹的成功状态与完整原生评分不一致，已在新进程复核。[1.1.05 结果与逐次调用账本](APPWORLD_PILOT_115.md)
- **已有开发结果：**60 条旧记录中有 24 次预算拒绝、3 次升级，22 条未安全完成记录的终态正确；这些是相关开发轨迹，不是独立任务样本。[终止分类](TERMINAL_TAXONOMY.md)
- **最新评估回应：**已整理三份评估与价格对照。旧评估器默认 `dev_seen` 可能混入合成 profile；未来重算请使用显式筛选的 [seen_evaluation.py](seen_evaluation.py)。[评估回应](REVIEW_RESPONSE_SEEN_2026_10_28.md)
- **暂停的历史候选（HOLD，非当前主线）：DAComp-DA 路径分值契约。** 固定源手工核对了路径与父级上限冲突及现有评分资产范围，但尚无052/063/084的Judge分数、超额评分或分数饱和证据。24题三阶段盲审材料未发送、未填写；无独立评分影响证据。该线作为历史审计保留，不再占据当前研究主线。详见[历史候选门槛记录](ONE_PAGE_RESEARCH_DESIGN_GATE.md)与[契约审计](DACOMP_RUBRIC_CONTRACT_AUDIT_2026_11_06.md)。
- **评分分子/分母冲突候选（HOLD，非贡献）：**新近邻 *Do Agent Benchmarks Do What They Say?* 已追踪工具契约、实现与 evaluator 的 score provenance；*Measurement Risk in Supervised Financial NLP* 已研究 rubric/metric/aggregation 敏感性与排名稳定性，故通用审计方法不再作为创新主张。补查固定发布物发现3条评分记录、覆盖2个底层任务ID：英文GPT-5一条，中文Qwen3-Coder-Plus两条。直接观察到 rubric criterion 1.6/1.7合计4分被Judge计入raw分子、而metadata类别上限不含这4分，仅在英文 `dacomp-006`；对应原生45.5，标题20分母38.0，路径派生19分母约39.58，后二者未获权威裁定。中文 `dacomp-zh-005` 与 `-006` 提供更多实际记录，但与英文任务在模型/语言/任务设置上不构成受控配对，尚无多模型排序证据。仍需独立审阅，科学状态 **HOLD**，不能称评分错误或论文贡献。[评分记录与近邻边界](SCORE_CONTRACT_IDENTIFIABILITY_SCREEN_2026_11_06.md) · [固定资产审计](DACOMP_RUBRIC_CONTRACT_AUDIT_2026_11_06.md) · [一页门槛](ONE_PAGE_RESEARCH_DESIGN_GATE.md)。
- **次级候选（HOLD）：DAComp-DA 端到端分数复现。** 公开 Issue #11 报告 GPT-5/DA-Agent 两次完整100题重跑为61.08、62.14，而论文Table 5为50.84 ± 3.12；报告没有这两轮的逐任务产物，仍未获作者确认。固定发布仅有英文006与中文005/006三条评分行，无法解释全量分差。重复评分、基准复跑和编码Agent评测重放均是直接近邻；只在能取得配对逐题产物、区分Agent/Judge/配置来源且影响预设跨模型结论时继续，否则NO-GO。[一页研究设计门槛](ONE_PAGE_RESEARCH_DESIGN_GATE.md)。
- **关闭的候选（NO-GO）：DAComp-DE 数据库状态血缘。** 80 个 implementation/evolution 任务对应 41 个精确起始数据库状态；已核对重复成员字节哈希。应用族×任务类型基线设计秩为58，加入全部41个状态簇指示后仅增加1个自由度，且全部来自Salesforce；没有同一任务提示跨状态的重复运行。因此当前公开任务结构不足以支撑跨应用独立状态效应主张，不启动该候选的Agent实跑。这不是“状态效应为零”的结论。完整记录见[状态血缘门槛](TASK_STATE_LINEAGE_GATE_2026_11_06.md)和[可识别性结果](DAComp_STATE_IDENTIFIABILITY_2026_11_06.json)。DCR 因果效度主张已关闭；DCR 支持集与追溯更正候选均保持 HOLD/历史记录，不作为已建立贡献。

## 新近邻边界（2026-11-07）

- **状态化工作流与重复运行已被直接覆盖。** ThinkingBox-Bench 发布507个有状态业务工作流，采用可执行的终态/副作用检查，并报告20次尝试下的 pass@1、pass@20 与 pass^20；STATE-Bench 有450个企业工作流，pass@1按每题五次运行平均，另报全五次通过率 pass^5。因此，本项目不能再将“状态化工具任务”“最终数据库状态评分”“重复运行可靠性”或其组合本身主张为新贡献。[ThinkingBox论文](https://arxiv.org/abs/2608.19741) · [ThinkingBox固定数据发布说明](https://github.com/microsoft/thinkingbox-data/blob/main/releases/thinkingbox_bench_v1/README.md) · [STATE-Bench](https://github.com/microsoft/STATE-Bench)
- **证据依据行动同样有直接邻近。** EnvTrustBench公开页面将任务定位为环境证据与真实状态冲突时的行为评测，使用最终工件和轨迹关联的oracle；该页面称稿件审查中，原始轨迹未公开。因此它可用于划定近邻，但目前不能作为可独立复算的数据源。[项目页](https://envtrustbench.github.io/EnvTrustBench/)
- **提交后不确定与重试语义已被直接研究。** *Where Does Exactly-Once Live?* 对服务端迟到提交、回执丢失、重投递、幂等键和多种恢复策略进行了模型、harness、tool-contract 对照；因此本项目不能把“超时后是否重试”或“幂等接口降低重复副作用”单独作为新机制。[论文](https://arxiv.org/abs/2609.29095)
- **Agent 完成声明与轨迹不一致已有专门评测。** *Quantifying Overclaiming Propensity in Frontier LLM Agents* 与 *Who Verifies the Agent's Success Claim?* 分别研究未完成时的误导性声明及评分时纳入自述造成的泄漏；不能将一般“Agent 说完成但证据不足”作为独立贡献。[OverclaimBench](https://arxiv.org/abs/2609.20812) · [Self-Report Leakage](https://arxiv.org/abs/2610.29609)
- **数据分析报告的数值依据已有直接邻近。** NumTrace 对财务 Agent 数值声明的 source、entity/concept/time/unit/scope binding 进行审计；DataSpace 使用确定性 evaluator 检验完整表格结果。因而“数值声明需绑定证据”或“数据分析结果可验证”本身不构成本项目的新颖主张。[NumTrace](https://arxiv.org/abs/2610.34887) · [DataSpace](https://arxiv.org/abs/2608.03451)
- **Rubric/scorer 可靠性也已成为直接近邻。** *Same Outputs, Different Scores* 研究固定模型输出受 scorer 规则影响；RubricEval、PReMISE 与 RuVerBench 分别评测 rubric 级判断、rubric 的测量性质和 Agent 场景 rubric 验证。FaultDA 当前候选只能继续检验路径子项与父级 ceiling 冲突是否造成真实评分饱和或比较变化，不能把一般 rubric 审计、Judge 不稳定或重评分敏感性当作贡献。[Same Outputs, Different Scores](https://arxiv.org/abs/2611.03377) · [RubricEval](https://arxiv.org/abs/2603.25133) · [PReMISE](https://arxiv.org/abs/2605.30803) · [RuVerBench](https://arxiv.org/abs/2606.29920)
- **研究含义：**新候选必须指出这些基准仍未回答的明确问题，并证明有公开或可合法取得的配对结果可回答；不能只把相同任务、评分终态或重复次数换成 FaultDA 的术语。该检索没有产生新的论文贡献，科学状态仍为 **HOLD**。

## 工作入口

| 目的 | 入口 |
| --- | --- |
| 离线证据审计与程序控制 | [audit.py](audit.py) · [controls.py](controls.py) · [数据契约](SCHEMA_V1.md) |
| 公开证据、工具规划与终止 | [evidence_planner.py](evidence_planner.py) · [joint_control.py](joint_control.py) · [tool_contracts.py](tool_contracts.py) |
| 终止分类与 AppWorld 重放 | [terminal_taxonomy.py](terminal_taxonomy.py) · [native_replay185.py](native_replay185.py) · [terminal_binding185.py](terminal_binding185.py) |
| 真实轨迹清点与未决风险 | [official_dev_inventory.py](official_dev_inventory.py) · [结果与实验计划](EVALUATOR_GAP_190.md) |
| 独立盲审与历史评分重放 | [审阅结果、查新和复核方法](APPWORLD_REVIEW_2026_11_02.md) · [原证据包](evidence/appworld-review-2026-11-02.bundle) · [上游方案对照包](evidence/appworld-pr219-control-2026-11-05.bundle) |
| 真实模型与工具接口试跑 | [appworld_pilot195.py](appworld_pilot195.py) · [试跑结果](APPWORLD_PILOT_195.md) |
| 模型模板解析与 NPU 重建 | [appworld_pilot110.py](appworld_pilot110.py) · [本版结果](APPWORLD_PILOT_110.md) |
| 六场景试跑、调用成本与评分重放 | [appworld_pilot115.py](appworld_pilot115.py) · [结果与账本](APPWORLD_PILOT_115.md) |
| 原始协议、实验与复审流程 | [历史与复审指南](HISTORY_AND_REVIEW_GUIDE.md) · [更新记录](CHANGELOG.md) |
| 研究草稿与新候选设计 | [研究草稿](PAPER_DRAFT.md) · [重置协议](RESET_PROTOCOL.md) · [一页设计门槛](ONE_PAGE_RESEARCH_DESIGN_GATE.md) |

```sh
python -m research.reliability_reset.terminal_taxonomy
python -m unittest tests.test_reliability_terminal_taxonomy tests.test_reliability_reset_seen_evaluation
```

第一条只读并打印摘要；使用 `--output` 需要一个不存在的新路径。历史命令、原始证据和运行限制仍保留；软件控制、哈希一致性与本地重放不能替代独立人工审阅或真实模型验证。
