# 阶段 4 内部适配：Surge / Shadowrocket / Quantumult X / Loon / V2Ray / Xray（internal only）

> 状态：内部产物已全量生成并对账（2027-01-01）；**公开导出关闭**，
> 无订阅地址，不向公开仓库/分支写产物。输入仅为 approved 基础
> snapshot（`snapshot_kind=internal-production`，v2fly MIT +
> ipverse CC0-1.0）；合并 snapshot（含 sing review 数据）被共享
> 门禁层 fail-closed 拒绝，sing 数据不进入任何客户端产物、
> attribution 与报告。asn-origin-prefix 与 geoip.dat 只做决策
> 分析（docs/ASN_GEOIP_DECISION.md），未开启。

## 官方文档检阅记录（硬性依据）

检阅日期：**2027-01-01**。适配每个客户端前已详细检阅其最新官方
文档/官方样本/官方发布渠道，格式与样式以官方文档与真实解析
测试为准，不凭旧经验或第三方转述；官方未记载处明确标注，
相应 matcher 只标 research 或 unsupported-report，不标 native。

| 客户端 | 钉版（2027-01-01 查阅） | 官方文档 / 渠道 |
|---|---|---|
| Surge | iOS 6.1.1（2026-12-24，App Store）；Mac 6.13.1 build 13110（2026-12-17，官方 release notes） | https://manual.nssurge.com/rules/ruleset.html ；https://manual.nssurge.com/rules/domain.html ；https://manual.nssurge.com/rules/ip.html ；https://manual.nssurge.com/rules/overview.html ；https://www.nssurge.com/support/mac/release-notes |
| Shadowrocket | 2.2.94（2026-12-22，App Store，Shadow Launch Technology Limited） | https://apps.apple.com/gb/app/shadowrocket/id932747118 （官方发布渠道；**无官方公开规则语法文档**，见下） |
| Quantumult X | 1.9.1（2026-12-10，App Store，Cross Utility Ltd） | https://raw.githubusercontent.com/crossutility/Quantumult-X/master/filter.snippet （官方样本）；官方 sample.conf（filter_local/filter_remote 形态，crossutility/Quantumult-X 仓库）；https://apps.apple.com/us/app/quantumult-x/id1443988620 |
| Loon | 3.5.5（2026-12-24，App Store，Loon Lab Limited） | https://nsloon.app/en/docs/Rule/ ；https://nsloon.app/en/docs/Rule/sub_rule/ ；https://nsloon.app/en/docs/General/ ；https://apps.apple.com/us/app/loon/id1373567447?platform=mac |
| V2Ray | v5.57.2（2026-11-30，v2fly/v2ray-core release） | https://www.v2fly.org/en_US/config/routing.html ；https://github.com/v2fly/v2ray-core/releases |
| Xray | v26.12.31（2026-12-31，XTLS/Xray-core release） | https://xtls.github.io/en/config/routing.html ；https://github.com/XTLS/Xray-core/releases |

关键检阅结论：

- **Surge**：外部 RULE-SET 文件为纯文本逐行、无 policy 字段，
  注释行以 `#`/`//`/`;` 起，逐行选项 `no-resolve`/
  `extended-matching` 允许，`FINAL`/`pre-matching` 不得入集，
  无效行跳过并警告（不使整集失效）；引用
  `RULE-SET,<url|path>,<policy>[,no-resolve][,update-interval=秒]`
  （默认 86400，负值禁用自动更新）；条目上限 iOS 6.0.0+/Mac
  6.11.0+ 起取消（此前 1,000,000）。域名规则
  `DOMAIN`（精确）/`DOMAIN-SUFFIX`（本身+子域、点边界）/
  `DOMAIN-KEYWORD`（子串、字面）/`DOMAIN-WILDCARD`（`*` 跨点、
  `?`、`[...]`），大小写不敏感；**无 DOMAIN-REGEX**。IP 规则
  `IP-CIDR`/`IP-CIDR6`/`GEOIP`/`IP-ASN`（十进制 ASN，`AS` 前缀
  亦可），`no-resolve` 跳过未解析域名；GEOIP 用 MaxMind
  GeoLite2 Country（`geoip-maxmind-url` 可换源），IP-ASN 用
  内置 GeoLite2 ASN（随 App 更新、无独立下载）——注册国家集
  禁止用 GEOIP 表达（底线）。DOMAIN-SET 为纯域名列表
  （裸行=精确、前导点=后缀），与 RULE-SET 同 URL/文件不可
  兼用；本项目混合 matcher 只出 RULE-SET 形态 .list。
