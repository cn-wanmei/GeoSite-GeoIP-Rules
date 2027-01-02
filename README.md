# GeoSite-GeoIP-Rules

> GeoSite / GeoIP 多客户端规则集订阅：把 v2fly、ipverse、felixonmars、DB-IP、Loyalsoldier/geoip 上游数据适配为 Mihomo、sing-box、Egern、Surge、Loon、Quantumult X、Shadowrocket、V2Ray、Xray 可直接订阅的规则文件，经 GitHub Raw（`dist` 分支）周更分发；发布前逐客户端逐条对账（rendered + unsupported = canonical），门禁失败保留上一版。

[![最新分发 tag](https://img.shields.io/github/v/tag/cn-wanmei/GeoSite-GeoIP-Rules?label=dist%20tag)](https://github.com/cn-wanmei/GeoSite-GeoIP-Rules/releases/latest)
[![许可证](https://img.shields.io/badge/license-MIT%20%2F%20CC0%20%2F%20WTFPL%20%2F%20CC%20BY%204.0%20%2F%20CC%20BY--SA%204.0%2BGPL-blue)](#许可证)
[![DB-IP CC BY 4.0](https://img.shields.io/badge/DB--IP-CC%20BY%204.0-green)](https://db-ip.com)
[![GEOIP CC BY-SA/GPL](https://img.shields.io/badge/GEOIP-CC%20BY--SA%204.0%20%2F%20GPL--3.0-green)](https://www.maxmind.com)
[![分发分支](https://img.shields.io/badge/branch-dist-orange)](https://github.com/cn-wanmei/GeoSite-GeoIP-Rules/tree/dist)

**导航**：[三步快速开始](#三步快速开始) · [订阅表](#订阅表catalog-生成) · [一键配置示例](#一键配置示例复制即用) · [校验与回滚](#校验与回滚) · [许可证](#许可证) · [jsDelivr 镜像](#jsdelivr-镜像可选) · [FAQ](#faq) · [当前状态](#当前状态2027-01-02单一事实源) · [开发日志](DEVELOPMENT_LOG.md)

当前分发版本 tag `rules-20270102-r7`（geosite.dat 1,575 类别；含 DB-IP `geoip-country` 1,318,583 条 CC BY 4.0（geoip.dat 正式版代码已合并、只含 DB-IP 国家类别，r7 不含，下次统一分发后与 geosite.dat 并列于 mihomo/v2ray/xray，见 [docs/GEOIP_DAT.md](docs/GEOIP_DAT.md)）、felixonmars `china-list` 107,645 / `google-cn` 112 / `apple-cn` 165 条 WTFPL、Loyalsoldier `geoip-service` google 6,733 / netflix 122 / telegram 12 / twitter 20 条 CC-BY-SA-4.0/GPL-3.0 + MaxMind 署名）；日常订阅用滚动分支 `dist`（周更），固定版本把链接中的 `dist` 换成 tag。Quantumult X 已分发（`quantumultx/`，自 tag `rules-20270102-r4` 起，用户真机验证已通过 2027-01-02，全量矩阵未做不标 tested）；Shadowrocket 已按用户真机格式样本（2027-01-02）代码层全量加入（`shadowrocket/` 同构 `loon/`），下次统一分发进 dist，当前 r7 dist 尚未包含（见下）。

## 三步快速开始

1. **选客户端与类别**：在下方订阅表或 dist 内 `<client>/RULESETS.md` 找类别（如 `google` 走代理、`china-list`/`geolocation-cn` 国内直连、`rir-country/cn` 注册国家、`geoip-country/cn` 地理位置国家、`geoip-service/google` 服务前缀集）。
2. **复制配置片段**：把「一键配置示例」中对应客户端片段合并进你的配置，策略名（`PROXY`/`DIRECT` 等）换成你已有的策略组；或直接把订阅表 Raw URL 填入客户端远程规则集。
3. **设自动更新并校验**：更新间隔建议 1 天；大文件（geosite.dat）用 Release 最新版链接下载并核对 `.sha256sum`（见「校验与回滚」）。

## 订阅表（catalog 生成）

下表由 `tools/generate_readme_table.py` 从 dist `catalog/geosite.json` 生成（条数为该客户端实际渲染数；Surge/Loon/Quantumult X/Shadowrocket 无 domain-regex 形态，差额见各客户端 `meta/unsupported-report.json` 实际正则值清单；Shadowrocket 行待下次统一分发后由生成器从新 catalog 生成，当前 r7 表未含）。全部类别见 dist 内各客户端 `RULESETS.md`；`catalog/*.json` 只是索引、不是订阅文件。

<!-- BEGIN catalog-subscription-table -->
| 客户端 | google | china-list | github | geolocation-cn |
|---|---|---|---|---|
| Mihomo | [google.yaml](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/google.yaml)（1,159 条） | [china-list.yaml](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/china-list.yaml)（107,645 条） | [github.yaml](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/github.yaml)（47 条） | [geolocation-cn.yaml](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/geolocation-cn.yaml)（8,856 条） |
| sing-box | [google.srs](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/google.srs)（1,159 条） | [china-list.srs](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/china-list.srs)（107,645 条） | [github.srs](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/github.srs)（47 条） | [geolocation-cn.srs](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/geolocation-cn.srs)（8,856 条） |
| Egern | [google.yaml](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-regex-set/google.yaml)<br>[google.yaml](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-set/google.yaml)<br>[google.yaml](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/google.yaml)（1,159 条） | [china-list.yaml](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/china-list.yaml)（107,645 条） | [github.yaml](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-regex-set/github.yaml)<br>[github.yaml](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-set/github.yaml)<br>[github.yaml](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/github.yaml)（47 条） | [geolocation-cn.yaml](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-regex-set/geolocation-cn.yaml)<br>[geolocation-cn.yaml](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-set/geolocation-cn.yaml)<br>[geolocation-cn.yaml](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/geolocation-cn.yaml)（8,856 条） |
| Surge | [google.list](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/google.list)（1,157 条） | [china-list.list](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/china-list.list)（107,645 条） | [github.list](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/github.list)（46 条） | [geolocation-cn.list](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/geolocation-cn.list)（8,853 条） |
| Loon | [google.list](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/google.list)（1,157 条） | [china-list.list](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/china-list.list)（107,645 条） | [github.list](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/github.list)（46 条） | [geolocation-cn.list](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/geolocation-cn.list)（8,853 条） |
| Quantumult X | [google.list](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/google.list)（1,157 条） | [china-list.list](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/china-list.list)（107,645 条） | [github.list](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/github.list)（46 条） | [geolocation-cn.list](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/geolocation-cn.list)（8,853 条） |
| V2Ray / Xray | [geosite.dat](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geosite.dat) / [geosite.dat](https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/xray/geosite.dat)（全部 1,575 类别，以 `geosite:<label>` 引用） | 同左 | 同左 | 同左 |
<!-- END catalog-subscription-table -->

注：Egern 同一类别可能有多个 matcher set，只引 suffix 会漏精确/正则条目，完整引用见 dist 内 `egern/README.md`。`rir-country` 为 RIR 注册国家、不是 IP 地理位置；`geoip-country` 为 DB-IP IP 地理位置国家（CC BY 4.0：IP Geolocation by DB-IP — https://db-ip.com），`geoip-service/{cloudflare,cloudfront,facebook,fastly,google,netflix,private,telegram,tor,twitter}` 为 Loyalsoldier/geoip GEOIP 服务前缀集（CC-BY-SA-4.0 / GPL-3.0；GeoIP service prefix sets by Loyalsoldier/geoip (CC-BY-SA-4.0 / GPL-3.0); This product includes GeoLite2 data created by MaxMind, available from https://www.maxmind.com.），三者严格分开，不要混用；geoip-service 仅分发最新版，旧版 30 天内销毁。

## 校验与回滚

- **校验**：dist 内 `sha256sums.txt` 为逐文件哈希、`manifest.json` 为构建清单（build_id 只在此文件）；`geosite.dat` 旁有 `geosite.dat.sha256sum`（下次分发起 `geoip.dat` 同理）。Release 最新版直达：[mihomo-geosite.dat](https://github.com/cn-wanmei/GeoSite-GeoIP-Rules/releases/latest/download/mihomo-geosite.dat)、[v2ray-geosite.dat](https://github.com/cn-wanmei/GeoSite-GeoIP-Rules/releases/latest/download/v2ray-geosite.dat)、[xray-geosite.dat](https://github.com/cn-wanmei/GeoSite-GeoIP-Rules/releases/latest/download/xray-geosite.dat)、[manifest.json](https://github.com/cn-wanmei/GeoSite-GeoIP-Rules/releases/latest/download/manifest.json)、[sha256sums.txt](https://github.com/cn-wanmei/GeoSite-GeoIP-Rules/releases/latest/download/sha256sums.txt)（`.sha256sum` 同理换文件名；旧 tag 的 Release 无 `.sha256sum` 资产时以 `sha256sums.txt` 为准）。
- **回滚（用户侧）**：把订阅 URL 中的 `dist` 换成任一旧 tag（如 `rules-20270102-r5`）即固定旧版；确认新版无问题再切回 `dist`。tag 不覆盖、不自动删除：截至 2027-01-02 共保留 7 个 tag（`rules-20270102` 及 `-r2`…`-r7`）；geoip-service 旧版按 MaxMind 30 天口径在新版发布后 30 天内删除旧 tag，其余无自动清理策略。
- **回滚（维护侧）**：`rollback-dist` 工作流把 `dist` 重置到指定 tag 并冻结周更（`.github/dist-freeze.json`），解冻须显式 dispatch；构建/门禁失败不发布，`dist` 保持上一版。

## 许可证

本仓库自有代码/文档为 MIT（见 `LICENSE`）；规则数据遵循上游并随 dist 分发许可证原文（`licenses/`、`ATTRIBUTION.md`、`attribution.json`）：v2fly/domain-list-community **MIT**、ipverse **CC0-1.0**、felixonmars/dnsmasq-china-list **WTFPL**、DB-IP Country Lite **CC BY 4.0**（署名：IP Geolocation by DB-IP — https://db-ip.com，再分发不得移除）、Loyalsoldier/geoip GEOIP 服务集 **CC-BY-SA-4.0 + GPL-3.0**（双许可文本未划分代码/数据范围、两份全带；署名：GeoIP service prefix sets by Loyalsoldier/geoip (CC-BY-SA-4.0 / GPL-3.0); This product includes GeoLite2 data created by MaxMind, available from https://www.maxmind.com. 再分发须 share-alike、保留署名并承担同等义务，仅最新版、旧版 30 天内销毁）。sing review / pending 数据不进分发树。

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
- 大文件与校验锚点同步 GitHub Release（geosite.dat×3、manifest.json、sha256sums.txt），与 Raw 同源同哈希；不使用 GitHub Pages；jsDelivr 仅为可选镜像（见下「jsDelivr 镜像」），主通道不依赖第三方 CDN。
- 分发范围 MIT/CC0/WTFPL/CC-BY-4.0/CC-BY-SA-4.0+GPL-3.0（v2fly + ipverse + felixonmars dnsmasq-china-list 独立 `china-list` 类别 107,645 条（domain_suffix）+ `google-cn` 112 条 / `apple-cn` 165 条（domain/full 精确匹配，与 MetaCubeX meta-rules-dat 等量；Egern 为 `domain-set/google-cn.yaml`、`domain-set/apple-cn.yaml`，其余客户端同 china-list 路径换名，V2Ray/Xray/Mihomo 以 `geosite:google-cn`/`geosite:apple-cn` 引用 geosite.dat） + DB-IP Country Lite 独立 `geoip-country` 类别 + Loyalsoldier/geoip 独立 `geoip-service/{cloudflare,cloudfront,facebook,fastly,google,netflix,private,telegram,tor,twitter}` 类别（9,039 条），均用户 2027-01-02 批准）：sing review、pending 明细、network-registration-country、asn-origin 前缀集不进分发树；Quantumult X 官方样本证实（2027-01-02）已分发（`quantumultx/` 同构 `loon/`，自 tag `rules-20270102-r4` 起，用户真机验证已通过，全量矩阵未做不标 tested）；Shadowrocket 无官方公开规则语法文档，行形态以用户真机格式样本为准（2027-01-02：DOMAIN/DOMAIN-SUFFIX/DOMAIN-KEYWORD、IP-CIDR/IP-ASN + no-resolve、无 policy 后缀；IP-CIDR6 + no-resolve 为公开社区惯例，证据等级见 docs/SHADOWROCKET_QUANTUMULTX_EVIDENCE_20270102.md §6），代码层已全量加入、下次统一分发进 dist（当前 r7 未包含）；Surge 本次无 DOMAIN-SET（见 dist 内 surge/README.md）。
- `rir-country` 为 RIR 注册国家 CIDR 集，不是 IP 地理位置；`geoip-country` 为 DB-IP IP 地理位置国家 CIDR 集（2027-01 版 664,531 区间 → 1,318,583 条最小 CIDR，251 个国家/地区，CN 15,353 条），与 `rir-country` 严格分开命名/目录/catalog。DB-IP 数据为 CC BY 4.0：IP Geolocation by DB-IP — https://db-ip.com（署名见 dist 内文件头、`catalog/geoip-country.json`、`ATTRIBUTION.md`、`attribution.json`、各 README 与 `manifest.json`，许可证全文 `licenses/dbip-CC-BY-4.0-LICENSE`）。geoip.dat 正式版（只含 DB-IP 国家类别、无 private/lan/服务集）代码已合并，当前 tag r7 不含、下次统一分发后与 geosite.dat 并列于 `mihomo|v2ray|xray/geoip.dat`（约 21.7 MB，超 jsDelivr 20 MB 限额请用 Raw/Release）；V2Ray/Xray 同时保留显式 `geoip-country/<cc>.json` ip 路由片段。
- `geoip-service` 为 Loyalsoldier/geoip GEOIP 服务前缀集（Release `202612310016`：google 6,733、netflix 122、telegram 12、twitter 20），与 `geoip-country`/`rir-country` 严格分开命名/目录/catalog。许可证 CC-BY-SA-4.0 AND GPL-3.0-only（双文本 `licenses/loyalsoldier-CC-BY-SA-4.0-LICENSE` + `licenses/loyalsoldier-GPL-3.0-LICENSE`），署名 GeoIP service prefix sets by Loyalsoldier/geoip (CC-BY-SA-4.0 / GPL-3.0); This product includes GeoLite2 data created by MaxMind, available from https://www.maxmind.com.（见 dist 内文件头、`catalog/geoip-service.json`、`ATTRIBUTION.md`、`attribution.json`、各客户端 README 与 `manifest.json`）。仅分发最新版；旧版停止分发并在 30 天内销毁（含旧 dist tag，下游同等义务）。geoip-service 永不写入 geoip.dat；V2Ray/Xray 以显式 `geoip-service/<svc>.json` ip 路由片段分发。
- 构建与门禁（`tools/build_dist.py`）全部通过后才发布；任一门禁失败不发布，dist 保持上一版。周更（每周一 UTC 自动发布）+ 手动 dispatch，tag 已存在则失败、不覆盖。
- 不承诺 Raw 无限带宽或绝对可用性。

## 分发入口（2027-01-02 起）

Raw 基础地址：`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/`

| 客户端 | 示例（google / cn） | 说明 |
|---|---|---|
| Mihomo | `mihomo/geosite/classical/google.yaml`、`mihomo/rir-country/ipcidr/cn.mrs`、`mihomo/geoip-country/ipcidr/cn.mrs`、`mihomo/geoip-service/ipcidr/google.mrs`、`mihomo/geosite.dat`、`mihomo/geoip.dat`（下次分发起） | classical/domain/ipcidr 三种 behavior；geoip.dat 须 geodata-mode: true + GEOIP,<CC> |
| sing-box | `sing-box/geosite/binary/google.srs`、`sing-box/rir-country/binary/cn.srs`、`sing-box/geoip-country/binary/cn.srs`、`sing-box/geoip-service/binary/google.srs` | source JSON + binary .srs |
| Egern | `egern/geosite/domain-suffix-set/google.yaml`、`egern/rir-country/ip-cidr-set/cn.yaml`、`egern/geoip-country/ip-cidr-set/cn.yaml`、`egern/geoip-service/ip-cidr-set/google.yaml` | 按 matcher 拆 set |
| Surge | `surge/geosite/rule-set/google.list`、`surge/rir-country/rule-set/cn.list`、`surge/geoip-country/rule-set/cn.list`、`surge/geoip-service/rule-set/google.list` | RULE-SET；本次无 DOMAIN-SET |
| Loon | `loon/geosite/google.list`、`loon/rir-country/cn.list`、`loon/geoip-country/cn.list`、`loon/geoip-service/google.list` | 远程规则 .list |
| Quantumult X | `quantumultx/geosite/google.list`、`quantumultx/rir-country/cn.list`、`quantumultx/geoip-country/cn.list`、`quantumultx/geoip-service/google.list` | filter_remote + force-policy（占位 policy 必须覆盖） |
| Shadowrocket | `shadowrocket/geosite/google.list`、`shadowrocket/rir-country/cn.list`、`shadowrocket/geoip-country/cn.list`、`shadowrocket/geoip-service/google.list`、`shadowrocket/asn/asn-registration.list` | RULE-SET 引用（policy 在引用行）；下次统一分发后生效，当前 r7 dist 未包含 |
| V2Ray / Xray | `v2ray/geosite.dat`、`xray/geosite.dat`、`v2ray/geoip.dat`、`xray/geoip.dat`（下次分发起）、`v2ray/geoip-country/cn.json`、`v2ray/geoip-service/google.json` | geosite.dat 以 `geosite:<label>` 引用；geoip.dat 以 `geoip:<cc>` 引用（DB-IP 国家类别）；geoip-country/geoip-service 另有显式 ip 片段 |

- 每客户端快速使用与常用表：dist 内 `<client>/README.md`；全量清单 `<client>/RULESETS.md`。
- 机器可读索引 `catalog/geosite.json`、`catalog/rir-country.json`、`catalog/geoip-country.json`、`catalog/geoip-service.json`、`catalog/asn.json` 仅为索引、**不是订阅文件**，请勿作为规则订阅添加；文件哈希见 dist 内 `manifest.json` / `sha256sums.txt`，当前分发摘要见本仓 `dist-manifest.json`。
- 属性变体文件名 `@` -> `-at-`、`!` -> `not-`（如 `google@cn` -> `google-at-cn`、`geolocation-!cn` -> `geolocation-not-cn`）；canonical label 见 catalog。变体语义：`label@a` 为 label 中属性含 `a` 的全部规则（与 geosite.dat 属性过滤一致，由 v2fly MIT 数据派生；sing 数据不放行），`label@a+b` 为属性集恰为 {a, b} 的既有精确集合变体；派生补齐（新增 100 类别）随下次统一分发生效，当前 tag `rules-20270102-r7` 仍为派生前类别集。
- 完整示例：`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/google.yaml`

## 一键配置示例（复制即用）

以下片段可直接复制到现有配置中合并使用（不是完整订阅/完整配置）。`PROXY` / `Proxy` / `proxy` 与 `DIRECT` / `direct` 是策略名占位符，请替换为你配置中已有的策略组或出站 tag；规则顺序即匹配顺序，请按需调整。示例统一用 `google`（走代理）+ 国内直连集演示；把文件名换成 `<client>/RULESETS.md` 中的任一类别即可订阅其他规则集。当前分发版本 tag `rules-20270102-r7`（build `20270102-654598712ac16bcc`）；`dist` 为滚动最新版，固定版本把 URL 中的 `dist` 换成 tag。

### Mihomo

```yaml
rule-providers:
  google:
    type: http
    behavior: classical
    format: yaml
    url: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/google.yaml"
    path: ./ruleset/google.yaml
    interval: 86400
  china-list:
    type: http
    behavior: classical
    format: yaml
    url: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/china-list.yaml"
    path: ./ruleset/china-list.yaml
    interval: 86400
  rir-cn:
    type: http
    behavior: ipcidr
    format: mrs
    url: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/rir-country/ipcidr/cn.mrs"
    path: ./ruleset/rir-cn.mrs
    interval: 86400
rules:
  - RULE-SET,google,PROXY
  - RULE-SET,china-list,DIRECT
  - RULE-SET,rir-cn,DIRECT,no-resolve
  # 其余规则与 MATCH 放在后面
```

也可以用 `geosite.dat` + `GEOSITE` 规则（二选一，不要与上面的同类别 RULE-SET 重复叠加）：

```yaml
geo-auto-update: true
geo-update-interval: 24
geox-url:
  geosite: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite.dat"
  # geoip.dat（DB-IP 地理位置国家，CC BY 4.0；当前 tag r7 不含，
  # 下次统一分发后可用。只含国家类别、无 private/lan/google）：
  # geoip: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip.dat"
# geodata-mode: true  # GEOIP 改用 geoip.dat（false 为 mmdb）
rules:
  - GEOSITE,google,PROXY
  - GEOSITE,china-list,DIRECT
  - GEOSITE,cn,DIRECT
  # - GEOIP,CN,DIRECT,no-resolve  # 启用 geoip.dat 后
```

### sing-box

合并到现有配置的 `route` 中；`proxy` / `direct` 须是你已定义的 outbound tag（没有 `proxy` 时改成你的代理出站名）：

```json
{
  "route": {
    "rule_set": [
      {
        "type": "remote",
        "tag": "google",
        "format": "binary",
        "url": "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/google.srs",
        "update_interval": "1d"
      },
      {
        "type": "remote",
        "tag": "china-list",
        "format": "binary",
        "url": "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/china-list.srs",
        "update_interval": "1d"
      },
      {
        "type": "remote",
        "tag": "rir-cn",
        "format": "binary",
        "url": "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/rir-country/binary/cn.srs",
        "update_interval": "1d"
      }
    ],
    "rules": [
      { "rule_set": "google", "outbound": "proxy" },
      { "rule_set": "china-list", "outbound": "direct" },
      { "rule_set": "rir-cn", "outbound": "direct" }
    ]
  }
}
```

注：`download_detour` 在 sing-box 1.14 已弃用（1.16 移除），上例不使用它；若规则集必须经代理下载，1.14+ 请按官方文档用 `http_client`，旧版本可用 `"download_detour": "proxy"`。

### Egern

合并到主配置 `rules`（`rule_set` 引用的 match/policy/update_interval 为官方记载字段；集文件内 `*_set` 格式官方未记载、属 research，真机系统矩阵未完成，见 FAQ）：

```yaml
rules:
  - rule_set:
      match: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/google.yaml"
      policy: Proxy
      update_interval: 86400
  - rule_set:
      match: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/china-list.yaml"
      policy: DIRECT
      update_interval: 86400
  - rule_set:
      match: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr-set/cn.yaml"
      policy: DIRECT
      update_interval: 86400
  - rule_set:
      match: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr6-set/cn.yaml"
      policy: DIRECT
      update_interval: 86400
```

注意：Egern 按 matcher 拆文件，同一类别可能同时有 `domain-set`（精确）/ `domain-suffix-set`（后缀）/ `domain-regex-set`（正则）多个文件，只引用 suffix 会漏掉精确/正则条目；完整引用以 dist 内 `egern/README.md` 常用表与 `egern/RULESETS.md` 为准（如 `google` 三个 set 都要引）。

### Surge

```ini
[Rule]
RULE-SET,https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/google.list,Proxy,update-interval=86400
RULE-SET,https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/china-list.list,DIRECT,update-interval=86400
RULE-SET,https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/rir-country/rule-set/cn.list,DIRECT,no-resolve,update-interval=86400
# 其余规则与 FINAL 放在后面
```

### Loon

```ini
[Remote Rule]
https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/google.list,PROXY
https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/china-list.list,DIRECT
https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/rir-country/cn.list,DIRECT
```

### Quantumult X

```ini
[filter_remote]
https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/google.list, tag=google, force-policy=proxy, enabled=true
https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/china-list.list, tag=china-list, force-policy=direct, enabled=true
https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/rir-country/cn.list, tag=rir-cn, force-policy=direct, enabled=true
```

注：文件内 policy 为占位 `proxy`，必须用 `force-policy` 覆盖为你的策略；官方样本无 no-resolve 形态，IP 行不带 no-resolve。用户真机验证已通过（2027-01-02）。

### Shadowrocket（下次统一分发后生效，当前 r7 dist 未包含）

```ini
[Rule]
RULE-SET,https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/shadowrocket/geosite/google.list,PROXY
RULE-SET,https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/shadowrocket/geosite/china-list.list,DIRECT
RULE-SET,https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/shadowrocket/rir-country/cn.list,DIRECT
```

注：文件行内无 policy（`DOMAIN-SUFFIX,<域名>`、`IP-CIDR,<CIDR>,no-resolve`、`IP-CIDR6,<CIDR>,no-resolve`、`IP-ASN,<ASN>,no-resolve`），policy 由 RULE-SET 引用行指定；行形态以用户真机格式样本为准（2027-01-02），IP-CIDR6 为公开社区惯例、待真机抽查。无 domain-regex 形态，差额见 `shadowrocket/meta/unsupported-report.json`。

### V2Ray / Xray

两客户端分发 `geosite.dat`（含全部 1,575 个类别）与 `geoip.dat`（DB-IP 国家类别，当前 tag r7 不含、下次统一分发后可用），无远程自动更新：先下载到核心可读位置，再在 routing 中引用类别。

```bash
# V2Ray（Xray 把路径中的 v2ray 换成 xray，目标目录换成 Xray 的资源目录）
curl -L -o geosite.dat https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geosite.dat
# geoip.dat 下次统一分发后可用（DB-IP 地理位置国家，CC BY 4.0）：
# curl -L -o geoip.dat https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip.dat
# 放到 V2Ray 资源目录（或与可执行文件同目录 / V2RAY_LOCATION_ASSET 指向目录），更新时重新下载覆盖并重启核心
```

```json
{
  "routing": {
    "rules": [
      { "type": "field", "domain": ["geosite:google"], "outboundTag": "proxy" },
      { "type": "field", "domain": ["geosite:china-list", "geosite:cn"], "outboundTag": "direct" }
      // geoip.dat 可用后加：{ "type": "field", "ip": ["geoip:cn"], "outboundTag": "direct" }
    ]
  }
}
```

属性变体用 `geosite:<label>@<attr>`（如 `geosite:google@cn`、`geosite:geolocation-!cn`）。`geoip:<cc>` 读 geoip.dat 的 DB-IP 国家类别（无 private/服务集类别）；`rir-country` 注册国家集不以 geoip 名义提供、永不写入 geoip.dat。

## `dist` 分支说明

本仓库用两个分支分工，订阅链接只指向 `dist` / tag，不要订阅 `main` 下的任何路径：

| 引用 | 内容 | 更新方式 | 用途 |
|---|---|---|---|
| `main` 分支 | 源码、文档、测试、构建门禁 | PR 合并 | 开发与审查；不承载生成产物 |
| `dist` 分支 | 全量生成产物（各客户端规则集、`catalog/`、`licenses/`、`manifest.json`、`sha256sums.txt`） | 发布流水线 orphan 单提交 force-push（周更 + 手动 dispatch） | 日常订阅（滚动最新） |
| tag `rules-YYYYMMDD[-rN]` | 与某次发布 `dist` 内容一致的固定快照 | 发布时打 tag，不覆盖 | 固定版本、排障、回退 |
| GitHub Release（同 tag） | `geosite.dat`×3、`manifest.json`、`sha256sums.txt` 大文件 | 随发布同步 | 大文件下载与校验锚点 |

- `dist` 是机器生成的 orphan 分支：每次发布整体替换为单提交，**请勿向 `dist` 提 PR 或手工改文件**，改动应在 `main` 的生成器/门禁中完成，下次分发生效；`dist` 历史不保留，旧版本靠 tag 回退（tag 不覆盖、不自动删除；截至 2027-01-02 共 6 个）。
- 校验：dist 内 `sha256sums.txt` 为逐文件哈希，`manifest.json` 为构建清单（来源、pin、计数、许可证范围）；本仓 `dist-manifest.json` 是当前分发摘要。内容不一致时以 Raw + `sha256sums.txt` 为准。
- `catalog/*.json` 只是机器可读索引（类别→路径/条数），不是订阅文件；`licenses/` 与 `ATTRIBUTION.md` 随分发保留上游署名与许可证，再分发不得移除。
- 门禁失败不发布：任一构建/对账门禁失败时 `dist` 保持上一版，不会推半成品。

## jsDelivr 镜像（可选）

主通道是 GitHub Raw。Raw 访问不畅时，可把任一 Raw URL 按下表换成 jsDelivr 镜像（路径不变）：

| 通道 | 基础地址 | 说明 |
|---|---|---|
| GitHub Raw（主） | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/` | 滚动最新；固定版把 `dist` 换 tag |
| jsDelivr（镜像） | `https://cdn.jsdelivr.net/gh/cn-wanmei/GeoSite-GeoIP-Rules@dist/` | 同上，`@dist` 可换 `@rules-20270102-r7` 等 tag |
| GitHub Release | `https://github.com/cn-wanmei/GeoSite-GeoIP-Rules/releases/latest` | geosite.dat×3、manifest.json、sha256sums.txt 大文件 |

例：`https://cdn.jsdelivr.net/gh/cn-wanmei/GeoSite-GeoIP-Rules@dist/mihomo/geosite/classical/google.yaml`

- 可达性：2027-01-02 已实测 jsDelivr `@dist` 的 dist README、mihomo `google.yaml`、loon `google.list`、egern `domain-suffix-set/google.yaml` 与 `@rules-20270102-r3` 的 surge `google.list` 均可正常返回当前 build 内容。
- 缓存延迟：jsDelivr 对分支引用（`@dist`）缓存最长约 12 小时，周更发布后镜像可能晚数小时才更新到新版；tag 引用（如 `@rules-20270102-r7`）内容固定、长期缓存，适合固定版本。需要第一时间拿到新版请用 Raw `dist`；镜像内容与 Raw 不一致时以 Raw + `sha256sums.txt` 为准。
- 限额：jsDelivr 默认不服务单文件超过 20 MB 的 GitHub 文件；当前分发单文件均小于此（最大 geosite.dat 约 4.5 MB、manifest.json 约 3.5 MB），但下次分发的 geoip.dat 约 21.7 MB 超限额，请用 Raw 或 Release 下载 geoip.dat。
- jsDelivr 是第三方公共 CDN，本项目不对其可用性、缓存与带宽作承诺；它只是同一公开仓库文件的镜像，不改变许可证与署名要求。

## FAQ

**Q：`dist` 和 tag 用哪个？**
A：日常订阅用 `dist`（滚动最新，周更自动跟随）；需要可复现/排障/回退时用 tag（如 `rules-20270102-r7`）固定版本，确认新版无问题再切回 `dist`。

**Q：多久更新一次？更新失败会怎样？**
A：每周一 UTC 自动构建发布（也可手动 dispatch）。构建门禁任一失败则不发布，`dist` 保持上一版，不会推半成品；客户端侧建议更新间隔 1 天（示例已设）。

**Q：`cn`、`geolocation-cn`、`china-list` 有什么区别？**
A：`cn`（8,887 条）与 `geolocation-cn`（8,856 条）是 v2fly 策展类别；`china-list`（107,645 条）是 felixonmars/dnsmasq-china-list（WTFPL）独立类别，未并入前两者。三者重叠但互不包含，按需选一作国内直连集即可，不要误以为条数多就是包含关系；量级差的对账见 `docs/CN_COUNT_RECONCILIATION_20270102.md`。

**Q：`rir-country/cn` 是 GeoIP 中国 IP 段吗？**
A：不是。它是 RIR 注册国家为 CN 的 CIDR 集（注册口径，不是 IP 地理位置），与地理定位口径的 geoip 段不完全一致，也不把注册国家冒充地理位置。需要 IP 地理位置国家段时用 `geoip-country/cn`（DB-IP Country Lite，CC BY 4.0，CN 15,353 条 CIDR；IP Geolocation by DB-IP — https://db-ip.com），或下次统一分发后的 `geoip.dat` 的 `GEOIP,CN` / `geoip:cn`（同一 DB-IP 数据，只含国家类别、无 private/lan）；两者口径不同、不要混用。

**Q：Shadowrocket / Quantumult X 状态？Surge 为什么没有 DOMAIN-SET？**
A：Quantumult X 已按官方样本分发（`quantumultx/`，force-policy 覆盖占位 policy），用户真机验证已通过（2027-01-02）；Shadowrocket 无官方公开规则语法文档，行形态以用户真机格式样本为准（无 policy 后缀、IP 行 no-resolve，IP-CIDR6 为社区惯例待真机抽查），代码层已全量加入（`shadowrocket/`），下次统一分发进 dist、当前 r7 未包含；Surge 本构建只分发 RULE-SET `.list`，DOMAIN-SET 派生文件未包含（同一文件不得兼作两者）。Egern/Surge/Loon/Shadowrocket 亦未完成真机系统矩阵，保持 research，不标 tested；真机报错请用 Issue 模板反馈（附客户端/版本/链接）。

**Q：文件名里的 `-at-`、`not-` 是什么？**
A：属性变体转义：`@` → `-at-`、`!` → `not-`（如 `google@cn` → `google-at-cn.yaml`、`geolocation-!cn` → `geolocation-not-cn.yaml`）；canonical label 见 dist 内 `catalog/geosite.json`。V2Ray/Xray/Mihomo dat 内仍用原始 `geosite:google@cn` 形式。

**Q：`catalog/*.json` 能当订阅添加吗？**
A：不能。它只是机器可读索引（类别→文件路径/条数），不是任何客户端的规则格式；订阅请用各客户端目录下的规则文件。

**Q：某类别在 Surge/Loon 条数比 Mihomo 少，丢规则了吗？**
A：Surge/Loon 无 domain-regex 形态，425 条 domain_regex 不入集（明细见 dist 内 `<client>/meta/unsupported-report.json`），不是静默丢失；需要正则条目请用 Mihomo classical / sing-box / Egern。

**Q：规则报错/导入失败怎么办？**
A：先确认三件事：① 链接通道（Raw/jsDelivr/tag）与文件路径无误；② 策略名已替换为你配置中存在的名称；③ 客户端版本支持该格式（如 Mihomo .mrs、sing-box .srs 需较新核心）。仍失败请到本仓库 Issues 用「真机报错」或「规则错误」模板提交，附客户端、版本、完整链接、预期与实际、报错原文（注意脱敏，不要贴订阅地址/节点信息）。

**Q：许可证？可以再分发吗？**
A：规则数据遵循上游：v2fly MIT、ipverse CC0-1.0、felixonmars WTFPL、DB-IP Country Lite CC BY 4.0（IP Geolocation by DB-IP — https://db-ip.com）、Loyalsoldier/geoip GEOIP 服务集 CC-BY-SA-4.0 + GPL-3.0（GeoIP service prefix sets by Loyalsoldier/geoip (CC-BY-SA-4.0 / GPL-3.0); This product includes GeoLite2 data created by MaxMind, available from https://www.maxmind.com.），许可证原文随 dist 分发（`licenses/`、`ATTRIBUTION.md`）；本仓库自有代码/文档为 MIT。再分发请保留上游署名与许可证；geoip-service 再分发还须 share-alike 且仅保留最新版、旧版 30 天内销毁。

## 当前进度（历史里程碑，当前真值见文末「当前状态」）

> 本节及随后「Egern 状态 / 阶段 3 / 阶段 4」为 2027-01-01～02 的历史记录，其中「尚未发布订阅 / 分发未开启」等表述已被 2027-01-02 全量分发取代，当前真值只看文末「当前状态」与文首订阅链接。

- [x] 仓库已创建并核验可写。
- [x] 初始化项目说明、开发规划、客户端矩阵和分发规范。
- [x] P0：上游数据授权与输入契约已核实并以 manifest/能力矩阵门禁固化（review 数据隔离、公开导出关闭）。
- [x] P1：各客户端官方格式与版本要求已逐客户端检阅最新官方文档（阶段 3/4 与 iOS 深化记录）。
- [x] 建立 Attribution manifest Schema、sidecar generator 和合成 CI 测试（Run 52959293437 success，7/7 tests）。
- [x] Database 已完成 GeoSite 全量解析与 mapping 治理：候选 2,035 项中 active 2,005、pending 30，内部合并 snapshot 185,655 条（public_export=false）；Rules 不接收未批准公开数据，合并 snapshot 对公开/客户端产物保持负例拒绝（见文末当前状态）。
- [x] P2（Egern 部分）：internal 适配器已开发并全量对账；公开署名注入待公开阶段。
- [~] P3：已接入 Database 真实 snapshot（internal）；自动构建 CI 与 Raw 目录分发未开启（公开导出须用户批准）。

九客户端 internal 规则文件均已生成并全量对账（本地、不公开）；当时尚未发布任何订阅地址（历史记录，现已分发，见文首）。

## Egern 状态（2027-01-01 阶段 1 收口）

- [x] 官方 YAML Rule Set 语法和核心字段核验完成；registered-country 不得映射成 Egern geoip_set。
- [x] renderer 语义修复：geosite 按 label 分文件、attribute 变体子集文件、asn 注册/origin 元数据分流、CIDR/country 校验、流式读与原子写；公开门禁不变（public 模式仍要求 public_export_allowed=true 且 license_status=approved）。
- [x] internal 模式 + snapshot 适配层（`tools/build_egern_from_snapshot.py`）：以 Database snapshot manifest 为门禁（public_export=false、来源白名单 v2fly MIT + ipverse CC0、data_file sha256 对账），产物强制落 `internal/egern/` 并带 INTERNAL_ONLY 标记与产物清单，拒绝 dist/public/raw 路径，失败保留上一版。
- [x] 已接真实 Database snapshot 全量生成并对账（本地、不进 Git、不公开）：snapshot build_id `20270101-4e4359531611fc91`，输入记录 1,823,899（geosite canonical 122,085 + ipverse 1,701,814）；3,433 个 YAML（geosite base 1,858、attribute 变体 607、rir-country 470、network-registration-country 496、asn 2），YAML 值合计 1,306,659；excluded asn-origin-prefix 528,156、country-metadata 491；无 geoip_set 文件；两次生成 3,436 个文件（含 INTERNAL_ONLY 与两份 manifest）逐文件 sha256 一致；独立复算（不复用 renderer 分组代码）与产物逐文件值集合精确匹配。geosite 覆盖 1,572 labels，其中 321 个 label 有 attribute 变体（带 attributes 记录 11,418，属性集 9 种）；rir-country 覆盖 238 个国家/地区、network-registration-country 覆盖 253 个，二者语义隔离、互不串扰（独立复算精确匹配；两命名空间前缀值本身有数据重叠属来源事实，不构成串扰）。
- [ ] Egern App 真机导入抽查尚未做；状态仍为 research，不得标记 implemented/tested。
- [ ] 正式 Raw 分发与公开导出当时未开启（历史记录，现已分发，见文首与文末当前状态）。

本地测试当时 40 tests OK（阶段 1 PR-6 合并时 39，收口修复 +1）；现 69 tests OK（2027-01-02 iOS 深化 PR #9 合并时）。Rules PR #3（internal 模式+适配层）合并 `c4d7db6`，CI Run 53127518153 success。

## 阶段 3 内部适配（2027-01-01）

- [x] 3.0 共享门禁层抽取（`tools/internal_snapshot.py`：snapshot_kind 白名单、能力矩阵、unsupported-report 勾稽、attribution sidecar），Egern 行为不变回归（3,433 YAML 与阶段 1 逐字节一致）。
- [x] 3.1 Mihomo（钉版 v1.19.36）：classical YAML 主产物 + domain/ipcidr YAML/.mrs 派生，全量 7,684 文件/3,713,975 值，`mihomo -t` 真实解析。
- [x] 3.2 sing-box（钉版 v1.14.13）：JSON version=1 + .srs，全量 5,130 文件/2,163,996 值，`sing-box check` + decompile 往返；ASN 224,661 unsupported-report；domain_suffix 不加前导点。
- [x] 3.3 Egern 对齐共享层；官方未记载 *_set 集文件格式，保持 research 不标 native。
- [x] Raw staging 设计演练（发布脚本默认拒绝）；全量独立复算对账、确定性双跑。详见 docs/STAGE3_INTERNAL_ADAPTERS.md。
- [ ] 真机抽查当时未做、公开分发当时未开启（历史记录，现已分发；真机状态见文末当前状态）。

## 阶段 4 内部适配（2027-01-01）

- [x] Surge/Shadowrocket/Quantumult X/Loon .list 内部适配（官方文档检阅 2027-01-01；research，真机未做不标 tested；domain_regex 378 条 unsupported-report）。
- [x] iOS 深化（2027-01-02 官方文档复核）：Surge DOMAIN-SET 派生产物（2,066 文件/133,067 值，lossy 登记）+ .list 行形态 fail-closed 校验 + Loon 模板按官方示例修正；Shadowrocket/Quantumult X 维持 research。详见 docs/IOS_ADAPTER_DEEPENING.md。
- [x] V2Ray/Xray routing JSON 片段 + geosite.dat 内部适配（钉版 v5.57.2/v26.12.31 配置测试真实解析；ASN unsupported-report；不生成 geoip 命名）。
- [x] 全量内部产物独立复算对账与确定性双跑（九客户端）；详见 docs/STAGE4_INTERNAL_ADAPTERS.md。
- [x] asn-origin-prefix 按需生成内部工具已实施（显式 ASN 清单+硬上限 ASN≤256/前缀≤100,000、snapshot public_export=false 绑定、四客户端 asn-origin/as<ASN> 契约、sidecar 溯源与 unsupported 勾稽；见 docs/ASN_ORIGIN_ON_DEMAND.md）。geoip.dat 仍不生成；真机抽查当时未做、公开分发当时未开启（历史记录，现已分发；真机状态见文末当前状态）。

## 当前状态（2027-01-02，单一事实源）

- **上游实测**：Database mapping active **2,005**、pending **30**，内部合并 snapshot **185,655** 条（public_export=false、sing license_status=review）。本仓库客户端产物仍只消费 approved 基础 snapshot（v2fly+ipverse）；合并 snapshot 未获公开/客户端放行，门禁负例拒绝不变。
- **适配进度**：阶段 3（Mihomo v1.19.36、sing-box v1.14.13、Egern）与阶段 4（Surge、Shadowrocket、Quantumult X、Loon、V2Ray、Xray）内部适配已完成，九客户端全量独立复算对账与确定性双跑通过；iOS 深化（Surge DOMAIN-SET 派生等）已落地。Quantumult X 用户真机验证已通过（2027-01-02）、Shadowrocket 用户真机格式样本已记录；其余 iOS 客户端与 Egern 未真机抽查，保持 research，不标 tested/native。
- **许可证**：根目录 `LICENSE` 为 MIT（Copyright cn-wanmei），仅覆盖本仓库自有代码与文档，不重新许可由上游数据生成的规则数据；review/restricted 数据不因该文件获得额外权利。
- **分发**：用户已于 2027-01-02 批准 layout v2 + 5 修正并开启全量分发（MIT/CC0 首批；同日追加批准 WTFPL `china-list` 类别、DB-IP `geoip-country` 与 Loyalsoldier `geoip-service` 并已全量分发，当前 tag `rules-20270102-r7`，china-list 107,645 条/客户端、geoip-service 9,039 条/客户端，geosite.dat 1,575 类别）：`dist` 分支 Raw + tag `rules-YYYYMMDD` + Release 大文件，通道为 `.github/workflows/publish-dist.yml`（dispatch + 周更），门禁失败不发布。Quantumult X 已分发（`quantumultx/`，官方样本证实、用户真机验证已通过）；Shadowrocket 代码层已全量加入（`shadowrocket/`，用户真机格式样本、IP-CIDR6 社区惯例），下次统一分发进 dist、当前 r7 未包含；network-registration-country、asn-origin、Surge DOMAIN-SET 不分发；sing 许可证决策包见 docs/SING_LICENSE_DECISION_PACK_20270102.md（未放行，待用户决策）；sing review 与 pending 明细不进分发树。除 QX 真机通过与 Shadowrocket 格式样本外，iOS 客户端与 Egern 真机系统矩阵仍未做，保持 research，不标 tested/native。一键配置示例/FAQ/jsDelivr 镜像已写入本 README；Claude 审查 B 线修复（canonical 逐条门禁等）已于 r7 分发全量生效（逐条对账/类别集合/dat 解码/上一版比较全过）。
- **测试**：本地 69 tests OK（2027-01-02 PR #9 合并时，CI Run 53166409188 success）。

## 仓库结构与文档索引

| 路径 | 说明 |
|---|---|
| `tools/` | 各客户端生成器、dist 构建与门禁（`build_dist.py` 等） |
| `tests/` | 单元/文档治理守卫测试 |
| `schemas/` | manifest 等数据契约 Schema |
| `docs/` | 设计与规范文档（见下） |
| `docs/archive/` | 历史归档（开发日志旧周期、分支清理清单） |
| `dist-manifest.json` | 当前分发摘要（tag、pin、计数） |
| `DEVELOPMENT_LOG.md` | 开发日志（当前周期 + 归档索引） |
| `DEVELOPMENT_PLAN.md` | 开发规划 |

主要文档：[分发规范](docs/DISTRIBUTION.md) · [客户端兼容矩阵](docs/CLIENT_COMPATIBILITY.md) · [Egern 格式规范](docs/EGERN_FORMAT_SPEC.md) · [iOS 适配深化](docs/IOS_ADAPTER_DEEPENING.md) · [CN 条数对账](docs/CN_COUNT_RECONCILIATION_20270102.md) · [asn-origin 按需生成](docs/ASN_ORIGIN_ON_DEMAND.md) · [阶段 3 内部适配](docs/STAGE3_INTERNAL_ADAPTERS.md) · [阶段 4 内部适配](docs/STAGE4_INTERNAL_ADAPTERS.md)

三仓库分工：[GeoSite-GeoIP-Source](https://github.com/cn-wanmei/GeoSite-GeoIP-Source)（上游采集归档）→ [GeoSite-GeoIP-Database](https://github.com/cn-wanmei/GeoSite-GeoIP-Database)（解析/标准化/合并/审计）→ 本仓库（客户端适配与分发）。
