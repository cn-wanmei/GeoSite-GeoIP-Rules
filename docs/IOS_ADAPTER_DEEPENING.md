# iOS 客户端内部适配深化（Surge / Loon 先行，Shadowrocket / Quantumult X research）

> 状态：已内部落地（2027-01-02），**未真机验证、公开导出关闭**。
> 输入仍仅为 approved 基础 snapshot
> （`snapshot_kind=internal-production`，build_id
> `20270101-4e4359531611fc91`）；含 sing review 数据的合并
> snapshot 继续被共享门禁 fail-closed 拒绝。iOS 客户端无桌面内核，
> 渲染 matcher 一律保持 `research-native`，不标 native/tested。

## 1. 最新官方文档复核（2027-01-02）

适配前已先详细检阅各客户端最新官方文档/官方样本/官方发布渠道；
第三方与仿冒风险站点不作依据。

| 客户端 | 钉版复核 | 官方依据 |
|---|---|---|
| Surge | iOS 6.1.1（App Store 复核，2027-01-02）；Mac 6.13.1 维持阶段 4 钉版 | https://manual.nssurge.com/rules/ruleset.html ；https://manual.nssurge.com/rules/domain.html ；https://manual.nssurge.com/rules/overview.html |
| Loon | 3.5.5（2026-12-24，App Store 复核） | https://nsloon.app/en/docs/Rule/ ；https://nsloon.app/en/docs/Rule/sub_rule/ |
| Shadowrocket | 维持 2.2.94 钉版；本次未找到官方公开规则语法文档 | 官方发布渠道仅 App Store；检索到的 shadowrocket* 站点为第三方/仿冒风险，不作依据 |
| Quantumult X | 维持 1.9.1 钉版；官方样本口径不变 | crossutility/Quantumult-X 官方样本（filter.snippet / sample.conf） |

## 2. Surge 深化（官方文档明确，已落地）

官方手册（2027-01-02 查阅）明确记载：

- 外部 RULE-SET 文件：纯文本逐行、无 policy；注释行以 `#`/`//`/`;`
  起；逐行选项 `no-resolve`/`extended-matching` 允许；`FINAL` 与
  `pre-matching` 不得入集；无效行跳过并警告（不使整集失效）；
  条目上限 iOS 6.0.0+/Mac 6.11.0+ 起取消。
- RULE-SET 引用行选项作用于全集：`no-resolve` 强制全集子规则
  no-resolve；`extended-matching` 强制全集域名规则同时匹配 TLS SNI
  与 HTTP Host，且**集内任一域名行带该标记即对全集域名规则生效**；
  `update-interval=<秒>` 默认 86400，负值禁用自动更新；
  `pre-matching` 仅 REJECT 家族 policy。
- DOMAIN-SET 文件：纯域名列表，裸行=精确匹配（同 `DOMAIN`），
  前导点行=本身+全部子域（同 `DOMAIN-SUFFIX`）；注释仅 `#`/`//`，
  空行忽略；无效行跳过并警告；引用行支持 `update-interval` 与
  `extended-matching`；**同一 URL/文件不得在同一 profile 中兼作
  RULE-SET 与 DOMAIN-SET**。
- 域名语义：`DOMAIN` 精确；`DOMAIN-SUFFIX` 本身+子域、点边界
  （不匹配 `content-google.com`）；`DOMAIN-KEYWORD` 子串字面量；
  大小写不敏感、尾随根点忽略；无 DOMAIN-REGEX 类型。

已落地（`tools/build_internal_clients.py`、
`tools/internal_snapshot.py`、`tools/reconcile_internal_products.py`）：

1. **Surge DOMAIN-SET 派生产物**（独立路径
   `surge-domain-set/geosite/<label>[@attrs].txt`，与 RULE-SET
   路径严格分离，满足同文件不可兼用约束）：仅渲染
   `domain`（裸行）与 `domain_suffix`（前导点行）去重值；
   `domain_keyword`/`domain_regex`/IP/ASN 不入派生集，逐
   namespace 在 product-manifest meta 中计数登记
   （`lossy_derived`、`lossy_missing_values`、各 matcher
   composition），并以 `derived_scope=surge-domain-set` 的
   derived-lossy 条目登记，不静默删除。派生集不改变主产物勾稽：
   渲染记录数仍以 RULE-SET 主产物为准，派生值不重复计入
   rendered records（product-manifest `total_values` 含派生值，
   与 Mihomo 派生口径一致，派生文件/值数可由 meta 区分）。
   无 domain/domain_suffix 值的 namespace 不出派生文件，
   其记录仍由 derived-lossy 条目计数。
