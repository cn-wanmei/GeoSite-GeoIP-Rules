# Shadowrocket / Quantumult X 格式证据与分发决策（2027-01-02）

> 结论先行：**Quantumult X 官方样本证实 → 加入 dist**（路径定版
> `quantumultx/`，与 `loon/` 同构）；**Shadowrocket 无官方公开规则
> 语法文档 → 保持 research，不进 dist**（路径预留 `shadowrocket/`，
> 同构 `loon/`，真机证实后一次定版启用）。两客户端均未真机抽查，
> 不标 tested/native。sing review、pending 明细、RIR 注册冒充地理
> 位置的底线不变。

## 1. 官方文档检阅（2027-01-02）

| 客户端 | 最新版本（官方发布渠道） | 官方依据 | 结论 |
|---|---|---|---|
| Quantumult X | 1.9.1（App Store，Cross Utility Ltd） | 官方仓库 crossutility/Quantumult-X：`sample.conf`（标题 v1.9.0 build 973）、`filter.snippet`、`url-scheme.md` | 格式证实（见 §2） |
| Shadowrocket | 2.2.94（App Store，Shadow Launch Technology Limited） | 官方发布渠道仅 App Store 页面（仅产品说明，无规则语法）；检索到的 shadowrocket*「官方站」均为第三方/仿冒风险 SEO 站点，不作依据 | 无官方语法文档，未证实 |

Quantumult X 官方样本 URL（2027-01-02 查阅）：

- https://raw.githubusercontent.com/crossutility/Quantumult-X/master/sample.conf
- https://raw.githubusercontent.com/crossutility/Quantumult-X/master/filter.snippet
- https://apps.apple.com/us/app/quantumult-x/id1443988620

Shadowrocket 官方发布渠道：

- https://apps.apple.com/gb/app/shadowrocket/id932747118

## 2. Quantumult X 证实范围（官方样本逐项）

`sample.conf`（v1.9.0 build 973）与 `filter.snippet` 明确记载：

- 注释行以 `;`、`#`、`//` 开头。
- `[filter_remote]` 引用形态：
  `<url>, tag=<tag>, force-policy=<policy>, enabled=true`；
  官方注释明确：存在 `force-policy` 时，远程资源文件内的 policy
  被忽略、以 force-policy 为准。
- `[filter_local]` 与 `filter.snippet` 的规则行形态（小写、逗号后
  空格、行内 policy 必填）：
  `host, www.google.com, proxy`、`host-suffix, googleapis.com, proxy`、
  `host-keyword, adsite, reject`、`host-wildcard, *.goo?le.com, proxy`、
  `ip-cidr, 10.0.0.0/8, direct`、`ip6-cidr, 2001:4860:4860::8888/32, direct`、
  `geoip, cn, direct`、`ip-asn, 6185, proxy`、`final, proxy`。

据此本项目渲染对齐官方样本：

- 类型映射：domain→`host`、domain_suffix→`host-suffix`、
  domain_keyword→`host-keyword`、ip_cidr4→`ip-cidr`、
  ip_cidr6→`ip6-cidr`、asn→`ip-asn`；行形态
  `<type>, <value>, proxy`（占位 policy，引用必须 `force-policy`
  覆盖；2027-01-02 起逗号后空格与官方样本一致，此前无空格形态
  官方未记载，已修正渲染器与独立复算解析）。
- 官方样本无 domain-regex、无 no-resolve 形态：domain_regex
  继续 `unsupported-report`（逐类别文件口径 68 类别/425 条，与
  surge/loon 一致），IP 行不带 no-resolve 的语义差（域名流量可能
  触发解析）在 dist README 与 unsupported-report 中登记。
