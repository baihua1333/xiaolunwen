# Separation and Purification Technology 录用文章画像

> 基于当前文献库中 10 条 SPT canonical 记录分析；其中 2021 年 hybrid membrane-distillation 文章存在同 DOI 重复卡片，因此按约 9 篇独立文章理解更稳妥。

## 1. 样本范围

- 期刊：Separation and Purification Technology
- 本库缩写：SPT
- 年份覆盖：2016-2025
- 主题范围：变压吸附、氦/氢回收、天然气升级、混合分离流程
- 本地报告来源：`library/reports/journal/SPT-report-2026-05-26.md`

## 2. 接收文章研究方向

### 方向 A：天然气体系中的氦气回收与提纯

这是当前 SPT 样本中最清晰的一条主线。文章通常从 LNG/NRU、天然气预处理尾气、天然氢伴生氦等工业来源切入，目标是从低浓度氦气中实现高纯度、高回收率、低能耗回收。

代表文章包括：

- Helium recovery and purification by dual reflux pressure swing adsorption [1]
- Purification of helium from a cryogenic natural gas nitrogen rejection unit by pressure swing adsorption [2]
- Integration of hybrid membrane-distillation processes to recover helium from pre-treated natural gas in liquefied natural gas plants [3]
- High purity helium and hydrogen production from natural hydrogen [4]
- Helium-rich feedstock / helium recovery review 类文章 [5]

这类文章的共同点是：研究对象不是抽象模型，而是非常明确的工业气源、组分、纯度要求和工艺替代关系。

### 方向 B：低品质天然气升级与 CH4/N2 分离

SPT 对天然气升级中的难分离体系有明显兴趣，尤其是 CH4/N2、He/N2、He/CH4 等体系。文章不只是说“分离”，而是把问题讲成低品质天然气资源利用、NRU 后处理、LNG 工厂副产气增值。

代表文章包括：

- An improved dual-reflux pressure swing adsorption process with a novel decoupling strategy for upgrading low-quality natural gas using ETS-4 [6]
- DR-PSA separation of CH4/N2 using activated carbon and ionic-liquidic zeolite [7]

### 方向 C：氢气纯化与天然气管网中绿氢回收

氢气方向在样本里不是最多，但很贴近当前能源转型叙事。SPT 更偏好“具体分离过程 + 产品规格 + 性能指标”的氢气文章，而不是泛泛谈氢能系统。

代表文章包括：

- Dual-stage vacuum pressure swing adsorption for green hydrogen recovery from natural gas grids [8]
- Investigating PSA, VSA, and TSA methods in SMR unit for fuel-cell-grade hydrogen [9]
- High purity helium and hydrogen production from natural hydrogen [4]

## 3. 方法偏好

当前样本显示，SPT 对以下方法组合接受度较高：

| 方法类型 | 本库表现 | 期刊偏好判断 |
|---|---:|---|
| PSA / DR-PSA / VPSA / TSA | 7 篇以上涉及 | 强偏好，尤其适合气体分离、氦气/氢气/甲烷体系 |
| 动态模拟 + 循环优化 | 多篇核心文章采用 | 强偏好，要求有循环步骤、关键参数和性能响应 |
| 实验突破曲线 / cyclic test 验证 | 2017、2022 等文章突出 | 对模型可信度很加分 |
| Aspen Adsorption / HYSYS / 流程模拟 | 2021、2024 等文章出现 | 可接受，但必须服务于分离性能与流程设计 |
| 混合分离流程 | membrane + distillation、cryogenic + membrane + adsorption | SPT 喜欢“组合工艺解决单一技术短板” |
| 技术经济分析 | 2021 hybrid flowsheet、部分 review/流程文章涉及 | 对工程落地性有加分 |

## 4. 录用文章亮点模式

### 亮点 1：明确工业痛点

这些文章通常先把痛点说具体：低浓度氦气难回收、低品质天然气 CH4/N2 难分离、天然气管网绿氢浓度低、传统低温分离能耗高。

这给投稿启示很直接：你的论文不能只写“优化一个流程”，最好写成“解决某个工业分离瓶颈”。

### 亮点 2：提出新流程结构或新耦合方式

高频亮点包括：

- dual-reflux PSA
- dual-stage VPSA
- decoupled DR-PSA
- membrane-distillation hybrid flowsheet
- PSA 与材料选择协同设计

SPT 不太满足于单纯模拟已有流程。它更看重新结构、新循环、新组合，或者把已有单元重新耦合后显著改善分离表现。

