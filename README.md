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

- 主通道 GitHub Raw：生成产物位于独立 `dist` 分支（orphan 单提交、每次发布 force-push，main 不承载海量生成文件）；固定版本用 tag `rules-YYYYMMDD` 替换 URL 中的 `dist`。
- 大文件与校验锚点同步 GitHub Release（geosite.dat×3、manifest.json、sha256sums.txt），与 Raw 同源同哈希；不使用 GitHub Pages，不依赖第三方 CDN。
- 分发范围 MIT/CC0/WTFPL（v2fly + ipverse + felixonmars dnsmasq-china-list 独立 `china-list` 类别，用户 2027-01-02 批准；不并入 `cn`/`geolocation-cn`，独立类别 107,645 条 domain_suffix，已随 tag `rules-20270102-r3` 全量分发）：sing review、pending 明细、network-registration-country、asn-origin 前缀集不进分发树；Shadowrocket / Quantumult X 格式未证实，暂不分发；Surge 本次无 DOMAIN-SET（见 dist 内 surge/README.md）。
- `rir-country` 为 RIR 注册国家 CIDR 集，不是 IP 地理位置；不生成 geoip.dat。
- 构建与门禁（`tools/build_dist.py`）全部通过后才发布；任一门禁失败不发布，dist 保持上一版。周更（每周一 UTC 自动发布）+ 手动 dispatch，tag 已存在则失败、不覆盖。
- 不承诺 Raw 无限带宽或绝对可用性。

## 分发入口（2027-01-02 起）

Raw 基础地址：`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/`

| 客户端 | 示例（google / cn） | 说明 |
|---|---|---|
| Mihomo | `mihomo/geosite/classical/google.yaml`、`mihomo/rir-country/ipcidr/cn.mrs`、`mihomo/geosite.dat` | classical/domain/ipcidr 三种 behavior |
| sing-box | `sing-box/geosite/binary/google.srs`、`sing-box/rir-country/binary/cn.srs` | source JSON + binary .srs |
| Egern | `egern/geosite/domain-suffix-set/google.yaml`、`egern/rir-country/ip-cidr-set/cn.yaml` | 按 matcher 拆 set |
| Surge | `surge/geosite/rule-set/google.list`、`surge/rir-country/rule-set/cn.list` | RULE-SET；本次无 DOMAIN-SET |
| Loon | `loon/geosite/google.list`、`loon/rir-country/cn.list` | 远程规则 .list |
| V2Ray / Xray | `v2ray/geosite.dat`、`xray/geosite.dat` | 仅 geosite.dat，`geosite:<label>` 引用 |

- 每客户端快速使用与常用表：dist 内 `<client>/README.md`；全量清单 `<client>/RULESETS.md`。
- 机器可读索引 `catalog/geosite.json`、`catalog/rir-country.json`、`catalog/asn.json` 仅为索引、**不是订阅文件**，请勿作为规则订阅添加；文件哈希见 dist 内 `manifest.json` / `sha256sums.txt`，当前分发摘要见本仓 `dist-manifest.json`。
- 属性变体文件名 `@` -> `-at-`、`!` -> `not-`（如 `google@cn` -> `google-at-cn`、`geolocation-!cn` -> `geolocation-not-cn`）；canonical label 见 catalog。
- 完整示例：`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/google.yaml`

## 当前进度（历史里程碑，当前真值见文末「当前状态」）

- [x] 仓库已创建并核验可写。
- [x] 初始化项目说明、开发规划、客户端矩阵和分发规范。
- [x] P0：上游数据授权与输入契约已核实并以 manifest/能力矩阵门禁固化（review 数据隔离、公开导出关闭）。
- [x] P1：各客户端官方格式与版本要求已逐客户端检阅最新官方文档（阶段 3/4 与 iOS 深化记录）。
- [x] 建立 Attribution manifest Schema、sidecar generator 和合成 CI 测试（Run 52959293437 success，7/7 tests）。
- [x] Database 已完成 GeoSite 全量解析与 mapping 治理：候选 2,035 项中 active 2,005、pending 30，内部合并 snapshot 185,655 条（public_export=false）；Rules 不接收未批准公开数据，合并 snapshot 对公开/客户端产物保持负例拒绝（见文末当前状态）。
- [x] P2（Egern 部分）：internal 适配器已开发并全量对账；公开署名注入待公开阶段。
- [~] P3：已接入 Database 真实 snapshot（internal）；自动构建 CI 与 Raw 目录分发未开启（公开导出须用户批准）。

九客户端 internal 规则文件均已生成并全量对账（本地、不公开）；尚未发布任何订阅地址。

## Egern 状态（2027-01-01 阶段 1 收口）