- 不生成 `final` 行（每个文件是单一类别集，final 属于用户主
  配置；官方 filter.snippet 的 final 是整表样本，不构成单类别
  文件必须带 final 的证据）——此项与注释头容忍、大文件上限、
  `ip-asn` 在远程资源中的实际匹配行为同属真机待核清单（§5），
  不因此阻塞分发：格式本体已有官方样本，风险与已分发的
  Loon（订阅行形态官方未完整记载）同级且证据更强。

## 3. Shadowrocket 未证实证据

- 官方仅 App Store 产品页（2.2.94，Shadow Launch Technology
  Limited），无公开规则语法文档、无官方样本配置、无官方仓库。
- 检索结果中自称「Shadowrocket Official Site/Guide」的多个
  shadowrocket* 域名站点内容互相复制、含与 App Store 事实矛盾
  的说法（如多平台免费版），判定为第三方/仿冒风险，不作依据。
- 社区 .list 形态（`DOMAIN-SUFFIX,<value>`、
  `IP-CIDR,<cidr>,no-resolve`、远程 `RULE-SET,<url>,<policy>`）
  仅作格式假设：内部产物继续生成并全量对账，但 `IP-ASN` 不渲染
  （unsupported-report）、domain_regex 不渲染，全部
  research-native；**不进 dist**，dist 门禁反向扫描继续拒绝
  `shadowrocket` 字样出现在分发树。
- 路径预留：真机证实后按 `shadowrocket/geosite/<stem>.list`、
  `shadowrocket/rir-country/<cc>.list`、
  `shadowrocket/asn/asn-registration.list` 一次定版启用
  （与 loon/quantumultx 同构），无需再改路径。

## 4. 内部生成与逐条对账（2027-01-02）

输入：approved internal-production snapshot
`20270101-ee51cd50a5cb7881`（v2fly MIT + ipverse CC0；该本地
snapshot 早于 china-list，dist 发布在 CI 以含 china-list 的
snapshot 重建，计数差恰为 china-list 一文件/107,645 值）。

| 客户端 | 内部文件 | 内部值 | dist 口径文件* | dist 口径值* | unsupported（内部口径） |
|---|---:|---:|---:|---:|---|
| shadowrocket | 2,565 | 1,078,082 | 2,312 | 383,827 | regex 52 类别 + asn 2 + asn-origin/country-metadata |
| quantumult-x | 2,567 | 1,302,744 | 2,313 | 510,723 | regex 52 类别 + asn-origin/country-metadata |
| loon（对照） | 2,567 | 1,302,744 | 2,313 | 510,723 | 同 quantumult-x |

\* dist 口径 = geosite + rir-country + asn-registration（不含
network-registration-country、asn-origin；shadowrocket 无 asn
文件）。含 china-list 后 quantumultx 预期 2,314 文件/618,368 值，
与 loon r3 完全一致；shadowrocket 假设口径 2,313 文件/491,472 值。

独立复算（不复用渲染器分组代码，逐文件集合等式）：

- quantumult-x 全部 2,567 文件、1,302,744 值与 loon 逐文件
  集合精确相等（类型映射与占位 policy 归一后），不一致文件 0。
- shadowrocket 全部 2,565 文件、1,078,082 值与 loon 对应文件
  精确相等；loon 独有文件恰为 `asn-registration.list` 与
  `asn-origin-metadata.list`（IP-ASN 未证实不渲染的预期差）。
- 勾稽：输入 = 渲染 + unsupported + excluded，渲染器
  `verify_accounting` 与 product-manifest 计数一致；
  domain_regex 逐类别文件口径在 dist 门禁中与 surge/loon 同法
  派生（68/425），rendered + unsupported = canonical 类别计数。

## 5. 真机样本包与待核清单

真机样本包（用户配合，未做不标 tested）：
`workspace/your_files/geosite-geoip-ios-sample-pack-20270102/`
（Quantumult X / Shadowrocket 各一份小样本 + 引用片段 + 核对表）。

