# 客户端兼容性矩阵

状态说明：`planned` = 规划支持；`research` = 正在核实规范；`implemented` = 已实现；`tested` = 已通过指定版本测试。

| 客户端 / 格式 | GeoSite | GeoIP | 当前状态 | 必须完成的核验 |
|---|---:|---:|---|---|
| Mihomo / Clash Meta | classical YAML 主产物 + domain/.mrs 派生已实现并全量对账（internal，钉版 v1.19.36 真实解析） | 注册国家 ipcidr/.mrs + IP-ASN（依赖 ASN mmdb）已实现（internal） | implemented（internal，未真机） | GUI 客户端真机抽查；公开分发未开启 |
| sing-box | JSON version=1 + .srs 已实现并全量对账（internal，钉版 v1.14.13 check/decompile 往返） | 注册国家 ip_cidr 已实现；ASN 无字段 unsupported-report | implemented（internal，未真机） | App 真机抽查；旧版 version=1 可读性；公开分发未开启 |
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
- 2027-01-01 最新官方文档复核更正：官方 Rules/Example/DNS 页只记载主配置规则类型与 rule_set 引用（match/policy/update_interval、本地或远程、集内 OR），**未记载 *_set 规则集文件格式**（domain_set/domain_suffix_set/.../asn_set/no_resolve）；该格式仅有仓库 EGERN_FORMAT_SPEC.md 与社区文件佐证。远程 rule_set 支持 update_interval。Egern 保持 research，真机（App 2.22.0）验证前不得标 native/implemented/tested。详见 docs/STAGE3_INTERNAL_ADAPTERS.md。
- 详细映射和语义门禁见 docs/EGERN_FORMAT_SPEC.md。
- 当前仍为 research；没有 adapter、fixture 或 Egern App 实测，不得标记 implemented/tested。

实现补充（2027-01-01 阶段 1 收口）：`tools/generate_egern_rules.py`（public/internal 双模式）+ `tools/build_egern_from_snapshot.py` 适配层已接真实 Database internal snapshot（build_id `20270101-4e4359531611fc91`，public_export=false）全量生成：3,433 个 YAML（geosite base 1,858、attribute 变体 607、rir-country 470、network-registration-country 496、asn 2），YAML 值合计 1,306,659；excluded asn-origin-prefix 528,156、country-metadata 491；无 geoip_set 文件；两次生成 3,436 个文件（含 INTERNAL_ONLY 与两份 manifest）逐文件 sha256 一致；独立复算（不复用 renderer 分组代码）与产物逐文件值集合精确匹配。注册国家只输出 rir-country/ 与 network-registration-country/ 命名空间的 ip_cidr_set / ip_cidr6_set，禁止映射为 geoip_set；asn-origin-prefix 与 country-metadata 按 excluded 登记不出文件。本地 40 tests OK；PR #3 合并 `c4d7db6`，CI Run 53127518153 success。仍未进行 Egern App 真机实测，状态保持 research，不得标记 implemented/tested；产物未公开、无订阅地址。

## 阶段 3 内部适配补充（2027-01-01）

- 共享门禁层 `tools/internal_snapshot.py`（snapshot_kind 白名单仅 internal-production，合并/review snapshot 拒绝；sing 隔离）+ `tools/build_internal_clients.py` 三客户端 renderer + 能力矩阵/unsupported-report 勾稽 + attribution sidecar；详见 docs/STAGE3_INTERNAL_ADAPTERS.md（含官方文档版本/链接/检阅日期 2027-01-01）。
- 全量 internal 产物（build_id `20270101-4e4359531611fc91`，不公开）：Mihomo 7,684 文件/3,713,975 值（classical 2,567 + domain/ipcidr 派生 YAML/.mrs），sing-box 5,130 文件/2,163,996 值（JSON v1/.srs 各 2,565，ASN 224,661 unsupported-report），Egern 3,433 YAML/1,306,659 值（与阶段 1 逐字节一致，research）。独立复算对账与确定性双跑通过；真实解析：Mihomo v1.19.36 `-t`+API 条目数、sing-box v1.14.13 `check`+全量 decompile 往返（11 文件 163 个冗余 domain 被 suffix 覆盖消除，语义等价）。
- Raw 只设计不公开：`tools/stage_raw.py` staging/回滚本地演练，发布脚本在 INTERNAL_ONLY/public_export=false 时默认拒绝。公开导出未开启，无订阅地址；真机抽查未做，不得标记 tested。
