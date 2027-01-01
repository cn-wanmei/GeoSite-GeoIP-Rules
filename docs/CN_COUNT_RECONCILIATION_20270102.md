# CN 域名/IP 条数对账与全量逐条核对（2027-01-02）

用户质疑 CN 域名与 IP 规则只有几千条。结论先行：**没有真丢失**。
上游展开、canonical、dist 各客户端三层逐条对账精确相等；条数
量级与常见第三方规则集的差异来自口径（数据来源与合并范围），
不是管线丢数据。本次同时对全部客户端、全部类别做了逐条对账，
规则本体零不一致；发现并修复两处元数据计数问题（见 §5）。

## 1. CN 域名：上游 → canonical → dist

上游 v2fly/domain-list-community（固定 commit `a54b3198`，MIT）：

| 类别 | 原始文件 | 直接规则 | include | 展开贡献 | 去重后 |
|---|---|---|---|---|---|
| geolocation-cn | 2,476 行（注释 440） | 1,802 | 160 | 9,348 | **8,856** |
| cn | 4 行 | 0 | 2（tld-cn + geolocation-cn） | 9,396 | **8,887** |
| tld-cn | 56 行 | 48 | 0 | 48 | 48 |

去重后 matcher 分布：geolocation-cn = domain 69 +
domain_suffix 8,784 + domain_regex 3 = 8,856；cn 多 tld-cn 的
31 条新后缀 = 69 + 8,815 + 3 = 8,887。展开贡献与去重后之差
（geolocation-cn 492、cn 509）全部是同一规则被多个 include
路径重复引入的正常去重，provenance 保留全部来源。

canonical（Database snapshot）与上游展开去重集逐条相等
（差集 0）。dist 各客户端：

| 客户端 | geolocation-cn | cn | 说明 |
|---|---|---|---|
| mihomo classical / sing-box / egern 三 set 合计 | 8,856 | 8,887 | 全 matcher |
| mihomo domain 派生 / surge / loon | 8,853 | 8,884 | 无 regex 形态，3 条计入 unsupported-report |
| v2ray / xray geosite.dat | 8,856 | 8,887 | 属性以 @attr 引用 |

属性变体文件（-at-ads 353、-at-ads+telemetry 107、-at-cn 79、
-at-telemetry 14、-at-cn+telemetry 1）是基础集的子集，不是
额外规则；基础集已含全部带属性规则。

## 2. CN IP：上游 → canonical → dist

上游 ipverse/country-ip-blocks（固定 commit `69be18f7`，CC0，
aggregated 导出）：CN IPv4 5,516 + IPv6 2,034 = **7,550** 条
前缀，JSON 与 txt 两格式逐条相等；已是聚合形态，进一步
collapse 合并为 0（无可再合并项）。canonical 逐条相等
（另有 1 条 country-metadata 元数据记录，不渲染）。dist
mihomo classical/ipcidr、sing-box、egern ip-cidr+ip-cidr6、
surge、loon 均为 5,516 + 2,034，逐值相等；v2ray/xray 不
分发 IP 集（RIR 注册国家不冒充地理位置，不生成 geoip.dat）。

条数少是因为前缀大：IPv4 覆盖 342,984,960 个地址（约占
IPv4 空间 8.0%），含 11 条 /10、33 条 /11 等大块；按 /24
展开相当于约 134 万条。IPv6 以 /32 为主（1,898 条）。

## 3. 与第三方量级对比（口径差异）

- **域名**：MetaCubeX/meta-rules-dat 与 Loyalsoldier/
  v2ray-rules-dat 的 `cn` 约 10.8 万条，因为他们把
  felixonmars/dnsmasq-china-list 的 accelerated-domains
  （107,611 条唯一域名）合并进 cn；其构建配置明确写了该
  合并与 min_entries 门槛。本项目首批分发范围是 MIT/CC0
  （v2fly + ipverse），dnsmasq-china-list（WTFPL）已在
  Source 归档但未纳入分发，是否新增 china-list 类别需
  单独决策（见 §6），不擅自改变 geolocation-cn/cn 语义。
  同口径的 geolocation-cn 对比：meta 为 8,780 条（domain
  派生形态），是本项目 8,853 条的真子集，少 73 条系其
  后缀包含剪枝（被父后缀覆盖的条目删除）；本项目保留
  上游原样。
