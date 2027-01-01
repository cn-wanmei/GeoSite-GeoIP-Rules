# 阶段 3 内部适配：Mihomo / sing-box / Egern（internal only）

> 状态：内部产物已全量生成并对账（2027-01-01）；**公开导出关闭**，无订阅地址，
> 不向公开仓库/分支写产物。输入仅为 approved 基础 snapshot
> （`snapshot_kind=internal-production`，v2fly MIT + ipverse CC0-1.0）；
> 合并 snapshot（含 sing review 数据）被共享门禁层 fail-closed 拒绝，
> sing 数据不进入任何客户端产物、attribution 与报告。

## 官方文档检阅记录（硬性依据）

检阅日期：**2027-01-01**。适配每个客户端前已详细检阅其最新官方文档，
格式与样式以官方文档与真实解析测试为准，不凭旧经验或第三方转述。

| 客户端 | 钉版 | 官方文档（2027-01-01 查阅） |
|---|---|---|
| Mihomo | v1.19.36（2026-12-24 稳定版；Alpha 滚动通道不作基线） | https://wiki.metacubex.one/en/config/rule-providers/ ；https://wiki.metacubex.one/en/config/rule-providers/content/ ；https://wiki.metacubex.one/en/config/rules/ ；https://wiki.metacubex.one/en/handbook/syntax/ ；https://wiki.metacubex.one/en/config/general/ ；https://github.com/MetaCubeX/mihomo/releases |
| sing-box | v1.14.13（2026-12-31 稳定版；v1.15.0-beta.8 不作基线，文档含 1.15 先行内容须区分） | https://sing-box.sagernet.org/configuration/rule-set/ ；https://sing-box.sagernet.org/configuration/rule-set/headless-rule/ ；https://sing-box.sagernet.org/configuration/rule-set/adguard/ ；https://sing-box.sagernet.org/changelog/ ；https://sing-box.sagernet.org/migration/ ；https://sing-box.sagernet.org/deprecated/ ；https://github.com/SagerNet/sing-box/tags |
| Egern | App 2.22.0（2026-12-11，iOS 16+；无桌面内核） | https://www.egernapp.com/docs/configuration/rules/ ；https://egernapp.com/docs/configuration/example/ ；https://www.egernapp.com/docs/configuration/dns/ ；https://gen.egernapp.com/ ；https://apps.apple.com/us/app/egern/id1616105820?l=en-US |

关键检阅结论：

- Mihomo rule-provider behavior `domain`/`ipcidr`/`classical`、format
  `yaml`/`text`/`mrs`，`mrs` 仅 domain/ipcidr，`mihomo convert-ruleset`
  转换；classical 支持除 rule-set/sub-rule 外全部路由规则（`MATCH`
  官方未明示，按 unsupported-reject 不生成）；domain 通配 `+.x` =
  本身+子域、`.x` = 仅子域、裸域名官方未明文定义精确（实测门禁保留）；
  `path` 限 HomeDir（`SAFE_PATHS` 放行）；YAML `#` 注释有官方语法依据，
  text 注释官方未明示（主产物用 YAML 回避）；`IP-ASN` 依赖客户端
  ASN mmdb（`geox-url.asn`），无 mmdb 时运行时条目数为 0（2027-01-01
  v1.19.36 实测：`-t` 通过、API ruleCount=0 并尝试下载 ASN.mmdb）。
- sing-box rule-set source JSON `{"version":1,"rules":[...]}`（1.8.0
  引入，version=1 兼容面最大）；headless 字段 `domain`/`domain_suffix`/
  `domain_keyword`/`domain_regex`/`ip_cidr`（v4/v6 同数组），**无 ASN
  字段**；`domain_suffix` **不加前导点**（无点=本身+子域，`.cn`=仅子域，
  1.9.0 语义）；同 rule 对象域名/IP 为 OR 组；`download_detour` 1.14
  弃用改 `http_client`（1.16 移除）；`domain_match_strategy` 仅 source、
  编译 binary 报错，列禁用字段；DNS 规则引用含 `ip_cidr` 的 rule-set
  在 1.14 有新限制，引用说明以 route 用法为主。
- Egern 官方文档只记载主配置规则类型、`rule_set` 引用
  （match/policy/update_interval、本地或远程、集内 OR）与
  `geoip_db_url`/`asn_db_url`，**未记载 `*_set` 规则集文件格式**；
  主配置 `asn` 示例为 `"AS13335"`，社区 `asn_set` 样本为纯数字字符串，
  等价性官方未载。故 Egern 全部 matcher 保持 **research**，真机验证前
  不得标 native/implemented/tested；YAML 字节保持阶段 1 口径，
  attribution 只走 sidecar（注释容忍官方未明示）。

