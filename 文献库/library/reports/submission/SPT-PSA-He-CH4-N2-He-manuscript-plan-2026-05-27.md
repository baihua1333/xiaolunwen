# SPT 投稿版论文任务书：CH4/N2/He 体系变压吸附提氦

生成日期：2026-05-27

目标期刊：Separation and Purification Technology (SPT)

拟题方向：

Simulation and multi-objective optimization of pressure swing adsorption for helium enrichment from CH4/N2/He mixtures using Aspen Adsorption and MATLAB

## 1. SPT 对本文的核心门槛

SPT 关注新的或改进的分离/纯化方法，范围覆盖液体、蒸气和气体的分离，接受理论分析、流程开发和模拟，但期刊指南明确提醒：simulation studies should be accompanied by experimental verification。因此，本文如果没有实际实验，必须把“验证链”做厚，不能写成单纯 Aspen 软件模拟。

最低可接受策略：

1. 用公开文献实验数据验证吸附平衡参数。
2. 用公开文献突破曲线或循环 PSA 实验数据验证动态模型。
3. 用已发表 SPT/CEJ/IECR 的 He-PSA 指标做基准对比。
4. 明确承认本文是 literature-validated simulation study，而不是 experimental validation。
5. 给出全球意义：氦资源短缺、天然气/NRU/LNG 尾气中低浓度氦回收、非深冷小中规模提氦。

## 2. 推荐论文定位

不要把文章定位为：

- Aspen Adsorption 模拟 CH4/N2/He 分离。
- MATLAB 优化 PSA 操作参数。
- 没有实验的提氦工艺计算。

应该定位为：

一种面向低浓度 He 的、经文献数据验证的动态 PSA/VPSA 流程开发与多目标优化框架，用 Aspen Adsorption 建立非等温循环模型，用 MATLAB 搜索工艺结构和操作参数，在 He 纯度、回收率、生产率与能耗之间建立 Pareto 权衡，并与已报道 PSA、膜分离和深冷工艺进行公平比较。

## 3. 必须完成的研究任务

| 编号 | 任务 | 最低要求 | 产出 |
|---|---|---|---|
| T1 | 原料气场景定义 | 给出 CH4/N2/He 组成范围，例如 He 0.1-5 mol%，CH4/N2 比例覆盖 NRU/LNG 或低品位天然气场景 | Feed basis 表 |
| T2 | 分离目标定义 | 至少定义 He purity、He recovery、productivity、energy consumption；可增加 CH4 loss 或 N2 rejection | 指标公式表 |
| T3 | 吸附剂选择 | 至少比较 2 类吸附剂或床层方案，例如 zeolite 13X/LiLSX、activated carbon/CMS、layered bed | 吸附剂数据表 |
| T4 | 等温线拟合 | 用公开实验数据拟合 CH4、N2、He 的 Langmuir/DSL/Toth 参数，并报告 AARD/R2 | 等温线图与误差表 |
| T5 | 动态床模型 | Aspen Adsorption 中建立非等温固定床模型，包含 LDF 传质、Ergun 压降、能量方程、竞争吸附 | 模型方程与参数表 |
| T6 | 模型验证 | 复现公开突破曲线或 PSA 循环实验；若找不到 CH4/N2/He 全体系数据，至少验证单组分/二元突破和 He/N2 PSA 基准 | validation 图 |
| T7 | 基准循环设计 | 建立 3-bed 5-step PSA 或 VPSA 基准流程，包含吸附、均压、降压、吹扫、再升压 | cycle schedule 表 |
| T8 | 改进流程设计 | 提出一个新意点：两段 PSA、dual-reflux、带回流/尾气循环、分层床、压力均衡强化、VPSA-PSA 级联 | process flowsheet |
| T9 | Aspen-MATLAB 联合优化 | MATLAB 调 Aspen 或基于 Aspen 数据建立代理模型；用 NSGA-II/贝叶斯优化/响应面搜索操作变量 | Pareto front 图 |
| T10 | 对比分析 | 与文献中 He PSA、膜分离、深冷工艺对比；必须统一 feed basis 或说明换算方法 | benchmark table |
| T11 | 敏感性/鲁棒性 | 分析 He 浓度、CH4/N2 比、压力、温度、循环时间、回流比对性能影响 | sensitivity 图 |
| T12 | 能耗/经济性 | 计算压缩机/真空泵功耗，给出 kWh/kmol He 或 MJ/mol He；可加简化 TAC/OPEX | energy/economic 表 |

