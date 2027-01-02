# asn-origin-prefix 与 geoip.dat 决策分析（只分析，未开启）

> **更新（2027-01-02 任务 5）**：用户已批准用 DB-IP 真实地理数据生成 geoip.dat 正式版并已实施（只含 geoip-country 国家类别，注册/服务集不入 dat），见 `docs/GEOIP_DAT.md`；本文 geoip.dat 部分为历史决策分析，注册冒充地理位置的底线不变。

> 状态：**决策分析，未实施**（2027-01-01）。`asn-origin-prefix`
> 继续 excluded、`geoip.dat` 不生成；两者开启均须用户单独决策 +
> 独立 PR + 真实解析/真机证据。本文只给选项、量级与推荐，不改
> 任何门禁：公开导出关闭、sing review 隔离、注册国家不得冒充
> 真实 IP 地理位置、明细不入公开树。

## 1. asn-origin-prefix 现状与量级

- 输入：ipverse as-ip-blocks（CC0-1.0）规范化记录中
  `semantics=asn-origin-prefix` 共 **528,156** 条（IPv4 429,419 /
  IPv6 98,737），覆盖 **87,683** 个 ASN；每 ASN 前缀数中位数 2、
  p95 为 16、单前缀 ASN 36,058 个、最大单 ASN 6,645 条
  （2027-01-01 对 snapshot build_id `20270101-4e4359531611fc91`
  独立复算）。
- 现状处置：snapshot manifest `excluded_from_client` 登记
  528,156，全部客户端 renderer 以 unsupported-report 勾稽
  （输入 = 渲染 + excluded + unsupported），数据完整保留在
  snapshot，未删除、未静默丢弃。
- 已有替代呈现：`asn-registration-metadata` +
  `asn-origin-metadata` 共 224,661 条已渲染为各客户端的 ASN
  匹配（Mihomo/Surge/Loon/Quantumult X/Egern 的 `IP-ASN`/`ip-asn`/
  `asn_set`），语义是「目标 IP 所属 ASN ∈ 集合」，数据面在
  客户端 ASN 数据库。sing-box/V2Ray/Xray/Shadowrocket 无（或未
  证实）ASN matcher，登记 unsupported-report。

## 2. asn-origin-prefix 选项

| 选项 | 形态 | 优点 | 代价 / 风险 |
|---|---|---|---|
| A. 维持 excluded（**推荐**） | 不出文件，unsupported-report 勾稽 | 零分发负担；ASN 策略已由 IP-ASN 覆盖；不误导语义 | 用户无法按「某 ASN 的全部前缀」做 IP 层策略（但 IP-ASN 等价且更准，依赖客户端 ASN 库新鲜度） |
| B. 逐 ASN 文件 | 87,683 个文件/客户端 | 精细引用 | 文件数爆炸（Raw 仓库、客户端订阅、更新与回滚都不可行）；中位数仅 2 条前缀，绝大多数文件无实际引用价值 |
| C. Top-N ASN | 只出前缀数/重要性前 N 个 ASN | 文件数可控 | N 与排序标准是产品决策；长尾 ASN 用户被区别对待；仍需逐客户端格式与真机验证 |
| D. 全量 union 单文件 | 528,156 前缀合并一集 | 一文件 | 语义无意义：全部 ASN-origin 前缀的并集约等于全球可路由空间，不能表达任何策略意图；易被误用为「全球 IP 集」 |
| E. 按需生成 | 用户指定 ASN 清单时本地生成 | 精准、无常驻分发 | 需要生成工具入口与参数校验；不属于 Raw 分发产物；公开场景不适用 |
| F. 聚合压缩后逐 ASN | CIDR 聚合（如相邻前缀合并）再出文件 | 体积下降 | 聚合改变前缀边界语义（可能吞入相邻未分配/他人空间），须逐项证明等价覆盖；文件数问题不解决 |