- **Shadowrocket**：官方公开渠道只有 App Store 页面，记载
  「domain match / domain suffix / domain keyword / CIDR IP
  range / GeoIP lookup、完整 IPv6」；**未找到官方规则语法
  文档**（检索到的 shadowrocket* 站点均为第三方/仿冒风险
  来源，不作依据）。社区 .list 形态（`DOMAIN/DOMAIN-SUFFIX/
  DOMAIN-KEYWORD/IP-CIDR/IP-CIDR6` 逐行无 policy、
  `RULE-SET,<url>,<policy>` 引用、`#` 注释）仅作格式假设：
  全部 matcher 标 research-native，`IP-ASN` 官方与社区口径
  均不足以定版，**不渲染、登记 unsupported-report**；
  domain_regex 同样 unsupported-report。真机（2.2.94）验证前
  不得标 native/implemented/tested。
- **Quantumult X**：官方样本 filter.snippet 与 sample.conf
  记载小写类型 `host`/`host-suffix`/`host-keyword`/
  `host-wildcard`/`ip-cidr`/`ip6-cidr`/`geoip`/`ip-asn`/
  `final`，行形态 `类型, 值, policy`（policy 必填）；
  `[filter_remote]` 引用形态
  `<url>, tag=<名>, force-policy=<policy>, update-interval=秒,
  enabled=true`，force-policy 覆盖文件内 policy（官方样本
  注释明文）。**官方样本无 domain-regex、无 no-resolve
  形态**：regex 登记 unsupported-report；IP 行不带 no-resolve，
  域名流量可能触发解析（语义差登记，真机核实）。产物文件内
  policy 为占位 `proxy`，引用模板必须写 force-policy。
- **Loon**：官方文档记载规则优先级（3.0.3+：域名规则优先、
  未命中再解析 DNS 匹配 IP 规则、本地 > 插件 > 订阅、
  FINAL 兜底）、规则类型含 `DOMAIN`/`DOMAIN-SUFFIX`/
  `DOMAIN-KEYWORD`/`DOMAIN-WILDCARD`（3.5.3 build 1008+）/
  `IP-CIDR`/`IP-CIDR6`/`GEOIP`/`IP-ASN`（性能表与
  `geoip-url`/`ipasn-url` 数据库设置，ipasn-url 须 3.2.3+）；
  规则订阅页只记载「远程规则集、每行须为 Loon 支持的规则
  语法」与引用示例，**未完整记载订阅文件行形态（是否带
  policy、注释、no-resolve 位置）**。社区 .list 形态（逐行
  无 policy、IP 行 `,no-resolve`）作格式假设，全部标
  research-native，regex unsupported-report，真机（3.5.5）
  验证前不标 native。
- **V2Ray**（v5.57.2）：routing `rules[]` 逐条首中生效，
  多字段同 rule 为 AND（domain 与 ip 须分 rule）；domain 值
  形态：纯字符串=子串、`regexp:`、`domain:`（本身+子域）、
  `full:`（精确）、`geosite:<类别>`、`ext:<file>:<tag>`
  （资源目录、geosite.dat 格式）；ip 值形态：IP/CIDR/
  `geoip:<CC>`/`ext[-ip]:<file>:<tag>`；`domainStrategy`
  AsIs/IPIfNonMatch/IPOnDemand 决定域名是否解析后匹配 IP
  规则。**无 ASN matcher**。注册国家只出显式 CIDR `ip`
  片段，不生成 `geoip:` 命名。
- **Xray**（v26.12.31）：与 V2Ray 同构并扩展：domain 另有
  `keyword:`（纯字符串等价）、`dotless:`、`geosite:<类别>
  [@attribute]` 属性过滤（官方明文）；ip 另有反选 `!` 语义
  （本项目不生成）；`domainStrategy` 同三档。**无 ASN
  matcher**。geosite.dat 随 release 打包（标准版），
  `ext:geosite.dat:<tag>` 与 `geosite:<tag>` 等价。

## 能力矩阵（阶段 4）

状态：native / research-native / unsupported-report /
unsupported-reject；矩阵随代码入库（`CAPABILITY_MATRIX`），
变更须附真实解析或真机证据。iOS 四客户端无桌面内核，渲染
matcher 一律 research-native（真机前不去前缀、不标 tested）。