## 架构（3.0 共享门禁层）

- `tools/internal_snapshot.py`：唯一门禁层——manifest 校验
  （public_export=false、publication_target=internal、**snapshot_kind
  白名单仅 internal-production**）、来源白名单（v2fly MIT + ipverse
  CC0-1.0 且 approved；sing 不在白名单）、data_file sha256/size/
  record_count 对账、geoip source_file_id 引用完整性、中立分组 IR
  （namespace 与 Egern 语义一致，变体同时进 base）、能力矩阵、
  unsupported-report 勾稽（输入 = 渲染 + excluded + unsupported，
  不平即失败）、attribution sidecar、原子写
  `<output>/internal/<client>/`（拒绝 dist/public/raw 路径成分）。
- `tools/build_internal_clients.py`：Mihomo/sing-box/Egern renderer，
  只写各自渲染，不复制门禁。工具钉版校验：版本不符拒绝生成；
  `--no-binary` 显式跳过 .mrs/.srs 并登记入 product-manifest。
- `tools/build_egern_from_snapshot.py`：阶段 1 入口保留，委托共享层。
- `tools/reconcile_internal_products.py`：独立复算对账（不复用
  renderer 分组代码）。
- `tools/stage_raw.py`：Raw staging 设计演练（见下），发布默认拒绝。

## 能力矩阵

状态：native / derived-lossy / unsupported-report / unsupported-reject；
Egern 为 research-native（真机前不去前缀）。矩阵随代码入库
（`CAPABILITY_MATRIX`），变更须附真实解析测试证据。

| matcher / semantics | Mihomo classical（主） | Mihomo domain/ipcidr+.mrs（派生） | sing-box JSON v1+.srs | Egern（research） |
|---|---|---|---|---|
| domain | native `DOMAIN,` | native 裸域名（精确待真机/内核样本复核） | native `domain` | research-native `domain_set` |
| domain_suffix | native `DOMAIN-SUFFIX,` | native `+.` | native `domain_suffix`（无前导点） | research-native `domain_suffix_set` |
| domain_keyword | native `DOMAIN-KEYWORD,` | derived-lossy（classical 补充+登记） | native `domain_keyword` | research-native `domain_keyword_set` |
| domain_regex | native `DOMAIN-REGEX,`（含逗号引号转义，163 唯一值 v1.19.36 全过） | derived-lossy | native `domain_regex`（163 唯一值 compile 全过） | research-native `domain_regex_set`（PCRE2 假设待真机） |
| ip-prefix（注册国家） | native `IP-CIDR/IP-CIDR6,...,no-resolve` | derived-lossy（no-resolve 等价官方未证实，语义差登记） | native `ip_cidr` | research-native `ip_cidr_set`+`ip_cidr6_set` |
| asn metadata | native* `IP-ASN,`（*依赖客户端 ASN mmdb，无库条目数 0） | unsupported-report | unsupported-report（无字段，计数不出文件） | research-native* `asn_set`（值格式待真机） |
| asn-origin-prefix / country-metadata | unsupported-report（excluded 登记） | unsupported-report | unsupported-report | unsupported-report |
| label_attribute/logical/invert、注册国家冒充 geoip | unsupported-reject | unsupported-reject | unsupported-reject | unsupported-reject |

硬规则：不支持的 matcher 不得静默删除；每客户端必生成
`unsupported-report.json`（空亦生成）；产物路径/文件名不得出现
`geoip` 字样（注册国家不得冒充真实 IP 地理位置）；attribution 出现
sing 即隔离被突破、构建失败。

## 产物布局（internal）

```
<output>/internal/
  mihomo/   geosite/<label>[@attrs].yaml（classical 主产物）
            geosite/<label>.domain.yaml + .domain.mrs（派生）
            rir-country/<CC>.yaml + .ipcidr.yaml + .ipcidr.mrs
            network-registration-country/<CC>.*（同构）
            asn-registration.yaml / asn-origin-metadata.yaml（IP-ASN）
  sing-box/ geosite/<label>[@attrs].json + .srs
            rir-country/<CC>.json + .srs（network- 同构；无 ASN 文件）
  egern/    <namespace>.<field>.yaml（阶段 1 口径，字节不变）
  每客户端：INTERNAL_ONLY.txt、snapshot-manifest.json（副本）、
            product-manifest.json、unsupported-report.json、
            ATTRIBUTION.md、attribution.json、licenses/
```

