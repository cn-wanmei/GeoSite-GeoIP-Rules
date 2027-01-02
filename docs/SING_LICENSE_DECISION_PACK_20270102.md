# sing 许可证决策包（2027-01-02，只决策不放行）

> 状态（2027-01-02 用户决策 **A+C**，已实施）：**sing 数据不放行**、
> 继续 review 隔离；选项 C 已落地——属性变体由 v2fly MIT 数据派生
> 补齐（新增 100 类别、扩充 101 类别，见
> `docs/ATTRIBUTE_VARIANT_DERIVATION.md`），随下次统一分发生效，
> 本次未发布 dist。下文为决策当时的量化与选项记录，保留备查。
> 本文量化 GPL 范围、
> sing 独有增量价值与风险选项，供用户决策；任何放行须用户单独
> 批准后另行实施（改 allowlist、门禁、ATTRIBUTION、dist 范围）。
> 本文不构成法律意见；许可证结论以官方仓库文本为准，重大放行
> 建议再经独立审查（ChatGPT 节点审查或专业意见）。

## 1. 对象与现状

- 来源：`geosite.sagernet.sing-geosite-stable`
  （SagerNet/sing-geosite @ `7eae2783c9cbb5e1e8fbf69e65f13f8935583ec9`）
  与 `-unstable`（@ `2d2ed8f6def9c5f8b125098806f66ead18343435`），
  各 2,035 个 .srs（2,035 标签含属性变体）。
- 现状三字段解耦：mapping 批准 active 2,005 / pending 30；
  `license_status=review`；`public_export_allowed=false`。
  合并 snapshot（185,655 条）仅内部，dist 只分发
  MIT/CC0/WTFPL（v2fly/ipverse/felixonmars），sing 不进分发树，
  publish-dist 甚至不抓取 sing 树。
- 注意区分：客户端 **sing-box**（分发 .srs 规则集给它用）与数据
  来源 **sing-geosite**（SagerNet 的 geosite 数据）是两回事；
  本决策只关于后者的数据放行。

## 2. GPL 范围核查（2027-01-02）

官方依据：

- https://github.com/SagerNet/sing-geosite （README 许可证声明：
  Copyright 2022 nekohasekai，GPL-3.0-or-later；仓库根 `LICENSE`
  为 GPLv3 全文；GitHub 识别为 Other/NOASSERTION 系声明形式
  所致，不改变文本效力）
- https://github.com/SagerNet/sing-geoip （同为 GPL-3.0-or-later；
  本项目未采集 sing-geoip，仅作同组织口径参照）

核查结论：

1. **生成器与数据同仓同证**：sing-geosite 仓库未把「生成器代码」
   与「生成的 .srs/geosite.db 数据」分开授权，README 的 GPL
   声明覆盖整个仓库产物。把 .srs 解码、转码、合并进本项目
   规则集再分发，按 GPL-3.0-or-later 的通常理解属于再分发
   （含修改版），须履行 GPL 义务（附许可证文本、保留版权声明、
   标注修改、对应源代码/生成方式可得等）。「只是数据不是
   程序」不自动豁免：仓库以 GPL 发布，接收方不能自行改判。
2. **上游数据本身多为 MIT**：sing-geosite 的 geosite 数据源自
   v2fly/domain-list-community（MIT）的 dlc.dat（Arch 打包以
   dlc.dat 为输入重建 sing-geosite 产物可佐证；亦有第三方
   NOTICE 将 sing-geosite 数据按 v2fly MIT 署名）。这意味着
   sing 标签集的**实质内容**与本项目已分发的 v2fly 数据高度
   重叠（§3 量化），但 SagerNet 的选择、属性拆分、编译产物
   仍在其 GPL 声明之下；我们不能因为「源头是 MIT」就把
   SagerNet 产物当 MIT 再分发——要 MIT 口径，应直接用 v2fly
   原始数据（本项目已经这样做）。
3. **与现有 dist 的兼容性**：GPL 数据与 MIT/CC0/WTFPL 数据
   放在同一分发树、同一 catalog/manifest 中，会使整个 dist
   的许可证口径复杂化（聚合 vs 衍生作品的边界需逐项设计：
   独立文件、独立目录、独立许可证文本与署名可降低污染风险，
   但合并类别文件——如把 sing-only 规则并入 v2fly 类别——
   将使该文件成为 GPL 覆盖的修改版）。本项目自有代码 MIT
   不受数据许可证直接影响，但分发包的整体声明必须改写。
4. **未核实项**：SagerNet 是否对数据另有例外授权、unstable
   分支数据来源是否与 stable 完全一致、.srs 中是否混入非
   v2fly 来源（如 Loyalsoldier 等）——放行前须逐项核实，
   不能假设。

## 3. sing 独有增量价值量化（pin 2027-01-02 全量复算）

候选 2,035 个 sing 标签 = 1,572 个基础标签（与 v2fly 基础
标签**一一对应，无 sing 独有基础类别**）+ 463 个属性变体标签
（@cn 157、@ads 135、@telemetry 109、@!cn 62）。所谓「sing
独有约 460 类别」即这 463 个属性变体，并非 460 个新类别。