2. **渲染前 fail-closed 校验**（`validate_list_value`，四
   .list 客户端共用）：官方「无效行跳过」不得成为静默丢数据的
   通道。每值做形态校验（非空、无空白/逗号/控制字符、
   domain/domain_suffix 为无前导/尾随点的点分隔标签、CIDR
   canonical 且地址族一致、ASN 为十进制裸数字且 ≤2^32-1），
   渲染行不得含 `FINAL`/`pre-matching`/`extended-matching`
   字段；不合格即构建失败并登记原因，而不是依赖客户端跳过。
3. **禁止默认注入 `extended-matching`**：该标记会扩大匹配面
   （SNI/Host），且集内一行带标记即全集生效；renderer 永不生成
   （全量产物 grep 零命中，回归测试覆盖），引用模板仅以注释
   说明其语义与风险，由用户显式决定。`no-resolve` 维持逐 IP
   行显式生成。
4. 能力矩阵新增 `surge-domain-set` 行：`domain`/`domain_suffix`
   为 `research-native`（官方格式明确但未真机），
   `domain_keyword`/`domain_regex`/`ip_cidr4`/`ip_cidr6`/`asn`
   为 `derived-lossy`（主产物无损承载），
   asn-origin-prefix/country-metadata `unsupported-report`，
   label_attribute/logical/invert 与注册国家冒充 geoip
   `unsupported-reject`。Surge product-manifest 以
   `derived_capability_matrices` 携带该行。

引用模板（占位，勿用；公开导出关闭，无订阅地址）：

```
# Surge RULE-SET（占位）
[Rule]
RULE-SET,https://example.invalid/surge/geosite/google.list,Proxy,no-resolve,update-interval=86400
# Surge DOMAIN-SET（占位；与 RULE-SET 路径严格分离，同文件不可兼用）
DOMAIN-SET,https://example.invalid/surge/surge-domain-set/geosite/google.txt,Proxy,update-interval=86400
# 注意：引用行加 extended-matching 会使全集域名规则同时匹配
# TLS SNI 与 HTTP Host，扩大匹配面；renderer 永不生成，
# 是否启用由用户显式决定。
```

## 3. Loon 深化（官方文档明确处先行，未明处保持 research）

官方文档（2027-01-02 查阅）明确记载：

- 匹配优先级（3.0.3+）：域名规则优先；未命中再解析 DNS 匹配
  IP 规则；其余按配置顺序；来源优先级
  **本地 > 插件 > 订阅**；无命中用 `FINAL` policy。
- 规则订阅：远程规则集，文件每行须为 Loon 支持的规则语法；
  官方引用示例形态为 `<url>,PROXY`（URL 后直接跟 policy）。
- 性能表确认 `DOMAIN`/`DOMAIN-SUFFIX`/`DOMAIN-WILDCARD`
  （3.5.3 build 1008+）/`IP-CIDR`/`IP-CIDR6`/`GEOIP`/`IP-ASN`
  类型存在；逻辑规则官方示例含 `GEOIP,CN,no-resolve` 子规则形态。

未明处（保持 research，不臆测）：订阅文件行形态是否带 policy、
注释容忍、`no-resolve` 在订阅行中的位置、引用行的
`tag=`/`enabled=`/更新间隔参数，官方订阅页均未完整记载。

已落地：

1. **修正引用模板**：以官方示例 `<url>,<policy>` 为准；
   阶段 4 模板中的 `policy=…, tag=…, enabled=true` 形态官方
   订阅页未证实，已从 docs/STAGE4_INTERNAL_ADAPTERS.md 模板中
   移除，降级标注为 research 假设，真机核实前不得作为推荐
   模板、不得渲染。
2. 文档化优先级语义对产物的影响：订阅规则优先级最低，
   本地/插件规则可覆盖；域名优先于 IP（DNS 解析后）意味着
   同 namespace 域名与 IP 行的相对顺序不决定首中，引用说明
   须写明，避免用户误判。
