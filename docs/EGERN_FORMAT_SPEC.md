# Egern YAML 规则集格式规范（research：*_set 格式官方文档未记载）

最后核验：2027-01-02

官方依据（2027-01-01 检阅、2027-01-02 复查）：
- Rules: https://egernapp.com/docs/configuration/rules/
- Configuration Example: https://egernapp.com/docs/configuration/example/

证据等级（重要）：官方文档只记载主配置规则类型（如 `domain_regex`）与
`rule_set` 引用（match/policy/update_interval，本地或远程，集内 OR），
**未记载规则集文件内的 `*_set` 字段格式**。下表 `*_set` 字段来自社区
规则文件样本与本仓库实现，属 research，未经官方文档证实；Egern App
真机抽查无明显错误，但不得据此标 native/tested。

本规范是格式映射与语义约束。适配器已实现并以真实 Database internal snapshot 全量对账（见 §7），但尚未通过 Egern App 真机实测，状态仍为 research。

## 1. 规则集文件和引用方式

Egern 支持本地或远程 rule set 文件。主配置通过 rule_set 引用远程规则集，字段包含 match（文件 URL）和 policy，可选 update_interval。规则集文件采用 YAML 结构（`*_set` 字段为社区样本格式，见上证据等级）；正式产物必须由 Egern 适配器生成并通过真实 App 测试。

## 2. 规则集字段（社区样本格式，research）

| Database 语义 | Egern Rule Set 字段（社区样本） | 约束 |
|---|---|---|
| exact domain | domain_set | 精确域名匹配 |
| domain suffix | domain_suffix_set | 按域名后缀匹配并处理子域边界 |
| domain keyword | domain_keyword_set | 关键词匹配 |
| domain regex | domain_regex_set | 正则匹配 |
| domain wildcard | domain_wildcard_set | glob 匹配 |
| ISO alpha-2 GeoIP | geoip_set | 仅在输入确为地理定位国家代码时使用 |
| IPv4 CIDR | ip_cidr_set | 仅 IPv4 |
| IPv6 CIDR | ip_cidr6_set | 仅 IPv6 |
| ASN | asn_set | ASN 编号或组织名称 |

社区样本还列出 url_regex_set、user_agent_set、dest_port_set、protocol_set、ssid_set、bssid_set、cellular_set 以及逻辑集合字段。GeoSite / GeoIP 首版适配范围不自动扩展到这些非目标语义。

## 3. 主配置 rule_set 引用

概念示例（仅展示结构，不是正式可用订阅地址）：

    rules:
      - rule_set:
          match: "https://example.invalid/geosite/google.yaml"
          policy: Proxy
          update_interval: 86400

规则集文件中的同一集合内条件按官方文档说明采用 OR 关系；如需 AND / NOT 等组合，应使用官方支持的逻辑集合结构，不能把不同集合简单拼接后声称等价。

## 4. GeoIP 语义安全门禁

- geoip_set 的官方语义是按 ISO 3166-1 alpha-2 国家/地区代码匹配 IP 地理位置。
- ipverse country-ip-blocks 表示 RIR allocation/delegation country；geo-ip-blocks 表示 network registration country。二者均不是实际流量地理定位，禁止直接转成 geoip_set。
- 这些注册国家产品如需用于 Egern，可在明确标注来源语义的独立规则集中输出为 ip_cidr_set / ip_cidr6_set，但不得命名成 GeoIP 地理位置规则。
- DB-IP Country Lite 的 CC BY 4.0 署名、许可证链接和适用义务必须随每个适用产物贯通；当前 Database 尚未完成 importer 与 attribution coverage，不可发布。
- ASN prefix 数据和 ASN metadata 是两个独立语义，不可把 origin prefix 自动解释成国家地理位置。

## 5. 匹配类型映射门禁