- [x] 官方 YAML Rule Set 语法和核心字段核验完成；registered-country 不得映射成 Egern geoip_set。
- [x] renderer 语义修复：geosite 按 label 分文件、attribute 变体子集文件、asn 注册/origin 元数据分流、CIDR/country 校验、流式读与原子写；公开门禁不变（public 模式仍要求 public_export_allowed=true 且 license_status=approved）。
- [x] internal 模式 + snapshot 适配层（`tools/build_egern_from_snapshot.py`）：以 Database snapshot manifest 为门禁（public_export=false、来源白名单 v2fly MIT + ipverse CC0、data_file sha256 对账），产物强制落 `internal/egern/` 并带 INTERNAL_ONLY 标记与产物清单，拒绝 dist/public/raw 路径，失败保留上一版。
- [x] 已接真实 Database snapshot 全量生成并对账（本地、不进 Git、不公开）：snapshot build_id `20270101-4e4359531611fc91`，输入记录 1,823,899（geosite canonical 122,085 + ipverse 1,701,814）；3,433 个 YAML（geosite base 1,858、attribute 变体 607、rir-country 470、network-registration-country 496、asn 2），YAML 值合计 1,306,659；excluded asn-origin-prefix 528,156、country-metadata 491；无 geoip_set 文件；两次生成 3,436 个文件（含 INTERNAL_ONLY 与两份 manifest）逐文件 sha256 一致；独立复算（不复用 renderer 分组代码）与产物逐文件值集合精确匹配。geosite 覆盖 1,572 labels，其中 321 个 label 有 attribute 变体（带 attributes 记录 11,418，属性集 9 种）；rir-country 覆盖 238 个国家/地区、network-registration-country 覆盖 253 个，二者语义隔离、互不串扰（独立复算精确匹配；两命名空间前缀值本身有数据重叠属来源事实，不构成串扰）。
- [ ] Egern App 真机导入抽查尚未做；状态仍为 research，不得标记 implemented/tested。
- [ ] 正式 Raw 分发与公开导出未开启，须用户批准；当前无公开订阅地址。

本地测试当时 40 tests OK（阶段 1 PR-6 合并时 39，收口修复 +1）；现 69 tests OK（2027-01-02 iOS 深化 PR #9 合并时）。Rules PR #3（internal 模式+适配层）合并 `c4d7db6`，CI Run 53127518153 success。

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
- [x] asn-origin-prefix 按需生成内部工具已实施（显式 ASN 清单+硬上限 ASN≤256/前缀≤100,000、snapshot public_export=false 绑定、四客户端 asn-origin/as<ASN> 契约、sidecar 溯源与 unsupported 勾稽；见 docs/ASN_ORIGIN_ON_DEMAND.md）。geoip.dat 仍不生成；真机抽查、公开 Raw 分发与公开导出未开启，须用户批准；当前无公开订阅地址。

## 当前状态（2027-01-02，单一事实源）

- **上游实测**：Database mapping active **2,005**、pending **30**，内部合并 snapshot **185,655** 条（public_export=false、sing license_status=review）。本仓库客户端产物仍只消费 approved 基础 snapshot（v2fly+ipverse）；合并 snapshot 未获公开/客户端放行，门禁负例拒绝不变。
- **适配进度**：阶段 3（Mihomo v1.19.36、sing-box v1.14.13、Egern）与阶段 4（Surge、Shadowrocket、Quantumult X、Loon、V2Ray、Xray）内部适配已完成，九客户端全量独立复算对账与确定性双跑通过；iOS 深化（Surge DOMAIN-SET 派生等）已落地。iOS 四客户端与 Egern 未真机抽查，保持 research，不标 tested/native。
- **许可证**：根目录 `LICENSE` 为 MIT（Copyright cn-wanmei），仅覆盖本仓库自有代码与文档，不重新许可由上游数据生成的规则数据；review/restricted 数据不因该文件获得额外权利。
- **分发**：用户已于 2027-01-02 批准 layout v2 + 5 修正并开启全量分发（MIT/CC0 首批；同日追加批准 WTFPL `china-list` 类别并已全量分发，tag `rules-20270102-r3`，china-list 107,645 条/客户端，geosite.dat 4,488,619 字节/1,573 类别/229,739 记录）：`dist` 分支 Raw + tag `rules-YYYYMMDD` + Release 大文件，通道为 `.github/workflows/publish-dist.yml`（dispatch + 周更），门禁失败不发布。Shadowrocket/Quantumult X、network-registration-country、asn-origin、Surge DOMAIN-SET 不分发；sing review 与 pending 明细不进分发树。iOS 四客户端与 Egern 真机抽查仍未做，保持 research，不标 tested/native。
- **测试**：本地 69 tests OK（2027-01-02 PR #9 合并时，CI Run 53166409188 success）。
