# GeoSite-GeoIP-Rules

> 面向多客户端的 GeoSite / GeoIP 规则适配、测试与 GitHub Raw 分发项目。

## 项目职责

Rules 将 Database 的标准化数据转换为不同客户端实际支持的规则格式，执行独立语义校验和产物测试，并通过 GitHub Raw 提供稳定、可直接访问的文件路径。

## 客户端范围

规划范围为 all，分阶段适配：
- Mihomo / Clash Meta 系列
- sing-box
- V2Ray
- Xray
- Surge
- Shadowrocket
- Quantumult X
- Loon
- Egern
- 通用 TXT / JSON / CSV

Egern 为正式支持目标。其规则语法、字段、文件格式和版本兼容性必须以官方文档及真实测试为准，不预设扩展名或语义。

## 分发约束

- 使用 GitHub Raw，不使用 GitHub Release 或 GitHub Pages。
- 提供 main 动态地址和固定 commit SHA 地址。
- 不依赖第三方 CDN。
- 不承诺 Raw 无限带宽或绝对可用性。
- 构建成功并通过测试后才更新正式文件；失败保留最后有效产物。

## 当前进度（2027-01-01）

- [x] 仓库已创建并核验可写。
- [x] 初始化项目说明、开发规划、客户端矩阵和分发规范。
- [ ] P0：核实上游数据授权和输入契约。
- [ ] P1：核实各客户端官方格式与版本要求。
- [x] 建立 Attribution manifest Schema、sidecar generator 和合成 CI 测试（Run 52959293437 success，7/7 tests）。
- [x] Database 已完成 GeoSite 全量解析和首轮 canonical candidate；当前有 2,032 条待审 mapping candidates，尚无批准映射；mapping review queue 已通过全量 CI 验收（2,032 项待审、批准数 0），Database Actions 67 次（49 success / 18 historical failure），Rules 不接收未批准公开数据。
- [x] P2（Egern 部分）：internal 适配器已开发并全量对账；公开署名注入待公开阶段。
- [~] P3：已接入 Database 真实 snapshot（internal）；自动构建 CI 与 Raw 目录分发未开启（公开导出须用户批准）。

当前已生成 internal Egern 客户端规则文件（本地、不公开）；尚未发布任何订阅地址。

## Egern 状态（2027-01-01 阶段 1 收口）

- [x] 官方 YAML Rule Set 语法和核心字段核验完成；registered-country 不得映射成 Egern geoip_set。
- [x] renderer 语义修复：geosite 按 label 分文件、attribute 变体子集文件、asn 注册/origin 元数据分流、CIDR/country 校验、流式读与原子写；公开门禁不变（public 模式仍要求 public_export_allowed=true 且 license_status=approved）。
- [x] internal 模式 + snapshot 适配层（`tools/build_egern_from_snapshot.py`）：以 Database snapshot manifest 为门禁（public_export=false、来源白名单 v2fly MIT + ipverse CC0、data_file sha256 对账），产物强制落 `internal/egern/` 并带 INTERNAL_ONLY 标记与产物清单，拒绝 dist/public/raw 路径，失败保留上一版。
- [x] 已接真实 Database snapshot 全量生成并对账（本地、不进 Git、不公开）：snapshot build_id `20270101-4e4359531611fc91`，输入记录 1,823,899（geosite canonical 122,085 + ipverse 1,701,814）；3,433 个 YAML（geosite base 1,858、attribute 变体 607、rir-country 470、network-registration-country 496、asn 2），YAML 值合计 1,306,659；excluded asn-origin-prefix 528,156、country-metadata 491；无 geoip_set 文件；两次生成 3,436 个文件（含 INTERNAL_ONLY 与两份 manifest）逐文件 sha256 一致；独立复算（不复用 renderer 分组代码）与产物逐文件值集合精确匹配。geosite 覆盖 1,572 labels，其中 321 个 label 有 attribute 变体（带 attributes 记录 11,418，属性集 9 种）；rir-country 覆盖 238 个国家/地区、network-registration-country 覆盖 253 个，二者语义隔离、互不串扰（独立复算精确匹配；两命名空间前缀值本身有数据重叠属来源事实，不构成串扰）。
- [ ] Egern App 真机导入抽查尚未做；状态仍为 research，不得标记 implemented/tested。
- [ ] 正式 Raw 分发与公开导出未开启，须用户批准；当前无公开订阅地址。

本地测试 40 tests OK（阶段 1 PR-6 合并时 39，收口修复 auxiliary manifest 兼容 +1，见 DEVELOPMENT_LOG）。Rules PR #3（internal 模式+适配层）合并 `c4d7db6`，CI Run 53127518153 success。

## 阶段 3 内部适配（2027-01-01）

- [x] 3.0 共享门禁层抽取（`tools/internal_snapshot.py`：snapshot_kind 白名单、能力矩阵、unsupported-report 勾稽、attribution sidecar），Egern 行为不变回归（3,433 YAML 与阶段 1 逐字节一致）。
- [x] 3.1 Mihomo（钉版 v1.19.36）：classical YAML 主产物 + domain/ipcidr YAML/.mrs 派生，全量 7,684 文件/3,713,975 值，`mihomo -t` 真实解析。
- [x] 3.2 sing-box（钉版 v1.14.13）：JSON version=1 + .srs，全量 5,130 文件/2,163,996 值，`sing-box check` + decompile 往返；ASN 224,661 unsupported-report；domain_suffix 不加前导点。
- [x] 3.3 Egern 对齐共享层；官方未记载 *_set 集文件格式，保持 research 不标 native。
- [x] Raw staging 设计演练（发布脚本默认拒绝）；全量独立复算对账、确定性双跑。详见 docs/STAGE3_INTERNAL_ADAPTERS.md。
- [ ] 真机抽查、公开 Raw 分发与公开导出未开启，须用户批准；当前无公开订阅地址。

## 阶段 4 内部适配（2027-01-01）

- [x] Surge/Shadowrocket/Quantumult X/Loon .list 内部适配（官方文档检阅 2027-01-01；research，真机未做不标 tested；domain_regex 378 条 unsupported-report）。
- [x] iOS 深化（2027-01-02 官方文档复核）：Surge DOMAIN-SET 派生产物（2,066 文件/133,067 值，lossy 登记）+ .list 行形态 fail-closed 校验 + Loon 模板按官方示例修正；Shadowrocket/Quantumult X 维持 research。详见 docs/IOS_ADAPTER_DEEPENING.md。
- [x] V2Ray/Xray routing JSON 片段 + geosite.dat 内部适配（钉版 v5.57.2/v26.12.31 配置测试真实解析；ASN unsupported-report；不生成 geoip 命名）。
- [x] 全量内部产物独立复算对账与确定性双跑（九客户端）；详见 docs/STAGE4_INTERNAL_ADAPTERS.md。
- [ ] asn-origin-prefix / geoip.dat 决策待用户（分析见 docs/ASN_GEOIP_DECISION.md，未开启）；真机抽查、公开 Raw 分发与公开导出未开启，须用户批准；当前无公开订阅地址。