3. 渲染形态不变（逐行无 policy、IP 行 `,no-resolve`、
   `IP-ASN` 裸数字），全部 `research-native`；
   `domain_regex` 继续 `unsupported-report`。行形态
   fail-closed 校验同样适用。

引用模板（占位，勿用）：

```
# Loon 规则订阅（占位，research；官方示例形态 <url>,<policy>）
[Remote Rule]
https://example.invalid/loon/geosite/google.list,PROXY
# policy=/tag=/enabled=/更新间隔参数官方订阅页未证实，
# 真机核实前不作推荐模板。
```

## 4. Shadowrocket / Quantumult X（research 维持）

- Shadowrocket：无官方公开规则语法文档（本次复核结论不变）；
  社区 .list 形态仅作格式假设，全部 `research-native`；
  `IP-ASN` 官方未证实，继续不渲染、`unsupported-report`；
  `domain_regex` 同样 `unsupported-report`。真机（2.2.94）
  验证前不标 native/implemented/tested。
- Quantumult X：官方样本记载小写 `host`/`host-suffix`/
  `host-keyword`/`ip-cidr`/`ip6-cidr`/`ip-asn`、行内 policy
  必填、`filter_remote` 的 `force-policy` 覆盖文件内 policy；
  官方样本无 domain-regex、无 no-resolve 形态：regex
  `unsupported-report`，IP 行不带 no-resolve 的语义差
  （域名流量可能触发解析）继续登记。产物占位 policy 与
  force-policy 引用要求不变，全部 `research-native`。
- 两客户端同样适用行形态 fail-closed 校验；校验只拒绝
  无法无损渲染的值，不改变 research 状态与勾稽。

## 5. 能力矩阵勾稽与全量复算（2027-01-02）

输入记录 1,823,899（geosite canonical 122,085 + ipverse
1,701,814）；excluded 528,647（asn-origin-prefix 528,156 +
country-metadata 491）。逐客户端
`输入 = 渲染 + unsupported + excluded` 精确成立，主产物
文件/值数与阶段 4 逐数一致：

| 客户端 | 主产物文件 | 主产物值 | 渲染记录 | unsupported 记录 |
|---|---:|---:|---:|---:|
| Surge | 2,567 | 1,306,234 | 1,294,874 | 378（domain_regex） |
| Shadowrocket | 2,565 | 1,081,573 | 1,070,213 | 225,039（regex 378 + ASN 224,661） |
| Quantumult X | 2,567 | 1,306,234 | 1,294,874 | 378（domain_regex） |
| Loon | 2,567 | 1,306,234 | 1,294,874 | 378（domain_regex） |

Surge 另有 DOMAIN-SET 派生 2,066 文件 / 133,067 值
（product-manifest 合计 4,633 文件 / 1,439,301 值）；
derived-lossy 登记记录 1,173,545（keyword/regex/IP/ASN，
主产物无损承载，不入 rendered/unsupported 勾稽）。
独立复算（`reconcile_internal_products.py`，不复用 renderer
分组代码）逐 namespace×matcher 精确相等：四客户端主产物
各核 1,306,234/1,081,573 值，Surge 派生集另核 133,067 值
（裸行/前导点集合等式）。Surge 确定性双跑逐文件一致；
`extended-matching` 全量零命中。本地测试 69 例全过
（原 66 + 派生集/校验/对账 3 例）。

## 6. 遗留与真机抽查清单

- 真机抽查（用户配合，未做不标 tested）：Surge DOMAIN-SET
  导入与 RULE-SET 同 profile 共存（不同文件）、注释头容忍、
  `update-interval` 与源不可达回退；Loon 引用形态
  `<url>,<policy>`、订阅行 policy/注释/no-resolve 容忍、
  优先级（本地>插件>订阅、域名>IP）；Quantumult X
  force-policy 覆盖与无 no-resolve 解析行为；Shadowrocket
  IP-ASN 拒/忽略、注释头容忍；含 `!/@/+` 文件名 URL 编码。
- 公开导出保持关闭；无订阅地址；明细不入公开树；
  sing review 隔离不变。