- v2fly full 只能映射到 exact domain 语义；不得映射到 suffix。
- v2fly domain 在上游模型中代表 suffix 语义；应映射到 domain_suffix_set。
- sing domain 与 sing domain_suffix 必须分别保留，不得只按字段名称跨来源合并。
- include 已在 Database 侧展开；label/rule attributes 在 internal 产物中以 `geosite/<label>@<attrs>` 变体文件呈现（变体同时进入 base label 文件）；进入公开 Egern 文件仍须许可与语义审批及用户批准公开导出。

## 6. 测试验收

实现前必须建立：
1. 每种规则类型的最小 YAML fixture。
2. 域名边界测试（例如 example.com 不误匹配 fakeexample.com）。
3. IPv4 / IPv6 分离与 CIDR 规范化测试。
4. GeoIP country code 与 registered-country 语义隔离测试。
5. ASN 编号、AS 前缀和组织名称测试。
6. 规则集 OR / AND / NOT 组合测试。
7. 指定 Egern App 版本的导入或运行实测；仅 YAML 可解析不等于 App 兼容。

当前状态：`*_set` 格式为社区样本 research（官方未记载）；adapter 已实现并全量对账；App 真机系统抽查仍 pending。

## 7. Renderer 实现状态（2027-01-01 阶段 1 收口）

- 工具：`tools/generate_egern_rules.py`（`--mode public|internal`，默认 public）+ `tools/build_egern_from_snapshot.py`（snapshot 适配层）。
- public 模式门禁不变：记录必须 `public_export_allowed=true` 且 `license_status=approved`，否则拒绝；internal 记录在 public 模式继续被拒。
- internal 模式以 Database snapshot manifest 为门禁：`public_export=false`、`publication_target=internal`、来源白名单（v2fly MIT + ipverse 四产品 CC0-1.0，license_status 全 approved，review/restricted/未知来源拒绝）、data_file sha256/size/record_count 对账、记录级 public_export_allowed 必须为 false；license 由 manifest 推导不信任记录自带字段。产物强制 `internal/egern/` + INTERNAL_ONLY 标记 + 产物清单，拒绝 dist/public/raw，失败保留上一版。multi-source auxiliary 文件（如 `geoip/source-snapshots.json`，source_id=null）仅作辅助校验、不产生规则；记录类文件 source_id 为 null 仍失败关闭。
- 全量对账（本地、不进 Git、不公开）：snapshot build_id `20270101-4e4359531611fc91`，输入 1,823,899 条；3,433 个 YAML（geosite base 1,858、attribute 变体 607、rir-country 470、network-registration-country 496、asn 2），YAML 值合计 1,306,659；excluded asn-origin-prefix 528,156、country-metadata 491；无 geoip_set 文件；两次生成 3,436 个文件（含 INTERNAL_ONLY 与两份 manifest）逐文件 sha256 一致；独立复算（不复用 renderer 分组代码）与产物逐文件值集合精确匹配。
- 本地 40 tests OK；PR #3（internal 模式+适配层）合并 `c4d7db6`，CI Run 53127518153 success。
- 状态仍为 research，不是 tested。2027-01-02 首次全量分发已开启（MIT/CC0 首批，dist 分支/tag rules-20270102），Egern 文件随分发；用户真机抽查样本无明显错误，系统真机矩阵仍待做。
- 2027-01-02 核查：dist `egern/geosite/domain-regex-set/geolocation-cn.yaml` 3 条正则与 canonical 精确相等（domain 69 / domain_suffix 8,784 / domain_regex 3 分置对应 *_set 文件），文件无空行，YAML 双引号内 `\\.` 解析后为 `\.`；`geolocation-not-cn` 158 条正则（159 行含表头），其中 awsdns-cn 两条同时出现在 cn 与 !cn 系上游 v2fly include 链（geolocation-!cn -> category-companies -> amazon -> aws -> aws-cn，无属性过滤）所致，非展开错误。同次修复 build_dist 中 egern 拆分文件计数取 max 低估（catalog/README/RULESETS）的问题，改为求和并在 README 常用表列出全部拆分文件；下次分发（周更）生效，规则文件本身不变。