Mihomo classical YAML 与 domain/ipcidr YAML 带 attribution 头注释
（官方 YAML 注释依据 + `-t` 实测）；sing-box JSON/.srs/.mrs/Egern YAML
靠 sidecar。product-manifest 逐文件登记 sha256/size/value_count/
namespace/lossy_derived/attribution 方式，并登记工具版本与二进制
sha256。label 含 `!`、变体含 `@`/`+` 的文件名保留原样，Raw URL
百分号编码待真机/内核 http provider 实测，不得宣称兼容。

## 全量内部产物对账（2027-01-01，build_id 20270101-4e4359531611fc91）

输入记录 1,823,899（geosite canonical 122,085 + ipverse 1,701,814）；
excluded asn-origin-prefix 528,156、country-metadata 491。

| 客户端 | 文件 | 值 | 渲染记录 | unsupported 记录 | 说明 |
|---|---:|---:|---:|---:|---|
| Mihomo | 7,684 | 3,713,975 | 1,295,252 | 0（classical 全渲染） | classical 2,567、domain YAML/.mrs 各 2,066、ipcidr YAML/.mrs 各 491；derived-lossy 登记 1,020 项 |
| sing-box | 5,130 | 2,163,996 | 1,070,591 | 224,661（ASN metadata） | JSON/.srs 各 2,565；ASN 不出文件 |
| Egern | 3,433 | 1,306,659 | 1,295,252 | 0 | 与阶段 1 全量 YAML 逐文件 sha256 一致 |

勾稽：每客户端 输入 = 渲染 + unsupported + excluded（528,647）精确
成立；独立复算（`reconcile_internal_products.py`）逐 namespace×matcher
值集合与三客户端产物精确相等（Mihomo classical/Egern 各核
1,306,659 值，sing-box 核 1,081,998 值 = 总值 − ASN 224,661）。
确定性双跑逐文件 sha256 一致（见 DEVELOPMENT_LOG）。

## 真实解析测试（2027-01-01，本地执行；CI 不覆盖二进制）

工具获取：官方 GitHub release 下载固定版本并记录 sha256——
Mihomo v1.19.36 `mihomo-linux-amd64-v1.19.36.gz`
sha256 `05b3d60c…`，解压二进制 sha256 `63e07c9b…`；
sing-box v1.14.13 `sing-box-1.14.13-linux-amd64.tar.gz`
sha256 `330664c1…`，二进制 sha256 `c6b9612f…`（完整值见
product-manifest 的 tool 字段与 DEVELOPMENT_LOG）。

- Mihomo：`mihomo -t` 最小配置引用 classical/domain-.mrs/ipcidr-.mrs/
  IP-ASN/变体样本通过；external-controller API 条目数核对
  （google classical 1,159、domain.mrs 1,157、CN classical/ipcidr.mrs
  各 7,550、变体 1；**IP-ASN 无 ASN.mmdb 时 ruleCount=0**）；
  全部 163 个唯一 domain_regex（含逗号量词）classical `-t` 通过；
  `RULE-SET,...,no-resolve` 引用行被内核接受（官方未明示，仍登记
  语义差，classical 逐行 no-resolve 为主口径）。
- sing-box：`sing-box check` 引用 local JSON/.srs 样本通过；
  全部 2,565 个 .srs `rule-set decompile` 往返：2,554 个值集合精确
  相等，11 个文件共 163 个 `domain` 值被编译器消除，逐项验证均为
  被同文件 `domain_suffix` 父域覆盖的冗余值，语义等价、无 unexplained
  差异；version=1 头在 v1.14.13 可读（旧客户端可读性未测，不宣称）。
- Egern：无桌面内核，YAML 结构校验仅预检；真机（App 2.22.0）抽查
  未做，状态 research。CI 取不到客户端二进制时只测 YAML/JSON 层，
  不得宣称 CI 覆盖真实解析。

## Raw 分发设计（3.4，只设计不公开）

`tools/stage_raw.py` 本地演练 `internal/raw-staging/`：稳定路径
`<client>/...`、`manifest.json`（build_id、逐文件 sha256/size）、
`checksums.txt`、`versions/<build_id>/`（保留 3 版）、`CURRENT`
回滚指针、`ATTRIBUTION.md`/`licenses/`。发布入口 `publish` 在
INTERNAL_ONLY 标记或 `public_export=false` 存在时**默认拒绝**（测试
覆盖）；internal 产物树与 staging 树分离，禁止直接复制 internal
目录充当发布。承载方式（专用分支/独立仓库/Releases）与公开导出
均待用户单独批准；引用模板 URL 一律 `example.invalid` 占位：

