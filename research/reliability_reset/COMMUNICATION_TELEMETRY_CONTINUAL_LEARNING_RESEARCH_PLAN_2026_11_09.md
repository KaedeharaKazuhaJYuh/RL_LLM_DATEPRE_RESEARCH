# 通信流量时间漂移下的低标签持续学习｜研究计划 v0.1

日期：2026-11-09  
研究领域：AI × 通信网络流量与大数据  
核心模型假设：SNN 可能适合流内事件时间建模；其对跨时段持续学习的贡献必须与 ANN、回放和正则化方法逐项对照。  
状态：已完成静态时序基线与匹配原型读出诊断；真实逐周持续更新尚未开始，独立贡献仍未成立。

## 0. 当前证据快照（2026-12-06）

- W19–W42 冻结 ANN-GRU、SNN-LIF 与同参数量 Deep Sets 的线性头对照中，SNN 两种训练/标签条件的 24 周平均 macro-F1 均低于 Deep Sets；48 个周配对均未胜出。[基线设计与结果](experiments/communication_telemetry/CESNET_TEMPORAL_BASELINE_W19_42_REPORT_2026_12_06.md)
- 在相同 4,000 标签、冻结模型和一致的类别原型规则下，SNN 原型读出在两个条件的 24/24 周都高于 Deep Sets 原型的 macro-F1 与 accuracy；相对 SNN 原线性头，macro-F1 增加 0.050–0.065，但 accuracy 下降约 0.052–0.060。ANN 线性头仍明显高于 SNN 原型。[匹配读出诊断](experiments/communication_telemetry/CESNET_MATCHED_PROTOTYPE_READOUT_REPORT_W19_42_2026_12_06.md)
- 这是读出敏感的开发窗信号，不是持续学习、半监督学习、SNN 总体优势或能效证据。W43–W51 仍封存；科学状态 **HOLD**，但不据此关闭 SNN/通信流量研究路线。

## 1. 要解决的问题

运营网络流量会随时间、用户行为、服务上线和网络配置变化。静态分类器可能逐月退化；持续更新又可能损害早期类别。人工标注有限，网络流量还具有明显的包序列时间结构。

本研究聚焦一个问题：

> 在严格时间前推的真实通信流量上，每期都同时接收大量无标签流和极少量标签时，SNN 能否在相同可见输入、标签数、每期计算预算和记忆字节下，提高未来时段分类与旧服务保持之间的折中？SNN 的包内时间动力学对这一结果有独立贡献吗？

**主张方向（可证伪，尚无本项目模型结果）：**研究包内事件时间编码是否改变长期加密流量分类中“少标签适配—旧类保持”的折中，以及效果是否因真实业务变化或监测管线变化而不同。包内时间结构与跨月持续记忆是两个分开的实验因素；本研究交叉对照它们，以解释 SNN 何时有效、何时失效，而非笼统宣称 SNN 总体优于 ANN。

这不是先验声称 SNN 会更好。论文级增量须来自可复核的时间分割、同预算对照、遗忘与标签效率分析，以及经消融确认的机制，不来自“使用了脉冲网络”这一事实。

## 2. 为什么选这个问题

