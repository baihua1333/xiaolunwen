# 双塔六步 PSA 提氦流程图

这个文件是 Mermaid 流程图源码。能渲染 Mermaid 的软件会把下面代码显示成图。

```mermaid
flowchart LR
    Feed["原料气\nCH4 90%, N2 9%, He 1%\n8 bar, 300 K"] --> VFA["A塔进料阀"]
    Feed --> VFB["B塔进料阀"]
    VFA --> BA["A吸附塔\n13X分子筛"]
    VFB --> BB["B吸附塔\n13X分子筛"]
    BA --> PA["A塔产品阀"]
    BB --> PB["B塔产品阀"]
    PA --> Product["富氦产品气"]
    PB --> Product
    Product --> PurgeSplit["产品气分流\n一部分用于吹扫"]
    PurgeSplit --> VPA["A塔吹扫阀"]
    PurgeSplit --> VPB["B塔吹扫阀"]
    VPA --> BA
    VPB --> BB
    BA <--> EQ["塔顶-塔顶\n压力均衡"]
    EQ <--> BB
    BA --> WA["A塔放空/尾气阀"]
    BB --> WB["B塔放空/尾气阀"]
    WA --> Waste["CH4/N2富集尾气"]
    WB --> Waste
```

简单理解：

- 原料气从吸附塔底部进入。
- 氦气几乎不被吸附，所以从塔顶出来，成为富氦产品气。
- 甲烷和氮气更容易被 13X 吸附，留在床层中。
- 再生时从底部放空，并用一部分产品气从顶部反向吹扫。
- 压力均衡步骤用于把一个塔顶部的富氦气转移到另一个塔，减少氦损失。

