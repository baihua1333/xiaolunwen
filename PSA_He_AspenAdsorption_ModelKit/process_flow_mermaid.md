# Process Flow Diagram

```mermaid
flowchart LR
    Feed["Feed gas\nCH4 90%, N2 9%, He 1%\n8 bar, 300 K"] --> VFA["Feed valve A"]
    Feed --> VFB["Feed valve B"]
    VFA --> BA["Bed A\nZeolite 13X"]
    VFB --> BB["Bed B\nZeolite 13X"]
    BA --> PA["Product valve A"]
    BB --> PB["Product valve B"]
    PA --> Product["He-rich product"]
    PB --> Product
    Product --> PurgeSplit["Purge split"]
    PurgeSplit --> VPA["Purge valve A"]
    PurgeSplit --> VPB["Purge valve B"]
    VPA --> BA
    VPB --> BB
    BA <--> EQ["Top-to-top\npressure equalization"]
    EQ <--> BB
    BA --> WA["Blowdown/purge valve A"]
    BB --> WB["Blowdown/purge valve B"]
    WA --> Waste["CH4/N2-rich waste"]
    WB --> Waste
```

