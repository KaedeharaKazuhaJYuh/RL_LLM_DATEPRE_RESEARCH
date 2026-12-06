# CESNET W19–W42 冻结模型时序基线结果

**研究版本：**1.2.70
**评估范围：**2022 年 ISO W19–W42，共 24 周；每周 180 类固定词表。
**科学状态：**当前 SNN 时序优势假设在本设置下 **NO-GO**；整体持续学习研究仍为 **HOLD**。

## 问题与事前判据

在不更新、不调参的条件下，既有 SNN LIF checkpoint 能否在此前未用于模型评估的 W19–W42 稳定超过参数量相同的 Deep Sets mean-pooling checkpoint？两个训练/标签随机条件必须各自满足：平均逐周 macro-F1 差（SNN−Deep Sets）大于零，且至少 18/24 周为正，才进入 W43–W51 的当前机制最终测试。实验设计和冻结清单见[事前设计](CESNET_TEMPORAL_BASELINE_W19_42_DESIGN_2026_12_06.md)与[冻结锁定记录](CESNET_TEMPORAL_BASELINE_W19_42_LOCK_2026_12_06.json)。

## 结果

| 训练/标签条件 | ANN GRU 平均 macro-F1 | SNN LIF 平均 macro-F1 | Deep Sets 平均 macro-F1 | SNN−Deep Sets | SNN 正差周数 | 判据 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 条件 1 | 0.186600 | 0.037739 | 0.052141 | −0.014401 | 0/24 | 未通过 |
| 条件 2 | 0.163153 | 0.043073 | 0.062819 | −0.019746 | 0/24 | 未通过 |

两条件全部 48 个周配对中，SNN macro-F1 均低于 Deep Sets。差值范围分别为 −0.018165 至 −0.010613，以及 −0.029780 至 −0.012639。主要指标是逐周 180 类 macro-F1 的等周平均；不将周或两条件视为独立数据集复现，也不进行依赖性不明的显著性检验。

次要指标显示准确率不能替代宏平均类别表现：条件 1 的 SNN 平均准确率为 0.185991，高于 Deep Sets 的 0.178898；条件 2 则为 0.188774，低于 Deep Sets 的 0.195512。SNN 平均预测类别数为 46.3/61.3，Deep Sets 为 90.9/96.3，提示 SNN 的宏 F1 差距与较窄的预测类别覆盖同时出现；该描述性关联尚未定位成因。

每个训练/标签条件覆盖 4,501,191 条流记录。六组模型、24 周逐项共 144 个预测文件的 SHA-256 均与原始运行摘要一致；每个条件下三个模型的日期及 HDF5 行号在全部 24 周精确对齐（共 48 个模型周对齐单元）。逐周分数、文件摘要、行对齐及哈希清单见[对齐与结果清单](CESNET_TEMPORAL_BASELINE_W19_42_ALIGNMENT_2026_12_06.json)；六份运行摘要分别为[条件 1 ANN](CESNET_TEMPORAL_BASELINE_W19_42_SEED1_ANN_2026_12_06.json)、[条件 1 SNN](CESNET_TEMPORAL_BASELINE_W19_42_SEED1_SNN_2026_12_06.json)、[条件 1 Deep Sets](CESNET_TEMPORAL_BASELINE_W19_42_SEED1_DEEPSET_2026_12_06.json)、[条件 2 ANN](CESNET_TEMPORAL_BASELINE_W19_42_SEED2_ANN_2026_12_06.json)、[条件 2 SNN](CESNET_TEMPORAL_BASELINE_W19_42_SEED2_SNN_2026_12_06.json)与[条件 2 Deep Sets](CESNET_TEMPORAL_BASELINE_W19_42_SEED2_DEEPSET_2026_12_06.json)。

## 解释与边界

- 当前预注册门槛失败：现有 SNN LIF 在这两个既有训练/标签条件和冻结外推设置中没有相对参数匹配 Deep Sets 的逐周 macro-F1 优势。不能把当前 SNN 循环状态包装成已证实的额外时序贡献。
- 这是使用 W11–W14 已训练 checkpoint 对 W19–W42 作出的静态、无更新诊断；没有测试灾难性遗忘、持续更新、半监督学习或新机制。它不否定所有 SNN，也不裁决经重新设计训练的 SNN。
- W19–W42 的总体类别支持 census 此前已被汇总，因此这里不是完全标签盲评估。模型预测此前未生成；评分发生在预测封存之后。
- W43–W51 的模型指标未读取，保持封存。由于当前门槛失败，不对当前 checkpoint 继续做 W43–W51 机制确认。
- 六份逐周预测 `.npz` 保留在原始数据目录，不纳入仓库；仓库保留受哈希核对的摘要、对齐证据与冻结记录。评估使用 CESNET-TLS-Year22 XS 固定档案，其 SHA-256 为 `340f84491dc9c5eb8173718bea15cd7fe80abf8e945adf26859a34aaa66e7816`，运行环境为 PyTorch 2.8.0+cu128 与 RTX 5070 Ti Laptop GPU。

## 后续行动

下一步只在已开放的 W19–W42 开发窗口定位类别覆盖与时序表示差距，先检查每类召回、训练期支持和 checkpoint 输出分布，再写新的可证伪设计。若要改变模型或训练流程，先在开发窗口完成同预算对照并重新冻结；只有新设计通过事前门槛，才考虑使用仍封存的 W43–W51。独立数据源、跨数据验证、能耗测量和论文贡献均未建立。

相关基础：集合模型基线已有 [Deep Sets](https://arxiv.org/abs/1703.06114)；监督式 SNN 加密网络流量分类也已有研究 [Encrypted Internet traffic classification using a supervised Spiking Neural Network](https://arxiv.org/abs/2101.09818)。本结果是项目内开发诊断，不主张独立贡献。