推荐：**A 维持 excluded**；若将来有明确「按 ASN 前缀做 IP 层
策略且客户端无 ASN 数据库」的真实需求，优先 E（按需生成、
内部工具），其次 C（Top-N，须用户定 N 与排序标准）。B/D 不
建议。任何开启都须先由 Database 侧更新 `excluded_from_client`
登记，再改 renderer，禁止 renderer 单方面改口径。

## 3. geoip.dat 现状与语义冲突

- `geoip.dat` 是 V2Ray/Xray 的 GeoIPList protobuf（类别名 =
  `country_code` 字段），客户端以 `geoip:<CC>` 引用，官方语义
  为「该国家/地区的 IP 地址」；Mihomo `GEOIP,<CC>` 同理依赖
  GeoIP mmdb/dat 数据面（官方文档 2027-01-01 查阅，见
  docs/STAGE3_INTERNAL_ADAPTERS.md 与
  docs/STAGE4_INTERNAL_ADAPTERS.md）。
- 本项目现有国家维度数据只有**注册语义**：
  `rir-delegated-country`（250,751 条）与
  `network-registration-country`（697,755 条），是 RIR 分配/
  注册国家，**不是 IP 地理位置**。把它们编译成 `geoip.dat`
  并以 `geoip:CN`/`GEOIP,CN` 呈现，等于把注册国家冒充真实
  地理位置，违反项目底线；产物门禁已硬性拒绝 `geoip` 命名
  （`write_client_outputs` 文件名检查 + 能力矩阵
  `registered-country-as-geoip: unsupported-reject`）。
- 现有替代呈现已覆盖注册国家策略需求：各客户端以
  `rir-country/<CC>`、`network-registration-country/<CC>`
  命名空间显式下发 CIDR 列表（ipcidr/.mrs、ip_cidr、IP-CIDR
  .list、V2Ray/Xray `ip` JSON 片段），语义自明、不冒充。

## 4. geoip.dat 选项

| 选项 | 形态 | 优点 | 代价 / 风险 |
|---|---|---|---|
| A. 不生成（**推荐，维持现状**） | 注册国家只走显式 CIDR 命名空间 | 语义诚实；与底线一致；已有全客户端覆盖 | 用户不能用 `geoip:cn` 一行引用注册集（须引用 CIDR 集，属可接受的显式成本） |
| B. 注册数据编译 geoip.dat | `geoip:<CC>` = 注册国家 | 引用简短 | **违反底线**（注册冒充地理位置）；与社区 geoip.dat 口径冲突、用户必然误解；不建议，无论加多少免责声明 |
| C. 改名 ext 文件 | 如 `rir-country.dat` + `ext-ip:rir-country.dat:rir-cn` 类标签（V2Ray/Xray ext 形式官方有载，标签任意性须实测） | 保留 dat 高效匹配且命名自明 | 仅 V2Ray/Xray 可用（Mihomo GEOIP 数据面不吃任意标签）；标签语义、负选 `!tag`、资源目录加载均须固定版本真实解析；仍须用户决策是否值得为两客户端新增二进制格式 |
| D. 真地理定位数据源 | 引入有明确许可证的 IP 地理位置数据，单独语义/命名/审计后生成 geoip.dat | 语义成立时可用 `geoip:` | 新数据源全流程（采集、许可证、准确率声明、更新、与注册集隔离）；属阶段 4「剩余数据源」独立立项，不与注册集混编 |

推荐：**A 维持不生成**；C 作为唯一可讨论的变体保留（若用户
明确需要 V2Ray/Xray 的 dat 形态注册集，先做 ext 标签真实解析
探针再决策）；B 明确不做；D 须新数据源立项与许可证审查后
另行决策。

## 5. 决策请求（待用户）

1. asn-origin-prefix：维持 A（excluded），或指定 E/C 的具体
   需求与参数？
2. geoip.dat：维持 A（不生成），或授权 C 的 ext 标签探针
   （只探针、不开启分发）？
3. 两项在用户决策前保持现状：excluded 登记不变、geoip 命名
   门禁不变、公开导出关闭。
