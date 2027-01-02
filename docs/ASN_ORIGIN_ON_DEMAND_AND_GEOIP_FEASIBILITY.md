# asn-origin-prefix 按需生成设计 + geoip.dat 可行性深化（内部 only；§2 已实施，geoip.dat 未开启）

> **更新（2027-01-02 任务 5）**：用户已批准用 DB-IP 真实地理数据生成 geoip.dat 正式版并已实施（只含 geoip-country 国家类别，注册/服务集不入 dat），见 `docs/GEOIP_DAT.md`；本文 geoip.dat 部分为历史决策分析，注册冒充地理位置的底线不变。

> 状态：**§2 按需生成已按本设计实施为内部工具**（2027-01-02，见
> `docs/ASN_ORIGIN_ON_DEMAND.md`；硬上限采纳建议初值 ASN ≤ 256、
> 前缀 ≤ 100,000）；§3 geoip.dat 仍未实施、未授权探针。本文不开启任何公开生成、
> 不改 `excluded_from_client` 登记、不改能力矩阵、不生成
> `geoip.dat`、不开启公开导出。实施须用户单独批准 + 独立 PR +
> 固定版本真实解析证据。底线不变：公开导出关闭、sing review
> 隔离、公开树只摘要、RIR 注册国家不得冒充真实 IP 地理位置。
> 前置分析见 `docs/ASN_GEOIP_DECISION.md`（选项 A/E/C 与量级）。

## 1. 官方文档检阅（2027-01-02 复检）

| 客户端 | 钉版（最新稳定） | 官方文档 | 与本设计相关的结论 |
|---|---|---|---|
| Mihomo | v1.19.36（2026-12-24） | https://wiki.metacubex.one/en/config/rules/ ；https://wiki.metacubex.one/en/config/rule-providers/content/ ；https://wiki.metacubex.one/en/config/general/ ；https://github.com/MetaCubeX/mihomo/releases | `IP-ASN,13335` 匹配 IP 的 ASN（数据面为 ASN mmdb，`geox-url.asn`）；`GEOIP,CN` 匹配 IP 的**国家代码**；`geodata-mode: true` 时 GEOIP 数据面切换为 `geox-url.geoip` 的 dat，`false` 用 mmdb；rule-providers `ipcidr` behavior 为逐行 CIDR，`classical` 支持全部规则类型（除 rule-set/sub-rule），含 `IP-CIDR`/`GEOIP` 行 |
| sing-box | v1.14.13 稳定（2026-12-31；v1.15 预览不作基线） | https://sing-box.sagernet.org/configuration/rule-set/headless-rule/ ；https://sing-box.sagernet.org/configuration/rule-set/ ；https://sing-box.sagernet.org/deprecated/ ；https://sing-box.sagernet.org/changelog/ | 无 ASN matcher；GeoIP/Geosite 已废弃并于 1.12.0 移除，官方指引以 rule-set 替代；headless rule `ip_cidr` 匹配目标 IP CIDR，rule-set 支持 `source`（JSON）/`binary`（.srs）格式与 local/remote 引用 |
| V2Ray | v5.57.2（2026-11-30） | https://www.v2fly.org/en_US/config/routing.html ；https://github.com/v2fly/v2ray-core/releases | `ip` 字段支持 CIDR、`geoip:<CC>`（两字母国家/地区代码，官方语义为该国 IP，如 `geoip:cn` = 中国大陆 IP）、`geoip:!cn` 负选、`geoip:private`；外部文件 `ext:file:tag` 与 `ext-ip:file:tag`（含 `!tag` 负选），文件置于资源目录、格式同 `geoip.dat`、tag 必须存在；`ext:geoip.dat:cn` 等价 `geoip:cn` |
| Xray | v26.12.31（2026-12-31） | https://xtls.github.io/en/config/routing.html ；https://github.com/XTLS/Xray-core/releases | `ip` 字段支持 CIDR、`geoip:<CC 或其他类别名>`（随包 `geoip.dat`，lite 版仅 cn/ir/ru）、`geoip:private`；外部文件仅记载 `ext:file:tag` 形式（**未记载 `ext-ip:`**），格式同 `geoip.dat`、tag 必须存在、文件置于资源目录；负选 `!` 记载于 CIDR 与 `geoip:` 形式，`ext:` + `!tag` 组合**未记载，须探针** |

注：sing-box 官方站页面为 JS 渲染，2027-01-02 以官方站索引文本
核对 headless-rule/deprecated 结论，与 2027-01-01 阶段 3 检阅
一致；实施时须以固定版本二进制 `check`/compile 实测为准，
不以文档转述代替真实解析。

## 2. asn-origin-prefix 按需生成设计（选项 E 深化）

### 2.1 定位与非目标

- 定位：**内部按需工具**。用户/维护者显式给出 ASN 清单时，
  从内部 snapshot 的 `asn-origin-prefix` 记录（528,156 条 /
  87,683 ASN，ipverse CC0-1.0）生成指定 ASN 的前缀集文件，
  供无 ASN 数据库的客户端（sing-box/V2Ray/Xray）或需 IP 层
  策略的场景内部使用。