| 维度 | 数值 | 说明 |
|---|---:|---|
| sing 标签规则总量（逐标签求和） | 129,462 | 基础 119,236 + 属性变体 10,226 |
| 与 v2fly 对应集精确重叠 | 113,377（87.6%） | 已由 v2fly MIT 数据分发 |
| sing-only 规则（逐标签差集求和） | 16,085 | 基础 13,533 + 属性变体 2,552；多为上游版本差/展开差，非新语义 |
| 属性变体 463 中与已分发 v2fly 变体同名 | 363 | v2fly 已分发 502 个属性变体文件 |
| sing-only 属性变体名 | 100（734 条规则） | 如 acfun@ads、baidu@telemetry；全部 disjoint，增量极小 |
| mapping 已批准 | 2,005 | 其 sing 记录在合并时全部去重丢弃（65,901 条），内容已由 v2fly 覆盖 |
| pending | 30 标签 / 63,561 条 sing 记录 | 合并 snapshot 保留的全部 sing 记录；其中 sing-only 仅 7,323 条，其余 56,238 条与已分发 v2fly 类别重复（如 geolocation-!cn、cn、geolocation-cn、category-companies 等大类） |

结论：放行 sing 的**净新增信息**约为 sing-only 16,085 条
（且其中相当部分是两上游 pin 时点差造成的展开差异，随 v2fly
更新自然收敛）+ 100 个小属性变体名（734 条）；代价是引入
GPL 义务与分发口径重构。增量价值**低**，且大部分可通过
「只用 v2fly 数据自行派生属性变体」以 MIT 口径获得（§4 选项 C）。

## 4. 风险选项

### 选项 A：不放行（维持现状，推荐）

- sing 继续 review 隔离、内部合并 snapshot 不公开、dist 维持
  MIT/CC0/WTFPL。mapping 批准与许可证解耦不变。
- 风险：无新增许可证风险；用户得不到 sing-only 16,085 条与
  100 个变体名（价值低，见 §3）。
- 成本：零。后续每次 pin 升级继续复算增量，价值显著变化时
  再议。

### 选项 B：全量放行（GPL-3.0-or-later 合规分发）

- 做法：dist 新增独立 `sing/` 命名空间（或独立分支/Release），
  附 GPLv3 全文、SagerNet 版权与修改标注、生成方式/对应源
  说明；不与 MIT 类别文件合并；catalog/manifest/ATTRIBUTION
  分许可证登记；门禁 allowlist 增加 GPL 条目并与
  MIT/CC0/WTFPL 分区断言。
- 风险：GPL 义务履行不当的合规风险；用户再分发时须遵守 GPL；
  dist 整体口径从「宽松许可证」变为混合许可证，下游集成
  成本上升；unstable 数据来源未核实项须先清零。
- 收益：pending 30 大类 sing 口径与 sing-only 规则可公开；
  但 63,561 条中 56,238 条与现有分发重复，实际新信息有限。

### 选项 C：只放行 MIT 上游可复现部分（推荐的增量路径）

- 做法：不使用 SagerNet 产物；以 v2fly（MIT）canonical 的
  rule_attributes 自行派生缺失的属性变体文件（如 @ads/
  @telemetry 子集），补齐 100 个 sing-only 变体名中可由
  v2fly 属性复现者；sing-only 规则中源于 v2fly 更新的，
  随 pin 升级自然进入。
- 风险：低（全程 MIT）；须逐项验证派生集与 sing 变体的
  语义差并登记，不冒充 sing 数据、不使用 sing 标签体系
  之外的 GPL 表达。
- 收益：以零 GPL 成本获得大部分变体增量；剩余不可复现
  部分（≤734 条量级）放弃。

### 选项 D：只放行 pending 30 / 只放行属性变体（部分 GPL）

- 做法：同 B 的隔离分发，但范围限 pending 30 标签或 463
  属性变体。
- 风险：与 B 同类（GPL 义务不因范围小而消失），且 pending
  30 恰是语义差异最大、未批准 mapping 的部分，公开后易与
  v2fly 同名类别混淆（同名不同集）。
- 收益：比 B 小，复杂度相近。**不推荐**。

## 5. 待用户决策

1. 选 A（维持不放行）/ B（全量 GPL 放行）/ C（MIT 派生补齐）
   / D（部分 GPL）？助手推荐 **A + C**：不放行 sing 数据，
   另立项以 v2fly 属性派生补齐变体增量。
2. 若选 B/D：是否接受 dist 变为混合许可证、独立 `sing/`
   命名空间与 GPL 署名/源代码可得义务？是否先做 unstable
   数据来源核实与独立审查？
3. pending 30 的 mapping 处置（与许可证无关）：维持 pending
   （推荐）或逐项审查，与放行决策分开。

在用户批准前：不改 allowlist、不生成 sing 公开产物、
`license_status=review` 与 `public_export_allowed=false` 不变。
