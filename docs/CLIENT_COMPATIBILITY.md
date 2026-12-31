# 客户端兼容性矩阵

状态说明：`planned` = 规划支持；`research` = 正在核实规范；`implemented` = 已实现；`tested` = 已通过指定版本测试。

| 客户端 / 格式 | GeoSite | GeoIP | 当前状态 | 必须完成的核验 |
|---|---:|---:|---|---|
| Mihomo / Clash Meta | 待核验 | 待核验 | planned | rule-provider、规则类型及版本差异 |
| sing-box | 待核验 | 待核验 | planned | rule-set JSON / SRS 语义与版本 |
| V2Ray | 待核验 | 待核验 | planned | domain 与 IP 规则结构 |
| Xray | 待核验 | 待核验 | planned | routing rule 与 domain strategy |
| Surge | 待核验 | 待核验 | planned | DOMAIN、IP-CIDR 等语法 |
| Shadowrocket | 待核验 | 待核验 | planned | 官方规则集语法和限制 |
| Quantumult X | 待核验 | 待核验 | planned | filter 与资源格式 |
| Loon | 待核验 | 待核验 | planned | RULE / 插件规则语法 |
| Egern | 待核验 | 待核验 | planned | 官方 schema、规则语义和实际版本测试 |
| 通用 TXT / JSON / CSV | 待定义 | 待定义 | planned | 字段、编码、分隔符与 schema |

## 重要约束

本表是待核验矩阵，不是兼容性声明。未完成官方规范核对和真实测试前，不得将状态改为 implemented 或 tested。
