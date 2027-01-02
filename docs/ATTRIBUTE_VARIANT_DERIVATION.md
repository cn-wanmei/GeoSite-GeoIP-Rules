# 属性变体派生补齐（sing A+C，2027-01-02）

用户决策 **A+C**（见 `SING_LICENSE_DECISION_PACK_20270102.md`）：
sing-geosite 数据不放行、继续 review 隔离；属性变体类别由 v2fly
（MIT）canonical 的 `rule_attributes` 派生补齐。本次只合并代码与
门禁，**不发布 dist**（当前仍为 tag `rules-20270102-r7`），等统一
分发时生效。

## 缺口核实（pin 2027-01-02）

sing 463 个单属性变体中，363 个与既有分发变体同名，**100 个不存在**
（734 条规则）：此前变体按属性精确集合命名（`label@ads+telemetry`），
这些标签的单属性规则全部带第二属性，故无 `label@ads` 文件。另有
101 个已有单属性变体少收多属性规则（2,444 个值），与 geosite.dat
属性过滤语义不一致。

## 派生语义

- `label@a` = label 中属性含 `a` 的全部规则（新增/扩充）；
- `label@a+b` = 属性集恰为 {a, b} 的规则（既有精确集合变体保留，
  无文件删除）；
- 基础标签不变。变体类别 502 → **602**（新增 100），geosite 类别
  （含 china-list/google-cn/apple-cn 基础类）2,077 → **2,177**；
  geosite.dat 类别数不变（1,575，属性逐规则编码，
  `GEOSITE,label@a` 原生过滤）。

实现：`tools/internal_snapshot.collect_ir` 派生放置（record_counts
保持单主放置，unsupported 记账恒等式不变；dist 层 unsupported 按
类别文件从 canonical 集重派生，含派生类别），Egern 独立生成器
`generate_egern_rules.classify_all` 与内部对账
`reconcile_internal_products` 同步。全客户端渲染：mihomo
classical/domain（+.mrs 编译源）、sing-box source JSON（+.srs）、
egern *_set、surge/loon/quantumult-x .list、v2ray/xray geosite.dat
属性过滤；Shadowrocket 仍 research 不分发。

## 门禁

`tools/dist_canonical_gate.py` 新增派生证明：从 canonical entries
独立重算全部变体命名空间（单属性=属性子集、精确集合=属性集相等）
并与 grouped canonical 逐值相等；其上既有门禁不变——逐客户端
rendered+unsupported=canonical 逐类别逐值、catalog 类别集合相等、
geosite.dat 全类别解码比对、unsupported 报告实际值断言。变异回归
（`tests/test_attribute_variant_derivation.py`）：派生类别丢规则、
外来规则、整文件缺失均被拦截；既有 8 变异不回归。

Database 侧锚点：`tools/attribute_variant_derivation.py` +
`reports/attribute-variants/summary.json`（只计数/哈希）+
`docs/ATTRIBUTE_VARIANT_DERIVATION.md`。