## 4. 建议的核心创新点

最稳妥的创新组合：

1. CH4/N2/He 三元混合气提氦，而不是只做 He/N2 或 He/CH4 二元体系。
2. 两段或级联 PSA：第一段富集 He，第二段精制 He，尾气回流提高 recovery。
3. 分层床或复合吸附剂：利用 N2 与 CH4 在不同吸附剂上的选择性差异。
4. Aspen Adsorption + MATLAB 多目标优化：同时优化 purity、recovery、productivity、energy。
5. 文献实验数据验证 + 文献工艺性能对比：补足无实际实验的短板。

## 5. 推荐章节结构

### 1 Introduction

要回答三个问题：

1. 为什么 CH4/N2/He 中低浓度 He 回收重要。
2. 为什么深冷、膜分离、传统 PSA 仍有不足。
3. 本文的新贡献是什么：三元体系、动态循环、流程改进、多目标优化、能耗对比。

### 2 Materials and Methods

建议包括：

- Feed scenarios and separation targets
- Adsorbents and adsorption equilibrium data
- Isotherm fitting and thermodynamic model
- Dynamic PSA model in Aspen Adsorption
- Cycle configuration and operating variables
- MATLAB optimization framework
- Performance metrics
- Validation strategy

### 3 Model Validation

这是无实验论文的保命章节。至少包含：

- CH4/N2/He 单组分或多组分等温线拟合。
- 突破曲线或 PSA 循环结果复现。
- 网格/时间步长无关性。
- 循环稳态收敛标准。
- 物料衡算闭合误差。

建议措辞：

The dynamic model was validated against published adsorption equilibrium and breakthrough/cyclic PSA data.

不要写：

The model was experimentally validated in this work.

### 4 Process Design and Optimization

建议做 3 个流程层级：

1. Baseline PSA：3-bed 5-step 或 4-bed 7-step。
2. Improved PSA/VPSA：加入均压、吹扫、产品回流。
3. Cascaded or dual-reflux process：面向高纯 He。

优化变量建议：

- adsorption pressure
- desorption/vacuum pressure
- feed flow rate
- adsorption time
- purge time
- purge/feed ratio
- equalization time
- bed length/diameter
- layer ratio
- recycle ratio

目标函数建议：

- maximize He purity
- maximize He recovery
- maximize productivity
- minimize specific energy consumption

约束建议：

- He purity >= 95 mol% 或 >= 99 mol%
- He recovery >= 80-95%
- CSS material balance error < 1%
- pressure drop within equipment limits

### 5 Results and Discussion

必须讲清楚：

- CH4、N2 与 He 的吸附选择性为什么决定轻产品/重产品路径。
- 哪个步骤控制 He 损失。
- 均压、吹扫、回流为什么改善 purity 或 recovery。
- 为什么某些参数提高纯度却牺牲回收率。
- Pareto 最优点如何选工程折中。
- 与文献中的 He PSA、膜分离、深冷工艺相比优势在哪里。

### 6 Techno-Economic and Practical Implications

无实验时，工程意义要补强：

- 压缩机/真空泵能耗。
- 小中规模天然气提氦适用性。
- 与深冷相比的能耗潜力。
- 与膜分离相比的纯度/回收率潜力。
- 对进料 He 浓度波动的适应性。

### 7 Limitations

建议主动写，反而更像高水平稿：

- 没有本研究自建实验装置验证。
- 多组分吸附数据来自文献，吸附剂批次差异可能影响放大。
- Aspen 模型未考虑颗粒磨损、阀切换滞后、真实控制系统动态。
- 经济性为概念设计级估算，需中试验证。

### 8 Conclusions

结论必须给数字：

- 最优流程的 He purity。
- He recovery。
- productivity。
- specific energy。
- 相比基准流程提升百分比。
- 相比文献或深冷/膜方案的优势。

## 6. 必备图表清单