- 非目标：不进 Raw 分发、不预生成全量逐 ASN 文件（87,683
  文件/客户端不可行）、不生成全量 union（语义无意义）、
  不替代已有 `IP-ASN` 呈现（224,661 条 metadata 已覆盖
  Mihomo 等客户端，数据面在客户端 ASN 库）、不改 snapshot
  的 excluded 登记（按需产物是 snapshot 的派生视图，
  不是新分发口径）。

### 2.2 输入契约

- ASN 清单：显式参数（文件或命令行），每行一个十进制 ASN
  （0–4294967295，拒私有/保留段须显式标注而非静默过滤）；
  去重、排序；空清单、含非数字、超上限一律 fail-closed。
- 上限（防误用为全量导出）：单次 ASN 数与前缀总数设硬上限
  （建议初值 ASN ≤ 256、前缀 ≤ 100,000，超限拒绝并提示
  分批或走 Top-N 决策）；上限是产品参数，实施 PR 须经
  用户确认后写入配置，不得在工具内写死后悄悄放宽。
- snapshot 绑定：必须显式指定内部 snapshot 路径，校验
  manifest `public_export=false`、build_id 与数据文件哈希；
  校验失败拒绝生成（不回退到其他 snapshot）。
- 客户端选择：显式枚举（mihomo / sing-box / v2ray / xray），
  无默认全客户端，避免一次生成四份无人使用的产物。

### 2.3 输出契约（逐客户端，语义自明命名）

命名空间统一 `asn-origin/`，文件名含 ASN 与语义，
**禁止** `geoip` 字样、禁止国家代码命名：

| 客户端 | 形态 | 引用方式（官方形式） |
|---|---|---|
| Mihomo | `asn-origin/as<ASN>.yaml`（`ipcidr` behavior payload，逐行 CIDR）+ 可选 `.mrs` 派生 | `rule-providers`（type: file, behavior: ipcidr）+ `RULE-SET,asn-origin-as<ASN>,<policy>`；或 classical 行 `IP-CIDR,<cidr>`。已有 ASN mmdb 时优先 `IP-ASN,<ASN>`，按需文件仅作无 mmdb 场景 |
| sing-box | `asn-origin/as<ASN>.json`（source rule-set，`ip_cidr` 数组）+ 可选 `.srs`（binary，固定版本 compile） | route rule `rule_set: ["asn-origin-as<ASN>"]`；无 ASN matcher，此为唯一 IP 层形态 |
| V2Ray | routing JSON 片段 `asn-origin/as<ASN>.json`（`ip` 数组逐条 CIDR） | 直接并入 `routing.rules[].ip`；dat 形态见 §3.3 探针，未探针前不生成 |
| Xray | 同 V2Ray JSON 片段 | 同上；注意 Xray 无 `ext-ip:` 记载，片段形态两核通用 |

- 每 ASN 一文件（清单内），多 ASN 合并单文件须显式
  `--merge` 且文件名列明全部 ASN 或清单哈希，禁止
  无标识的 union 文件。
- IPv4/IPv6 同文件混排按地址族分组排序；不做 CIDR
  聚合压缩（聚合可能吞入相邻未分配/他人空间）；若将来
  需要聚合，须逐项证明覆盖集合等价并单独批准，默认关。
- 确定性：同 snapshot + 同清单 + 同参数 → 逐字节一致
  （排序、换行、JSON 键序固定）；生成两次哈希比对纳入测试。

### 2.4 溯源与门禁

- sidecar manifest（与产物同目录）：snapshot build_id、
  manifest SHA256、ASN 清单 SHA256、逐文件前缀计数与
  SHA256、工具版本、生成时间、来源与许可证
  （ipverse as-ip-blocks，CC0-1.0）、语义声明
  「ASN-origin 前缀集，非地理位置、非注册国家」。
- 内部 only 硬门禁：输出目录必须位于内部存储路径；
  工具拒绝写入公开仓库工作树、Raw staging 目录与
  `public_export=true` 的 snapshot；产物文件头注释
  （格式允许时）标注 internal-only 与语义声明。
- 勾稽：生成前缀数 = snapshot 中该 ASN 的
  `asn-origin-prefix` 记录数，逐 ASN 精确相等；
  snapshot 中不存在的 ASN 显式报告为 0 条并拒绝
  （不生成空文件冒充成功），除非显式 `--allow-empty`。
- 失败保留：生成失败不覆盖既有产物（临时目录 + 原子
  rename，沿用现有 renderer 模式）。

### 2.5 实施前置与验收（批准后）

1. Database 侧确认 excluded 登记口径不变、按需派生
   不回写 snapshot（或如需登记，先改登记再改工具）。
2. 固定版本真实解析：Mihomo v1.19.36 `-t` + RULE-SET
   加载计数；sing-box v1.14.13 `check` + .srs compile/
   decompile 往返；V2Ray v5.57.2 / Xray v26.12.31
   配置测试加载片段 + 未知 ASN/空集负例拒绝。