- **IP**：meta geoip cn 为 IPv4 4,102 + IPv6 1,305 =
  5,407 条（MaxMind/运营商口径的地理位置），比本项目
  7,550 条还少；IPv4 覆盖 285,235,455 地址，与本项目
  RIR 注册口径重叠 282,466,303。本项目覆盖更宽（含已
  分配未必定位在中国大陆的注册块），语义在文件名与
  README 中明示为 rir-country，不称 geoip。

## 4. 全量逐条对账（全部客户端 × 全部类别）

独立复算（不 import 渲染器代码）覆盖 geosite 1,572 个
canonical 类别 + 502 个属性变体类别、rir-country 238 国、
asn-registration 126,882：

- 上游展开 vs canonical：1,572 类别全部逐条相等
  （贡献 125,286 → canonical 122,085，差 3,201 为去重）；
  rir 238 国与 ipverse 原始文件逐条相等（250,751 前缀）。
- 每客户端每类别 rendered + unsupported = canonical：
  mihomo classical 511,125/511,125、sing-box
  384,243 + 126,882(ASN unsupported)、egern
  511,125/511,125、surge/loon 510,700 + 425(regex)、
  v2ray/xray geosite.dat 各 122,085（rir/asn 按设计不
  分发，377,633 计 excluded）、mihomo geosite.dat
  122,085、mihomo domain 派生 133,067 + 425(regex)、
  mihomo ipcidr 派生 250,751/250,751。逐值差集为 0，
  无重复值。
- 二进制 .mrs/.srs 共 4,616 文件，manifest 计数与同源
  文本文件逐一相等；文本源已逐条核对。
- 已发布 dist（tag rules-20270102）manifest 每文件
  values 与本地构建逐一相等，上述结论适用于已发布版。
- 11 条 canonical 记录在基础类别文件中折叠为已渲染的
  同值条目（apple 2、category-companies 3、
  category-entertainment 2、geolocation-!cn 3、
  microsoft 1）：同一 matcher+value 带两种属性集，
  基础文件渲染一次，属性变体文件与 geosite.dat 保留
  两种属性，无语义丢失。

## 5. 发现并修复的元数据问题

1. catalog 中 egern client_rule_counts 取单文件 max 而非
   拆分集求和，579 个条目计数偏低（如 cn 记 8,815 而非
   8,887）。修复已在上一 PR 合并，本次重分发生效。
2. unsupported-report 的 domain_regex 按 canonical 记录
   计数（52 类别/378 条），与逐文件口径（68 类别/425
   条，基础与变体文件分别计）不一致，逐类别
   rendered + unsupported 无法勾稽。已改为在
   build_dist 按分发文件逐类别派生，并注明
   derived_scope 条目仅指派生格式、主产物仍无损携带；
   surge/loon README 的 regex 条数同步为 425。

规则文件本体无变化；本次重分发仅 catalog、README、
RULESETS、unsupported-report、manifest 等元数据更新。
同日修订使用 tag `rules-20270102-r2`（旧 tag 不覆盖）。

## 6. 待决策建议（不擅自改语义）

- 是否新增 china-list 类别合并 dnsmasq-china-list
  （WTFPL，107,611 条，与 v2fly cn 并集后缀 110,922、
  剪枝后 108,104）：需许可证放行与类别命名/语义决策，
  且 Database 管线需新增该 source family。
- 是否对 domain_suffix 做包含剪枝（cn 内 2,325 条被父
  后缀覆盖）：语义等价但偏离上游原样，默认不剪。
- 真地理位置 geoip 需新数据源立项，维持不生成
  geoip.dat、不以 RIR 注册冒充地理位置的底线。