| matcher / semantics | Surge .list | Shadowrocket .list | Quantumult X .list | Loon .list | V2Ray JSON+dat | Xray JSON+dat |
|---|---|---|---|---|---|---|
| domain | research `DOMAIN,` | research `DOMAIN,` | research `host,,proxy` | research `DOMAIN,` | native `full:` | native `full:` |
| domain_suffix | research `DOMAIN-SUFFIX,` | research 同左 | research `host-suffix,` | research 同 Surge | native `domain:` | native `domain:` |
| domain_keyword | research `DOMAIN-KEYWORD,` | research 同左 | research `host-keyword,` | research 同 Surge | native `keyword:` | native `keyword:` |
| domain_regex | unsupported-report | unsupported-report | unsupported-report | unsupported-report | native `regexp:` | native `regexp:` |
| ip-prefix（注册国家） | research `IP-CIDR/6,...,no-resolve` | research 同左 | research `ip-cidr/ip6-cidr`（无 no-resolve，语义差） | research 同 Surge | native `ip` CIDR | native `ip` CIDR |
| asn metadata | research `IP-ASN,`（内置 ASN 库） | unsupported-report（官方未证实） | research `ip-asn,` | research `IP-ASN,`（ipasn 库） | unsupported-report | unsupported-report |
| asn-origin-prefix / country-metadata | unsupported-report | unsupported-report | unsupported-report | unsupported-report | unsupported-report | unsupported-report |
| label_attribute/logical/invert、注册国家冒充 geoip | unsupported-reject | unsupported-reject | unsupported-reject | unsupported-reject | unsupported-reject | unsupported-reject |

硬规则：不支持的 matcher 不得静默删除；每客户端必生成
`unsupported-report.json`（空亦生成）；勾稽
输入 = 渲染 + excluded + unsupported 逐客户端精确成立；
产物路径/文件名不得出现 `geoip` 字样；attribution 出现
sing 即隔离被突破、构建失败。

## 产物布局（internal）

```
<output>/internal/
  surge/ shadowrocket/ quantumult-x/ loon/
          geosite/<label>[@attrs].list
          rir-country/<CC>.list
          network-registration-country/<CC>.list
          asn-registration.list / asn-origin-metadata.list
            （Shadowrocket 无 ASN 文件）
  v2ray/ xray/
          geosite/<label>[@attrs].json（{"domain":[...]} 片段）
          rir-country/<CC>.json / network-registration-country/<CC>.json
            （{"ip":[...]} 片段；无 ASN 文件）
          geosite.dat + geosite.dat.sha256sum
            （与 Mihomo 混合方案同一确定性字节）
  每客户端：INTERNAL_ONLY.txt、snapshot-manifest.json（副本）、
            product-manifest.json、unsupported-report.json、
            ATTRIBUTION.md、attribution.json、licenses/
```

.list 文件带 attribution 头注释（Surge 官方 `#` 注释依据；
Shadowrocket/Loon/Quantumult X 注释容忍官方未明示，真机
核实项，attribution 同时走 sidecar）。V2Ray/Xray JSON 片段
不带 outboundTag，插入 `routing.rules` 时由用户补
`outboundTag`/`balancerTag`；domain 与 ip 永不同 rule
（AND 语义门禁）。label 含 `!`、变体含 `@`/`+` 的文件名
保留原样，Raw URL 百分号编码待真机/内核实测，不得宣称
兼容。引用模板（占位，勿用）：

```
# Surge（占位）
[Rule]
RULE-SET,https://example.invalid/surge/geosite/google.list,Proxy,update-interval=86400
# Shadowrocket（占位，research）
[Rule]
RULE-SET,https://example.invalid/shadowrocket/geosite/google.list,PROXY
# Quantumult X（占位，force-policy 必填）
[filter_remote]
https://example.invalid/quantumult-x/geosite/google.list, tag=geosite-google, force-policy=proxy, update-interval=86400, enabled=true
# Loon（占位，research；官方示例形态 <url>,<policy>。
# policy=/tag=/enabled= 形态官方订阅页未证实，2027-01-02
# 已移除，见 docs/IOS_ADAPTER_DEEPENING.md）
[Remote Rule]
https://example.invalid/loon/geosite/google.list,PROXY
```

