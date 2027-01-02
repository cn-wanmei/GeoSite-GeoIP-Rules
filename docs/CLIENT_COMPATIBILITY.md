# 客户端兼容性矩阵

状态说明：`planned` = 规划支持；`research` = 正在核实规范；`implemented` = 已实现；`tested` = 已通过指定版本测试。

| 客户端 / 格式 | GeoSite | GeoIP | 当前状态 | 必须完成的核验 |
|---|---:|---:|---|---|
| Mihomo / Clash Meta | classical YAML 主产物 + domain/.mrs 派生已实现并全量对账（internal，钉版 v1.19.36 真实解析） | 注册国家 ipcidr/.mrs + IP-ASN（依赖 ASN mmdb）已实现（internal）；geoip.dat（DB-IP 国家类别，GEOIP,<CC>）任务 5 已实现待统一分发 | implemented（internal，未真机） | GUI 客户端真机抽查；公开分发未开启 |
| sing-box | JSON version=1 + .srs 已实现并全量对账（internal，钉版 v1.14.13 check/decompile 往返） | 注册国家 ip_cidr 已实现；ASN 无字段 unsupported-report | implemented（internal，未真机） | App 真机抽查；旧版 version=1 可读性；公开分发未开启 |
| V2Ray | routing JSON 片段 + geosite.dat 已实现并全量对账（internal，钉版 v5.57.2 配置测试真实解析） | 注册国家显式 CIDR `ip` 片段已实现；ASN 无 matcher unsupported-report；geoip.dat（DB-IP 国家类别，geoip:<cc>）任务 5 已实现待统一分发，注册/服务集不入 dat | implemented（internal，未真机） | GUI 客户端真机抽查；公开分发未开启 |
| Xray | routing JSON 片段 + geosite.dat（含 @attribute）已实现并全量对账（internal，钉版 v26.12.31 配置测试真实解析） | 注册国家显式 CIDR `ip` 片段已实现；ASN 无 matcher unsupported-report；geoip.dat（DB-IP 国家类别，geoip:<cc>）任务 5 已实现待统一分发，注册/服务集不入 dat | implemented（internal，未真机） | GUI 客户端真机抽查；公开分发未开启 |
| Surge | RULE-SET .list + DOMAIN-SET 派生已实现并全量对账（internal，官方手册检阅 2027-01-01、复核 2027-01-02）；domain_regex 无此规则类型 unsupported-report，派生集 keyword/regex/IP/ASN derived-lossy 登记 | 注册国家 IP-CIDR/6 no-resolve + IP-ASN 已实现（internal） | research | App 真机抽查（iOS 6.1.1/Mac 6.13.1）；公开分发未开启 |
| Shadowrocket | .list 已实现并全量对账；行形态以用户真机格式样本为准（2027-01-02：DOMAIN/DOMAIN-SUFFIX/DOMAIN-KEYWORD、IP-CIDR/IP-ASN + no-resolve、无 policy 后缀；IP-CIDR6 + no-resolve 为公开社区规则集惯例，官方无公开语法文档，证据等级低于真机样本）；domain_regex unsupported-report（实际值清单） | rir-country/geoip-country/geoip-service IP-CIDR/IP-CIDR6 no-resolve + asn IP-ASN no-resolve 已实现 | research | 代码层已全量加入分发（shadowrocket/ 同构 loon/，下次统一分发进 dist，当前 r7 dist 未包含）；待真机抽查 IPv6 类别与大文件导入（2.2.94），不标 tested（docs/SHADOWROCKET_QUANTUMULTX_EVIDENCE_20270102.md §6） |
| Quantumult X | filter .list（host-*/ip6-cidr/ip-asn，占位 policy+force-policy）已实现并全量对账（官方样本检阅）；regex unsupported-report | 注册国家 ip-cidr/ip6-cidr（无 no-resolve 形态）+ ip-asn 已实现 | research | 用户真机验证已通过（2027-01-02，1.9.1）；已分发（quantumultx/ 同构 loon/），全量真机矩阵未做，不标 tested |
| Loon | 规则订阅 .list 已实现并全量对账（internal，官方文档检阅 2027-01-01、复核 2027-01-02；引用模板按官方示例 `<url>,<policy>`，policy=/tag=/enabled= 未证实已移除，订阅行形态官方未完整记载）；regex unsupported-report | 注册国家 IP-CIDR/6 no-resolve + IP-ASN 已实现（internal） | research | App 真机抽查（3.5.5）；公开分发未开启 |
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

## 阶段 4 内部适配补充（2027-01-01）

- Surge/Shadowrocket/Quantumult X/Loon/V2Ray/Xray 按官方文档检阅顺序内部适配，详见 docs/STAGE4_INTERNAL_ADAPTERS.md（含版本/链接/检阅日期 2027-01-01、能力矩阵、unsupported 勾稽）。iOS 四客户端无桌面内核，状态 research 不标 tested；domain_regex 四客户端均无此规则类型，378 条 unsupported-report 不静默删除；Shadowrocket 官方无公开规则语法文档，IP-ASN 不渲染登记 unsupported。V2Ray v5.57.2/Xray v26.12.31 以固定版本核心配置测试真实解析（ext:geosite.dat 类别/@attribute、full/domain/keyword/regexp、CIDR，未知类别负例拒绝）。
- asn-origin-prefix（528,156）与 geoip.dat 只做决策分析未开启，见 docs/ASN_GEOIP_DECISION.md；注册国家不得冒充 geoip，门禁不变。公开导出未开启，无订阅地址。

## iOS 深化补充（2027-01-02）

- Surge/Loon 按最新官方文档复核先行（Surge iOS 6.1.1/Mac 6.13.1、Loon 3.5.5，链接与检阅日期见 docs/IOS_ADAPTER_DEEPENING.md）：Surge DOMAIN-SET 派生产物 2,066 文件/133,067 值（裸行=精确、前导点=后缀，路径与 RULE-SET 分离，keyword/regex/IP/ASN derived-lossy 登记不静默删除，extended-matching 永不生成）；四 .list 客户端行形态 fail-closed 校验；Loon 模板修正为官方示例形态。Shadowrocket（2.2.94，无官方公开语法文档）/Quantumult X（1.9.1，官方样本）维持 research，边界见深化文档。主产物勾稽与阶段 4 逐数一致，独立复算含派生集精确相等；公开导出未开启，真机未做不标 tested。

## 当前状态补充（2027-01-02）

上游 Database mapping active 2,005、pending 30，内部合并 snapshot 185,655 条（public_export=false、sing license_status=review）；本仓库九客户端内部产物仍只消费 approved 基础 snapshot，合并 snapshot 未放行。阶段 3/4 适配与 iOS 深化均已完成内部全量对账（见 README 当前状态）；未真机抽查的客户端保持 research。根目录 MIT LICENSE 仅覆盖自有代码/文档。公开导出与 Raw 分发关闭，无订阅地址。

## geoip.dat 补充（2027-01-02 任务 5）

- 用户批准用 DB-IP 真实地理数据生成 geoip.dat 正式版：只含 geoip-country 国家类别（大写 alpha-2，ZZ 保留），rir-country/geoip-service 永不写入，无 private/lan 类别；与 geosite.dat 并列分发 mihomo/v2ray/xray + .sha256sum，当前 tag r7 不含、下次统一分发后可用。官方文档检阅（Mihomo v1.19.36/V2Ray v5.57.2/Xray v26.12.31，链接与日期）、protobuf schema、对账/变异/上一版比较门禁与真实解析（CI 合成 + publish 全量）见 docs/GEOIP_DAT.md。