CESNET-TLS-Year22 是实际 ISP TLS 流量数据，含一年流量、180 个服务标签、流级统计与包序列字段；全量约 507 million flows，并提供 XS/S/M/L 多个数据规模。数据论文强调时间一致评估：随机打散会高估未来时间段的性能，且服务/流量分布随时间变化。[数据论文与开放全文](https://www.nature.com/articles/s41597-024-03927-4) · [官方 CESNET DataZoo](https://github.com/CESNET/cesnet-datazoo)

这使研究可以把任务写成按月份到达的流式分类，而不是从静态 train/test 随机切分中推断“持续学习”。标签由服务识别流程产生，并非人工故障标注；因此结论范围限定为加密网络流量的服务分类，不能外推成故障诊断或安全检测。

CESNET-TimeSeries26 提供约 2.7 年、多实体、多粒度网络流量，可作为后续长期时间漂移的无标签扩展数据源；其公开 outage 事件数量有限，不作为本研究的大样本监督标签集。[官方数据说明](https://cesnet.github.io/cesnet-tszoo/cesnet_timeseries26/) · [数据论文](https://arxiv.org/abs/2610.14799)

## 3. 近邻研究与精确边界

以下工作表明，本研究不能把各组成部分本身包装成新颖点：

- 网络流量上已有无标签对比表征再加 few-shot 标签的研究。[Self-Supervised Traffic Classification](https://doi.org/10.1109/TNSM.2024.3366848)
- 加密流量已有增量/持续类别学习和 exemplar/generative replay。[ILETC](https://doi.org/10.1016/j.comnet.2023.109602)；另有 hierarchical class-incremental 方法 HCA-Net。[HCA-Net](https://doi.org/10.1016/j.cose.2024.104195)
- SNN 已用于加密流量分类，且已有 2026 年工作提出 SCNN 流量分类模型。[Encrypted Internet Traffic Classification Using a Supervised SNN](https://arxiv.org/abs/2101.09818)；[SCNNTraffic](https://doi.org/10.1007/s12083-026-02212-y)
- 2026 年另有直接近邻 Dynamic Hierarchical SNN anomaly detection，题目和摘要即面向 evolving network traffic，并报告 CICIDS 2021 实验。[DHSNN](https://doi.org/10.1016/j.asoc.2026.115712)
- SNN 持续学习已有 context-aware、columnar architecture 与压缩 latent replay 等路线。[SCA-SNN](https://doi.org/10.1016/j.neunet.2024.107037)；[CoLaNET](https://arxiv.org/abs/2506.17169)；[Compressed Latent Replay](https://doi.org/10.1109/ISVLSI61997.2024.00052)
- CESNET-TLS-Year22 上已有模型漂移检测与周期性重训研究；网络流量分类的长期维护/漂移分析不是空白。[MFWDD](https://opendl.ifip-tc6.org/db/conf/cnsm/cnsm2024/1571049239.pdf)
- CESNET-TLS-Year22 已有按月观察网络服务分类退化与周期变化的分析；数据集作者也公开了标准化数据接口和规模选项。[数据论文](https://www.nature.com/articles/s41597-024-03927-4)；[DataZoo 工具](https://github.com/CESNET/cesnet-datazoo)

因此，候选增量不是“SNN + 网络流量 + 持续学习”的简单组合。可形成贡献的核心是：在真实 ISP、严格时间前推、受限标签和受限记忆的同一协议下，分离 SNN 包内时间表征、持续更新策略和已知监测管线变更的作用，量化它们对**少标签适配—旧类保持前沿**的影响。已有 SNN 演化网络异常检测、加密流量增量学习和漂移触发重训都必须正面比较；当前是具体研究假设，原创性由完整对照和结果建立。

| 近邻 | 已覆盖 | 现有摘要/公开信息未证明的部分，需逐节核查 |
|---|---|---|
| SCNNTraffic (2026) | SNN 加密流量分类、时序特征、能耗/参数讨论；数据为 ISCX VPN/NonVPN/NonTor | 年度真实 ISP 时间前推、持续更新、旧类遗忘与少标签预算 |
| DHSNN (2026) | 动态层级 SNN 网络异常检测，摘要称用 CICIDS 2021 并面向 evolving traffic | 该工作是否有严格时间序列任务、标签/回放预算、独立月份测试、旧知识遗忘量以及 CESNET ISP 流量验证 |
| MFWDD (2024) | CESNET TLS/QUIC 上漂移度量与触发模型重训 | SNN 表征、少标签持续适配及类级知识保持；其核心是检测后重训，不等同于本计划的模型更新机制 |
| SCA-SNN / CoLaNET / latent replay | SNN 持续学习与记忆/结构方法 | 真实网络流量的长期时间漂移和网络服务类增量 |
| SSL few-shot ETC | 无标签流量表征加少标签流量分类 | 月度持续学习下的旧类保持，以及与 SNN 时间编码的独立因果对照 |

候选研究增量不是“首次把 SNN 用于网络流量”或“首次将持续学习用于网络流量”。可检验的交叉点是：**在真实 ISP 年度流量上，用严格月度前向协议同时施加新服务到达、类内分布漂移、稀少标签与固定记忆预算，测量 SNN 事件编码/持续更新相对强 ANN 及现有 replay/重训策略的增量，并追踪收益来自新类适配还是旧类保持。**在完成 DHSNN 全文、SCNNTraffic 数据/拆分和 CESNET 年度相关方法的完整技术比较前，不把该交叉点宣称为已证实的原创贡献。

## 4. 可证伪假设

### H1：持续利用无标签流提高少标签适配

在同一个时间前推任务中，当期大量未标注流与每类 1/5/10 个（并同时报告总量）真实标签共同参与更新时，时间平均 macro-F1 和少数服务召回应优于只使用这些标签的同预算基线；更新计算预算保持一致。用随机时间顺序、打乱包序列和标签置乱作负对照。DietCL 是通用半监督持续学习的直接强基线，SpikeMatch 是 SNN 时间步一致伪标签的直接基线，需将二者放入相同数据流和预算协议。

### H2：持续更新保留旧服务知识

月度增量训练后，方法应在新月份适配与旧月份/旧服务保持之间取得优于朴素 fine-tuning 的折中；以平均增量准确率、遗忘量、forward transfer 和 per-class macro-F1 评估。

### H3：脉冲时间编码有独立贡献

在参数量、输入字段、优化步数、标签数、未标注样本计算量与历史记忆都匹配的前提下，SNN 对 packet-size/inter-arrival sequence 的表示应带来可复现的增量。对照至少包含相同事件序列的 ANN-RNN/TCN、统计汇总 ANN、SpikeMatch SNN-SSL（复用其方法）、SCNNTraffic 可复现配置（若代码/设置可得）和 SNN 去除包序列只留统计输入。若相同 ANN 序列模型解释了收益，则不把性能归因于 SNN。

### H4：受限记忆下持续性能

比较固定字节预算下的 SNN latent replay、原始样本 exemplar、无 replay、EWC/LwF 及 ANN replay。报告每步记忆字节、更新时延与存储读写，不允许只给准确率而忽略记忆成本。

### H5：少量标签锚定的分视图三态门控，避免错误写入 SNN 时间分支

CESNET 已记录一个明确的测量管线事件：第 10 周 exporter 更新改变了重传包的处理；同时数据论文记录 peering 恢复、假期等自然流量变化。机制把包事件 PPI 和流级摘要作为两种视图，使用每期稀少标签上的**更新前**预测误差判断当前变化是否带来可观测预测损害，并按置信区间区分“支持损害”“支持无实质损害”“证据不足”。支持损害时才允许受可靠性门控的未标注时间分支更新；支持无实质损害时不因输入漂移本身大幅改写该分支；证据不足时仅用真实标签更新，不把低统计功效伪装成无漂移。

该机制要与**总是更新、从不更新、无标签漂移触发、仅监督误差触发、SLEADE 式分歧伪标签控制**以及 matched ANN/SNN 等预算匹配方案比较。逐周先预测并封存评分，再释放当周标签与无标签特征更新下一周模型。第 10 周单独作为测量变化压力测试，阈值只由开发窗锁定，不能按该测试事件手工设规则。机制尚未实现或得到项目内实验验证；具体在线时序和准入指标见[协议 v0.1](experiments/communication_telemetry/COMMUNICATION_TELEMETRY_EVENT_DRIFT_GATED_SSL_PROTOCOL_V0_1_2026_11_09.md)。

## 5. 数据与防泄漏契约

1. 固定 CESNET DataZoo 版本、下载记录、数据规模、数据分片、字段 schema、标签生成规则和许可证；先使用可公开取得的 XS/S 子集做数据审计，不下载全量 507M 数据。
2. 时间戳仅用于前向切分和分组，不作为模型特征。排除 `tls_sni`、目标域名、服务标签、由标签派生的标识及明显可反查标签的目标端字段；建立字段审计表并由数据集论文逐项核对。
3. 以月份推进任务，严格保证 train month < adaptation month < test month。重复 flow、同一时间戳记录和可识别的同客户端会话不得跨分割；客户端匿名 ID 的跨月可用性需先核验后决定是否做 group holdout。
4. 先做全量元数据 census：每月 flow 数、每类比例、类出现/消失、包序列长度、缺失率、周末/工作日分布和类别不平衡。保存查询脚本、输出与数据分片 hash；这些统计用于设计切分，不作为模型效果证据。
5. 标签预算按“每类样本数”及“总标签数”同时报告，并规定新类没有标签时如何计分。标签抽样随机种子按 task 固定；多个随机种子与独立服务类别组用于区间估计。

**CESNET 源码审计补充：**DataZoo 默认验证会从训练日期随机分层抽样，不能直接用作前向时间验证。指定较小 `train_size` 时源码先随机化训练索引再取子集，因此不能假设某个尺寸档保留预定的逐月支持数。研究需显式配置日期和验证日期，并在所选实际归档上统计日期×服务覆盖。第 10 周 `ipfixprobe` 更新造成的包序列变化单列为**测量管线压力测试**；自然流量主结果按数据论文建议避开跨越该变化的第 1–9 周训练、第 11 周以后测试。来源、源码提交及切分约束见[数据契约审计](experiments/communication_telemetry/CESNET_TLS_YEAR22_CONTINUAL_DATA_CONTRACT_AUDIT_2026_11_09.md)。

## 6. 模型与强基线

| 组别 | 基线/方法 | 回答的问题 |
|---|---|---|
| 静态监督 | ANN 与 SNN，各自只用初始月份标签 | 时间退化和 SNN 初始效果 |
| 朴素增量 | ANN/SNN sequential fine-tuning | 新月学习导致的遗忘 |
| 正则持续学习 | EWC、LwF（实现和超参数在开发月固定） | replay-free 方法是否足够 |
| 样本回放 | 固定 byte budget 的 exemplar replay | SNN 是否优于强而直接的回放基线 |
| 潜在回放 | SNN compressed latent replay | 已知 SNN-CL 方法在该网络数据上的表现 |
| 半监督持续学习 | DietCL 风格的 labelled/unlabelled 联合批次与计算分配；预算匹配后测试可迁移的 SOUL 组件 | 通用半监督 CL 和网络入侵少标签 CL 是否能解释收益 |
| SNN 半监督 | SpikeMatch 时间步共识伪标签与一致性学习，映射到包流任务 | SNN 自身时间输出是否在真实时间漂移/遗忘下仍是可靠的无标签信号 |
| 自监督预训练 | unlabeled contrastive/next-event pretraining + 同一分类头 | 长期预训练收益来自无标签表征，还是来自 SNN 时间动力学 |
| 上界 | joint training 使用所有历史标签 | 持续学习与离线全量训练的差距 |

ANN/SNN 对照使用相同原始输入、训练/调参集、监督标签、更新次数和 memory bytes。SNN neuron/time-step 设定只在开发时间段调优，不能查看冻结月份的结果。

## 7. 指标与分析

- 主指标：每周 prequential macro-F1 轨迹、平均旧类保持率、遗忘量、forward transfer、few-shot 标签效率曲线；周为预测/更新单元，以时间块和类别簇汇总不确定性。
- 类别指标：每类支持数、新类/旧类分开报告；主汇总采用服务类簇 bootstrap，而不是把数百万相关 flow 当独立样本。
- 系统指标：模型参数、更新计算量、峰值内存、回放字节、每周适配时延。未经目标硬件实测，不报告 SNN 节能提升；GPU 上 spike count 不等同能耗。
- 运营解释：错误分类造成的业务决策风险需要独立定义后再测；分类分数本身不等于 QoS 改善或网络运维收益。

## 8. 实施路径

### 阶段 A：数据与任务冻结

**完成于 2026-11-10（数据层）：**取得 DataZoo 官方 XS HDF5；读取 357 个日期表、共 10,000,000 flows；SHA-256 与八个官方缺失日期列表均已记录；输出逐日×服务计数、周 census 和 ISO 年—周 split manifest。阶段 A 的数据量/日期支持审查完成，特征泄漏白名单和标签抽样尚未完成，因此任务准入仍不算全完成。全量 507M flows 未下载。

### 阶段 B：强 ANN 参照

实现时间前推的 GRU/TCN 或官方/强流量分类 baseline，复现 static、monthly fine-tune、few-shot 和 joint upper bound。完成标准：时间切分与类别映射冻结，基线错误可追溯到逐月、逐类。

### 阶段 C：SNN 与持续学习

实现 packet-event 编码 SNN、无标签历史预训练和固定预算 latent replay；与相同 ANN、EWC/LwF、原样本 replay 比较。完成标准：同一数据处理和标签预算可运行，报告遗忘、少标签收益及计算代价。

### 阶段 D：机制消融与外部验证

分别移除 spike timing、自监督预训练、漂移触发、latent replay；再用另一独立年份/数据源验证。CESNET-TimeSeries26 先作无标签长期遥测域外验证，不能代替流分类的独立标签任务。

## 9. 当前事实与未完成事项

**已确认：**CESNET-TLS-Year22 XS HDF5 已完成 10M 行全表扫描；357 个每日表与官方声明的八个 unavailable dates 匹配；实际 APP 标签有 180 个、CATEGORY 类别有 23 个；文件 SHA-256、逐日×APP 计数、ISO 年—周计数和日期 split manifest 已保存。DataZoo 的验证和子集选择行为已由固定源码快照审查。均为数据支持和协议证据，不是分类结果。SNN 时间序列分类、SNN 持续学习、加密流量增量学习、SSL few-shot、漂移检测/重训及 evolving-traffic SNN 都已有近邻。

**尚未完成：**输入特征白名单、客户端/重复流潜在跨期依赖审计、标签预算和随机抽样 seed 冻结、字段处理与归一化实现、任何 ANN/SNN 模型结果；DHSNN 全文协议及代码/数据核查、SCNNTraffic 复现核查和完整相关工作检索；目标设备能耗测量。XS 是 provider 10M 抽样；发布类别比例不代表生产先验。

**下一步执行顺序：**按字段契约排除模型标识输入后，完成重复 flow/跨期依赖审计；只用 W15–W18 冻结 50/200/1,000/5,000/10,000 候选预算中最终保留的点、标签种子、置信规则和支持阈值；建立带白名单断言的预处理/label-draw pipeline；先做同输入 ANN/SNN 开发窗烟测，再跑配对 ANN 基线和 SNN 消融。自然主评估为 2022 ISO W19–W51，W10 和 W52 分开；2022-01-01/02 的 2021-W52 不属于尾窗。精确 manifest 与 label coverage 约束见协议 v0.2 和[输入字段契约](experiments/communication_telemetry/CESNET_TLS_YEAR22_XS_FEATURE_CONTRACT_2026_11_10.md)。