> 2027-01-02 iOS 深化：Surge 新增 DOMAIN-SET 派生产物
> （`surge-domain-set/geosite/<label>[@attrs].txt`，与 RULE-SET
> 路径分离）、四 .list 客户端行形态 fail-closed 校验、Loon
> 模板按官方示例修正；Shadowrocket/Quantumult X 维持 research。
> 详见 docs/IOS_ADAPTER_DEEPENING.md。

```json
// V2Ray/Xray（占位）：geosite.dat 置于资源目录后
{"routing": {"domainStrategy": "IPIfNonMatch", "rules": [
  {"type": "field", "domain": ["geosite:google", "geosite:google@cn"],
   "outboundTag": "proxy"},
  {"type": "field", "ip": ["192.0.2.0/24"], "outboundTag": "direct"}]}}
```

## 全量内部产物对账（2027-01-01，build_id 20270101-4e4359531611fc91）

输入记录 1,823,899（geosite canonical 122,085 + ipverse
1,701,814）；excluded asn-origin-prefix 528,156、
country-metadata 491。

| 客户端 | 文件 | 值 | 渲染记录 | unsupported 记录 | 说明 |
|---|---:|---:|---:|---:|---|
| Surge | 2,567 | 1,306,234 | 1,294,874 | 378（domain_regex） | .list，research |
| Shadowrocket | 2,565 | 1,081,573 | 1,070,213 | 225,039（regex 378 + ASN 224,661） | .list，无 ASN 文件，research |
| Quantumult X | 2,567 | 1,306,234 | 1,294,874 | 378（domain_regex） | .list 占位 policy，research |
| Loon | 2,567 | 1,306,234 | 1,294,874 | 378（domain_regex） | .list，research |
| V2Ray | 2,567 | 1,204,083 | 1,070,591 | 224,661（ASN） | JSON 片段 2,565 + geosite.dat（122,085 条）+ sha256sum |
| Xray | 2,567 | 1,204,083 | 1,070,591 | 224,661（ASN） | 同 V2Ray，dat 逐字节一致 |

勾稽：每客户端 输入 = 渲染 + unsupported + excluded（528,647）
精确成立；独立复算（`reconcile_internal_products.py`）逐
namespace×matcher 值集合与六客户端产物精确相等（.list 各核
1,306,234/1,081,573 值，V2Ray/Xray 片段各核 1,081,998 值 +
dat sha256sum 校验）。regex 去重值 425 个（378 条记录分布
44 个 label，变体双计口径）不入四 iOS 客户端产物，逐项登记
unsupported-report。九客户端确定性双跑 31,747 文件逐文件一致（diff -qr
零差异，见 DEVELOPMENT_LOG）。

## 真实解析测试（2027-01-01，本地执行；CI 不覆盖二进制/真机）

- V2Ray v5.57.2 / Xray v26.12.31：官方 GitHub release 下载
  固定版本并记录 sha256（见 DEVELOPMENT_LOG）；最小配置
  引用 `ext:geosite.dat:google`、`ext:geosite.dat:google@cn`
  （全量 dat）、`full:`/`domain:`/`keyword:`/`regexp:`（含
  逗号量词）与 IPv4/IPv6 CIDR `ip` 规则，两核心配置测试
  均通过（`v2ray test` / `xray run -test`，exit 0）；负例
  未知类别 `ext:geosite.dat:no-such-label-xyz` 两核心均
  拒绝（exit 非 0），证明类别/属性引用真实加载而非忽略。
- Surge/Shadowrocket/Quantumult X/Loon：无桌面内核，未做
  真机导入，状态 research，不标 tested；YAML/文本层只做
  结构与对账校验。真机清单：每客户端抽 geosite label、
  变体、rir-country、asn（Shadowrocket 验 IP-ASN 是否
  被拒/忽略）各一文件，核注释头容忍、no-resolve 语义
  （QX 无此形态）、force-policy 覆盖（QX）、更新间隔与
  源不可达回退、含 `!/@/+` 文件名 URL 编码。

## 遗留

- iOS 四客户端 + Egern/Mihomo GUI/sing-box App 真机抽查
  （用户配合）；未做不标 tested。
- asn-origin-prefix / geoip.dat 决策待用户（分析见
  docs/ASN_GEOIP_DECISION.md，未开启）。
- Snapshot CI Workflows 403 未解决：snapshot 构建与二进制
  真实解析仅本地验证，CI 不覆盖，不得宣称通过。
- Raw 承载方式与公开导出待用户单独批准；无订阅地址。