| 图表 | 内容 |
|---|---|
| Fig. 1 | CH4/N2/He 提氦问题定义与流程框架 |
| Fig. 2 | 吸附剂 CH4/N2/He 等温线及拟合 |
| Fig. 3 | 文献突破曲线/循环数据验证 |
| Fig. 4 | PSA/VPSA/级联流程图与步骤时序 |
| Fig. 5 | 循环稳态下床层浓度、温度、负载分布 |
| Fig. 6 | 关键变量对 purity/recovery/energy 的影响 |
| Fig. 7 | MATLAB 多目标优化 Pareto front |
| Fig. 8 | 与 SPT/CEJ/IECR 文献工艺性能对比 |
| Table 1 | Feed cases |
| Table 2 | Adsorbent and isotherm parameters |
| Table 3 | PSA operating variables and bounds |
| Table 4 | Performance metrics under optimal cases |
| Table 5 | Energy/economic comparison |

## 7. SPT 风险点与补救

| 审稿风险 | 为什么危险 | 补救方式 |
|---|---|---|
| 没有实验 | SPT 明确偏好模拟配合实验验证 | 用公开实验数据做模型验证；标题和摘要说明 literature-validated |
| 只是 Aspen 模拟 | 缺少学术新意 | 加入新流程结构、级联/回流/分层床、多目标优化 |
| 只报告 purity | 指标不完整 | 同时报告 recovery、productivity、energy、CH4 loss |
| 没有基准对比 | 无法证明贡献 | 与 2017/2022 SPT He-PSA、膜、深冷方案比较 |
| 进料场景太本地化 | SPT 要求全球意义 | 使用全球低品位天然气、NRU/LNG 尾气、天然氢伴生 He 场景 |
| 吸附参数来源不清 | 模型可信度不足 | 所有参数给 DOI/来源，报告拟合误差 |
| MATLAB 优化像黑箱 | 审稿人不信 | 给算法、变量范围、约束、收敛和重复性检查 |

## 8. 摘要模板

Helium recovery from low-concentration CH4/N2/He mixtures is important for developing non-cryogenic purification routes suitable for small- and medium-scale gas resources. In this work, a literature-validated dynamic pressure swing adsorption model was developed in Aspen Adsorption and coupled with MATLAB-based multi-objective optimization to design and optimize helium enrichment from ternary CH4/N2/He feeds. Adsorption equilibrium and mass-transfer parameters for candidate adsorbents were obtained from published experimental data and validated against reported breakthrough and cyclic PSA results. Baseline PSA/VPSA cycles and an improved cascaded/recycle configuration were compared under identical feed conditions. The effects of adsorption pressure, desorption pressure, cycle time, purge ratio, layer ratio and recycle ratio on helium purity, recovery, productivity and specific energy consumption were systematically analyzed. The optimized configuration achieved [purity] mol% He at [recovery]% recovery with a specific energy consumption of [energy], outperforming the baseline cycle by [x]% in recovery and [y]% in energy efficiency. These results indicate that optimized PSA can provide a promising non-cryogenic route for helium enrichment from methane- and nitrogen-rich gas mixtures, while further experimental validation is required for scale-up.

## 9. Highlights 模板

- A dynamic PSA model was built for helium enrichment from ternary CH4/N2/He feeds.
- Published equilibrium and breakthrough/cyclic data were used for model validation.
- Aspen Adsorption was coupled with MATLAB for multi-objective cycle optimization.
- A cascaded/recycle PSA configuration improved helium recovery and energy efficiency.
- Purity-recovery-energy trade-offs were quantified against reported helium separation routes.

## 10. 参考依据

- SPT Guide for Authors: https://www.sciencedirect.com/journal/separation-and-purification-technology/publish/guide-for-authors
- SPT scope page, American Filtration and Separations Society: https://www.afssociety.org/separation-and-purification-technology/
- Local SPT card: Helium recovery and purification by dual reflux pressure swing adsorption, DOI: 10.1016/j.seppur.2022.120603
- Local SPT card: Purification of helium from a cryogenic natural gas nitrogen rejection unit by pressure swing adsorption, DOI: 10.1016/j.seppur.2017.11.002
- Local SPT card: High purity helium and hydrogen production from natural hydrogen, DOI: 10.1016/j.seppur.2025.133812