```yaml
# Mihomo（占位，勿用）
rule-providers:
  geosite-google:
    type: http
    behavior: classical
    format: yaml
    url: "https://example.invalid/mihomo/geosite/google.yaml"
    path: ./geosite-google.yaml   # 须在 HomeDir 内或设 SAFE_PATHS
    interval: 86400
rules:
  - RULE-SET,geosite-google,DIRECT
```

```json
// sing-box 1.14 口径（占位，勿用；≤1.13 用 download_detour）
{"route": {"rule_set": [
  {"type": "remote", "tag": "geosite-google", "format": "binary",
   "url": "https://example.invalid/sing-box/geosite/google.srs",
   "update_interval": "1d"}]}}
```

```yaml
# Egern（占位，勿用；research）
rules:
  - rule_set:
      match: "https://example.invalid/egern/geosite/google.domain_suffix_set.yaml"
      policy: DIRECT
      update_interval: 86400
```

## 遗留

- Egern/Mihomo GUI/sing-box App 真机抽查（用户配合）；未做不标 tested。
- Snapshot CI Workflows 403（GitHub App 缺 workflows 写权限）未解决：
  snapshot 构建与二进制真实解析仅本地验证，CI 不覆盖，不得宣称通过。
- asn-origin-prefix 继续 excluded（528,156）待用户确认维持；
  Raw 承载方式待用户决策；公开导出须单独批准。

## Mihomo 混合方案（2027-01-01 用户决策采用，内部实现）

> 用户已决策采用混合方案并纳入阶段 3 Mihomo 内部适配：编译
> geosite.dat（全部批准类别）+ 每服务 MRS/YAML rule-provider
> （Database canonical 生成，Rules Raw 准备）+ 原始文本透明镜像。
> **公开导出仍关闭**，sing review 不入产物；分发承载与 geox-url
> 公开地址随 Raw/公开导出决策。

### 事实核对（官方文档，2027-01-01 查阅，Mihomo 钉版 v1.19.36）

- 原生 `GEOSITE,google,PROXY` 依赖编译好的 **geosite.dat**（protobuf
  GeoSiteList），经 `geox-url.geosite` 下载/更新、置于 HomeDir 加载；
  `geodata-mode` 只切换 GeoIP 的 mmdb/dat，`geodata-loader`
  standard/memconservative，`geo-auto-update` + `geo-update-interval`
  （小时）。来源：https://wiki.metacubex.one/en/config/general/ 、
  https://wiki.metacubex.one/en/config/rules/ （2027-01-01 查阅）。
- `geosite:xxx` 是 DNS `nameserver-policy` 键语法（如
  `"geosite:cn,private": [...]`，官方 DNS 页明示 nameserver-policy
  可用 geosite、优先于 nameserver/fallback），与路由规则
  `GEOSITE,xxx,policy` 是两套语法、同一数据面（geosite.dat 类别）。
  来源：https://wiki.metacubex.one/en/config/dns/ （2027-01-01 查阅）。
- **原始文本列表不能被 mihomo 直接消费**：rule-provider 只接受
  classical/domain/ipcidr 的 yaml/text/mrs 结构化格式，GEOSITE 只接受
  编译 dat。2027-01-01 v1.19.36 实测：把纯文本列表命名为
  geosite.dat 时内核报 `proto: cannot parse invalid wire-format data`、
  **删除该文件并尝试从默认 geox-url 下载第三方 geosite.dat**——
  这是重要风险：dat 损坏/缺失时可能静默换成第三方数据面，故采用
  geosite.dat 时必须同时钉 `geox-url.geosite` 指向自有产物并明确
  `geo-auto-update` 策略，引用说明须写清。

### 混合方案（评估对象）

1. **编译 geosite.dat**：全部批准类别（当前仅 v2fly canonical
   1,572 labels + attribute 变体）编译为一个 dat，用户以
   `GEOSITE,<label>,<policy>` 与 `geosite:<label>`（DNS）原生引用，
   一次下载、内核 succinct matcher 高效匹配。
2. **每服务 MRS/YAML rule-provider**：现有阶段 3 产物（classical 主
   产物 + domain/ipcidr 派生 .mrs），按 label 精细引用、独立更新、
   含 CIDR/ASN 等 dat 无法表达的语义。