### 亮点 3：性能指标必须硬

这些文章常用的证明指标包括：

- purity
- recovery
- productivity
- specific energy / energy consumption
- breakeven price / cost
- adsorption equilibrium / selectivity

例如 2024 年 green hydrogen recovery 文章给出了燃料电池级 H2 纯度、回收率、生产率和比能耗；2021 年 hybrid helium recovery 文章给出 He 纯度和 breakeven price。这种“指标闭环”是 SPT 风格的重要信号。

### 亮点 4：材料选择与流程设计绑定

不少文章不是孤立谈吸附剂，而是把吸附剂和流程性能绑定：

- zeolite 13X 用于 He/N2 或 H2/CH4 等分离
- activated carbon / CMS 用于动力学分离
- ETS-4 用于 N2-selective 天然气升级
- LaNi5 用于 H2/He 分离

这说明如果你的论文涉及吸附或分离材料，最好不要只报材料性能，而要证明它在流程层面带来 purity/recovery/energy 的变化。

### 亮点 5：模型可信度要被“校准”

SPT 的过程模拟类文章常见结构是：

1. 建立动态模型或流程模型
2. 用实验、文献数据、突破曲线或已有结果验证
3. 做参数敏感性分析
4. 做优化或流程对比
5. 给出工业可解释的最优方案

纯 HYSYS 模拟如果没有验证、对比和优化，容易显得像工程计算报告；加上上述结构后，更像 SPT 论文。

## 5. 对你选题的启示

如果你想往 SPT 靠，建议把论文定位从“系统模拟/能量分析”往“分离过程强化”靠拢：

- 题目里突出 separation / purification / recovery / upgrading，而不是只突出 energy integration。
- 摘要第一段写清楚具体分离对象，例如 He/N2/CH4、H2/CH4、CO2/CH4。
- 方法部分要有流程结构创新，例如 hybrid process、two-stage process、decoupling strategy、cycle optimization。
- 结果部分用 purity、recovery、energy consumption、productivity、cost 组成主指标表。
- 若是 HYSYS 方向，最好挂靠 LNG 工厂、NRU、天然气预处理、氦气回收、CO2 分离等分离场景。

## 6. 你当前文献库暴露的问题

- 有 1 篇 2021 年文章重复入库，后续正式统计前应去重。
- 少数 PDF 的标题被 ScienceDirect 页眉污染，如 `Separation and Purification Technology ...`，需要人工校正。
- `published_year` 在 canonical 页里有些没有带过来，但 DOI 和源卡片中已有年份，可后续修正。
- 标签还偏粗，目前足够做第一版画像，但若要投稿策略分析，建议补充 `process_type`、`feed_gas`、`product_spec`、`validation_type`、`optimization_type` 这些更细标签。

## 7. 参考文章

[1] Helium recovery and purification by dual reflux pressure swing adsorption. Separation and Purification Technology, 2022. DOI: 10.1016/j.seppur.2022.120603.

[2] Purification of helium from a cryogenic natural gas nitrogen rejection unit by pressure swing adsorption. Separation and Purification Technology, 2017. DOI: 10.1016/j.seppur.2017.11.002.

[3] Integration of hybrid membrane-distillation processes to recover helium from pre-treated natural gas in liquefied natural gas plants. Separation and Purification Technology, 2021. DOI: 10.1016/j.seppur.2021.118355.

[4] High purity helium and hydrogen production from natural hydrogen. Separation and Purification Technology, 2025. DOI: 10.1016/j.seppur.2025.133812.

[5] Helium-rich feedstock and downstream purification review. Separation and Purification Technology, 2025. DOI: 10.1016/j.seppur.2025.135136.

[6] An improved dual-reflux pressure swing adsorption process with a novel decoupling strategy for upgrading low-quality natural gas using ETS-4. Separation and Purification Technology, 2025. DOI: 10.1016/j.seppur.2025.135820.

[7] DR-PSA separation of CH4/N2 using activated carbon and ionic-liquidic zeolite. Separation and Purification Technology, 2019. DOI: 10.1016/j.seppur.2019.116215.

[8] Dual-stage vacuum pressure swing adsorption for green hydrogen recovery from natural gas grids. Separation and Purification Technology, 2024. DOI: 10.1016/j.seppur.2024.130869.

[9] Investigating PSA, VSA, and TSA methods in SMR Unit of Refineries for Hydrogen Production with Fuel Cell Specification. Separation and Purification Technology, 2016. DOI: 10.1016/j.seppur.2016.11.030.
