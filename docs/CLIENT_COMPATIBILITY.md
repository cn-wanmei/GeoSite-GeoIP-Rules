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
| Egern | 初版 matcher 映射已实现（fixture） | 初版 CIDR / ASN 语义映射已实现（fixture） | research | 真实 Database 输入、license gate、App 版本实测和完整适配器仍待完成 |
| 通用 TXT / JSON / CSV | 待定义 | 待定义 | planned | 字段、编码、分隔符与 schema |

## 重要约束

本表是待核验矩阵，不是兼容性声明。未完成官方规范核对和真实测试前，不得将状态改为 implemented 或 tested。

## Egern 官方规范核验补充（2027-01-01）

- 官方 Rules 文档：https://egernapp.com/zh-CN/docs/configuration/rules/
- 官方 Configuration Example：https://egernapp.com/docs/configuration/example/
- 已核实规则集字段：domain_set、domain_suffix_set、domain_keyword_set、domain_regex_set、domain_wildcard_set、geoip_set、ip_cidr_set、ip_cidr6_set、asn_set；远程 rule_set 支持 update_interval。
- 详细映射和语义门禁见 docs/EGERN_FORMAT_SPEC.md。
- 当前仍为 research；没有 adapter、fixture 或 Egern App 实测，不得标记 implemented/tested。

实现补充：`tools/generate_egern_rules.py` 已实现 fail-closed 初版 renderer，按 canonical matcher 生成 Egern native YAML rule-set；GeoIP registration-country 只输出带语义命名空间的 ip_cidr_set / ip_cidr6_set，禁止映射为 geoip_set。CI Run 53119989265 success，15/15 tests（包含 8 项 Egern 语义测试）。仍未接入真实 Database snapshot，也未进行 Egern App 实测。