3. **原始文本只作透明镜像**：canonical 文本列表仅供审计/复算/镜像，
   不作客户端分发格式，不宣称可被 mihomo 直接消费。

三者同源：全部由 Database canonical 经共享门禁层生成，**不得绕过
Database 合并与许可证门禁**——sing review 数据不入 dat、不入
rule-provider、不入镜像；将来 sing 类别进入 dat 须先经许可证放行 +
mapping 批准 + manifest schema 决策，与 rule-provider 同门禁。

### geosite.dat 编译工具链可行性（2027-01-01 内部探针）

- 工具：v2fly/domain-list-community 官方生成器（MIT），
  `go run ./ --datapath=<custom-data-dir>` 输出 protobuf dat；
  数据格式每 label 一文件，行语法 `domain:`（后缀）/`full:`/
  `keyword:`/`regexp:` + `@attr` 属性、`include:` 展开。
  来源：https://github.com/v2fly/domain-list-community
  （2027-01-01 查阅）。
- 探针（内部、样本）：钉上游 commit
  `a54b319844636541ebe75d7b0d35cf390cd631a6`（与 snapshot manifest
  登记的 v2fly upstream_commit 一致；源码包 sha256 `c0709257…`），
  自有样本 data（google 含 full@cn/keyword/regexp、cn）编译成功，
  geosite.dat 111 字节 sha256 `c9062433…`；mihomo v1.19.36
  `-t` 加载通过，日志 records 核对：`GEOSITE,google` 4 条、
  `GEOSITE,google@cn` 1 条、`geosite:cn` nameserver-policy 1 条。
- 与 canonical 的映射：`domain_suffix→domain:`、`domain→full:`、
  `domain_keyword→keyword:`、`domain_regex→regexp:`、
  `rule_attributes→@attr`（变体不再单独成类，靠属性过滤，与现有
  namespace 变体语义需对账建模）；label 含 `!`（如 geolocation-!cn）
  文件名/类别名可用性、正则方言（RE2）、重复/子集消除、dat
  确定性（protobuf 序列化顺序）均须全量实测后才能定版。
- 局限：dat 无 attribution 注入位（靠 sidecar + manifest 登记
  sha256）；单文件全量更新（无 per-label 增量）；GUI 客户端可能
  自行管理/覆盖 HomeDir 的 geosite.dat；类别名与社区预期
  （cn/gfw/category-*）的口径完全取决于我们的 canonical，
  引用说明必须声明数据来源与版本，不得冒充社区 dat。

### 真实解析测试方法（采用时执行）

1. 钉版：v2fly 生成器 commit + Go 版本 + mihomo v1.19.36，
   工具与 dat 的 sha256 登记入 product-manifest；双跑 dat
   sha256 一致（不一致定位序列化顺序并登记）。
2. 全量编译后 `mihomo -t` 配置逐类引用抽查 + 日志 records 数与
   canonical 逐 label 对账（属性变体单独核）；datdump 工具
   （`cmd/datdump`）反编译回 YAML 与 canonical 值集合独立复算。
3. 样本命中：full/suffix 本身与子域、keyword、regex 逐条、
   `@attr` 过滤、nameserver-policy `geosite:` 分流、
   geox-url 自有地址更新与 geo-auto-update 行为、dat 损坏时
   不得静默换第三方数据（钉 geox-url 后复测）。
4. 与 rule-provider 同 label 匹配结果一致性抽查；真机 GUI
   客户端 dat 管理行为记录。

### 决策与待决策项

决策（2027-01-01 用户确认）：采用混合方案，dat 类别为全部批准
类别、沿用 canonical label 命名，内部模式先行实现并完成真实
解析与对账；公开分发时 dat 与 rule-provider 同批经用户批准。
实现：`tools/geosite_dat.py` 确定性 protobuf 编码器（与 v2fly
官方生成器样本语义一致、mihomo v1.19.36 加载验证），产物
`mihomo/geosite.dat` + `geosite.dat.sha256sum` +
`mirror/geosite-plain.txt`（透明镜像）。geox-url 本地文件验证：
配置 `geox-url.geosite` 指向本地 dat 与 GEOSITE 类别加载见
DEVELOPMENT_LOG 全量记录。

仍待决策：① geoip.dat（默认不做，注册国家不得冒充 GEOIP，
须单独决策）；② 分发承载与 geox-url 公开地址（随 Raw 承载
决策）；③ 更新策略（geo-auto-update 建议引用说明默认开、
间隔 24h）；④ 文本镜像的公开范围（随公开导出决策）。
