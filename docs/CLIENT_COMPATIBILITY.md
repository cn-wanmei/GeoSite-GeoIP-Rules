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
| Egern | label/attribute 变体映射已实现并全量对账（internal） | CIDR / ASN 语义映射已实现并全量对账（internal） | research | App 真机实测未做；公开分发未开启 |
| 通用 TXT / JSON / CSV | 待定义 | 待定义 | planned | 字段、编码、分隔符与 schema |

## 重要约束

本表是待核验矩阵，不是兼容性声明。未完成官方规范核对和真实测试前，不得将状态改为 implemented 或 tested。

## Egern 官方规范核验补充（2027-01-01）

- 官方 Rules 文档：https://egernapp.com/zh-CN/docs/configuration/rules/
- 官方 Configuration Example：https://egernapp.com/docs/configuration/example/
- 已核实规则集字段：domain_set、domain_suffix_set、domain_keyword_set、domain_regex_set、domain_wildcard_set、geoip_set、ip_cidr_set、ip_cidr6_set、asn_set；远程 rule_set 支持 update_interval。
- 详细映射和语义门禁见 docs/EGERN_FORMAT_SPEC.md。
- 当前仍为 research；没有 adapter、fixture 或 Egern App 实测，不得标记 implemented/tested。

实现补充（2027-01-01 阶段 1 收口）：`tools/generate_egern_rules.py`（public/internal 双模式）+ `tools/build_egern_from_snapshot.py` 适配层已接真实 Database internal snapshot（build_id `20270101-4e4359531611fc91`，public_export=false）全量生成：3,433 个 YAML（geosite base 1,858、attribute 变体 607、rir-country 470、network-registration-country 496、asn 2），YAML 值合计 1,306,659；excluded asn-origin-prefix 528,156、country-metadata 491；无 geoip_set 文件；两次生成 3,436 个文件（含 INTERNAL_ONLY 与两份 manifest）逐文件 sha256 一致；独立复算（不复用 renderer 分组代码）与产物逐文件值集合精确匹配。注册国家只输出 rir-country/ 与 network-registration-country/ 命名空间的 ip_cidr_set / ip_cidr6_set，禁止映射为 geoip_set；asn-origin-prefix 与 country-metadata 按 excluded 登记不出文件。本地 40 tests OK；PR #3 合并 `c4d7db6`，CI Run 53127518153 success。仍未进行 Egern App 真机实测，状态保持 research，不得标记 implemented/tested；产物未公开、无订阅地址。