3. 单元测试：清单校验、上限、勾稽、确定性双跑、
   门禁负例（公开路径/public snapshot 拒绝）。
4. 工期估计：工具 + 四客户端形态 + 测试约 2–3 天；
   dat 形态（§3.3）不在此估计内。

## 3. geoip.dat 可行性深化

### 3.1 语义结论（不变）

`geoip.dat` 的类别名即 `country_code`，四客户端官方语义
一致指向「IP 所属国家/地区」：Mihomo `GEOIP,CN` 匹配
IP 国家代码（dat/mmdb 数据面二选一）；V2Ray `geoip:cn`
官方释义为中国大陆 IP；Xray `geoip:` 后接两字母国家
代码或其他类别名；sing-box 已移除 GeoIP、官方以
rule-set 替代。本项目国家维度数据只有注册语义
（`rir-delegated-country` 250,751 条 +
`network-registration-country` 697,755 条），编译为
`geoip.dat` 以 `geoip:CN`/`GEOIP,CN` 呈现即注册冒充
地理位置，**明确不做**（选项 B 否决不变），现有
`registered-country-as-geoip: unsupported-reject` 门禁
与文件名检查保持。

### 3.2 已有替代（现状足够）

注册国家策略已由显式 CIDR 命名空间全客户端覆盖
（`rir-country/<CC>`、`network-registration-country/<CC>`：
Mihomo ipcidr/.mrs、sing-box ip_cidr/.srs、iOS IP-CIDR
.list、V2Ray/Xray `ip` JSON 片段），语义自明。geoip.dat
唯一增量是「一行引用 + dat 高效匹配」，不带来新语义
能力；是否值得为此新增二进制格式，是产品取舍而非
技术缺口。

### 3.3 唯一可讨论变体：改名 ext 文件（选项 C）探针设计

形态：`rir-registered-country.dat`（GeoIPList protobuf，
类别名自明如 `rir-cn`、`netreg-cn`，**不含裸国家代码
类别**），引用 `ext:rir-registered-country.dat:rir-cn`
（V2Ray 另有 `ext-ip:` 形式）。可行性未知点与探针
（只探针、不开启分发，须用户授权后执行）：

| 未知点 | 探针方法（固定版本） | 通过标准 |
|---|---|---|
| 任意标签类别名（非两字母代码）是否被接受 | V2Ray v5.57.2 / Xray v26.12.31 最小配置引用 `ext:...:rir-cn`，配置测试 + 本地 SOCKS 命中日志 | 加载成功且命中/未命中与 CIDR 片段形态逐项一致 |
| 负选 `!tag` 与 ext 组合 | V2Ray `ext:file:!rir-cn`（官方有载）；Xray `!ext:...`/`ext:file:!tag`（官方未载）分别实测 | 语义与预期一致；Xray 不支持则能力矩阵如实标注，不模拟 |
| 资源目录加载与缺失行为 | 文件置于/移出资源目录，观察启动失败方式 | 缺失时 fail-closed 报错，不静默当空集 |
| Mihomo 能否借 dat 形态 | `geodata-mode: true` + `geox-url.geoip` 指向改名 dat，试 `GEOIP,rir-cn` | 官方语义为国家代码，预期不支持/语义误导；无论结果如何，**不**以 GEOIP 呈现注册集，此项仅为记录边界 |
| sing-box | 无 geoip 数据面（1.12 已移除） | 不适用，维持 ip_cidr rule-set，不探针 |
| 体积/内存量级 | 两注册集全量编译后记录 dat 字节数与加载内存（对照现有 JSON 片段） | 仅记录量级供决策，不设通过线 |

探针产物只存内部、探针后删除或归档内部，不进公开树；
探针通过也只证明「能加载」，是否生成/分发仍须用户
单独决策（且公开导出仍关闭）。

### 3.4 真地理定位（选项 D）立项条件

若将来需要真正的 `geoip:` 语义，须引入有明确许可证
的 IP 地理位置数据源并独立立项：采集与更新、许可证
审查（再分发/署名/删除义务）、准确率与覆盖声明、
与注册集的语义隔离（独立命名空间、禁止混编同一
dat 的同名类别）、客户端形态（Mihomo mmdb/dat、
V2Ray/Xray geoip.dat、sing-box rule-set）逐项真实
解析。在此之前，任何 `geoip` 命名产物继续被门禁拒绝。

## 4. 决策请求（待用户）

1. asn-origin 按需生成：**已批准并实施**（内部工具，上限采纳
   建议初值；excluded 登记不变，见 `docs/ASN_ORIGIN_ON_DEMAND.md`）。
2. geoip.dat：维持不生成，或授权 §3.3 ext 改名标签
   探针（只探针、不分发）？
3. 真地理定位数据源是否立项评估（选项 D），或明确
   不做、注册集显式 CIDR 为长期形态？
4. 决策前现状不变：excluded 登记、geoip 命名门禁、
   公开导出关闭、sing review 隔离。