Quantumult X（1.9.1）待核：`filter_remote` 导入
`quantumultx/geosite/google.list` 与 `quantumultx/rir-country/cn.list`
是否报错；`#` 注释头容忍；force-policy 覆盖占位 `proxy`；
host/host-suffix/host-keyword/ip-cidr/ip6-cidr/ip-asn 实际命中；
无 final 行的远程资源行为；大文件（china-list 107,645 行、
asn-registration）导入与更新；`geolocation-not-cn` 文件名。

Shadowrocket（2.2.94）待核（证实门槛）：远程 RULE-SET 引用形态；
无 policy 行（`DOMAIN-SUFFIX,<value>`）与带 policy 行何者被接受；
`#` 注释头容忍；IP-CIDR/IP-CIDR6 + no-resolve；DOMAIN-KEYWORD；
IP-ASN 是否存在（证伪则维持不渲染）；大文件上限。全部通过后
才按 §3 预留路径加入 dist 并重新分发。

## 6. 追加（2027-01-02 晚）：真机样本与 Shadowrocket 代码层全量加入

§3/§5 的「保持 research、不进 dist」结论已被用户真机证据更新，
本节为准（历史记录保留不改写）：

- **Quantumult X 真机通过**：用户 2027-01-02 真机验证 QX 规则集
  通过。全量真机矩阵（大文件、全部 matcher 命中）未做，仍不标
  tested。
- **Shadowrocket 真机格式样本**（用户提供，以此为准）：
  `DOMAIN,xxx` / `DOMAIN-SUFFIX,xxx` / `DOMAIN-KEYWORD,xxx` /
  `IP-ASN,20473,no-resolve` / `IP-CIDR,x.x.x.x/32,no-resolve`，
  行内无 policy 后缀（policy 由 RULE-SET 引用行指定）。据此
  IP-ASN 由 unsupported-report 改为渲染
  `IP-ASN,<asn>,no-resolve`，asn 命名空间与 loon/quantumultx
  同口径分发 `shadowrocket/asn/asn-registration.list`。
- **IP-CIDR6 证据等级**：用户样本未直接含 IPv6 行，官方仍无公开
  规则语法文档（§1 结论不变，shadowrocket*「官方站」仍为
  第三方/仿冒风险，不作依据）。`IP-CIDR6,<cidr>,no-resolve`
  为公开社区 Shadowrocket 规则集的一致惯例形态（多个公开
  GitHub 规则仓库的 .list 样本均以此形态写 IPv6 且 IP 行带
  no-resolve、无 policy 列；亦有个别生成器把 IPv6 并入
  IP-CIDR 类型，属少数派且与 Surge 同族形态不一致，不采）。
  证据等级：社区惯例（中），低于真机样本（高）；渲染采用
  IP-CIDR6，待用户真机抽查 IPv6 类别（如
  `shadowrocket/rir-country/cn.list` 的 IPv6 行）后升级证据
  等级。在此之前不标 tested。
- **domain_regex**：样本与社区惯例均无 domain-regex 形态，
  继续 unsupported-report 逐类别实际值清单（与
  surge/loon/quantumultx 同口径，rendered + unsupported =
  canonical 逐值对账），不静默删除。
- **路径一次定版**：`shadowrocket/geosite/<stem>.list`、
  `shadowrocket/rir-country/<cc>.list`、
  `shadowrocket/geoip-country/<cc>.list`、
  `shadowrocket/geoip-service/<svc>.list`、
  `shadowrocket/asn/asn-registration.list`，与 loon/quantumultx
  同构；catalog/manifest/能力矩阵/README 生成器/RULESETS
  全量表/逐条对账门禁（含行形态严格校验与变异拦截）同步纳入。
- **分发时点**：本次仅代码层加入，不单独发布 dist；下次统一
  分发时 shadowrocket/ 随 dist 进入。当前 tag
  `rules-20270102-r7` 的 dist 树不含 shadowrocket/，
  `dist-manifest.json` 仍如实记录 r7。
