# geoip.dat 正式版（任务 5，2027-01-02 用户批准）

## 结论与底线

- `geoip.dat` 只含 DB-IP Country Lite 的 **IP 地理位置国家**
  类别（canonical `geoip-country/<CC>`，2027-01 版 251 个
  国家/地区、1,318,583 条最小 CIDR，CN 15,353 条），类别名
  为大写 alpha-2 国家码，`ZZ`（DB-IP 未知/保留）原样保留。
- `rir-country`（RIR 注册国家）与 `geoip-service`
  （Loyalsoldier 服务前缀集）**永不写入** geoip.dat：注册
  国家不得冒充地理位置，服务集保持独立命名空间与显式
  ip 片段。dat 内无 `private`/`lan`/`google` 等非国家类别；
  原配置若引用这些 GEOIP 类别，切换到本 dat 前须改用显式
  CIDR / rule-provider 或保留原来源。
- 分发路径与 `geosite.dat` 并列：`mihomo/geoip.dat`、
  `v2ray/geoip.dat`、`xray/geoip.dat`（三份逐字节一致），
  各带 `geoip.dat.sha256sum`；Release 同步
  `<client>-geoip.dat` 与 `.sha256sum` 资产。无 DB-IP 来源
  的旧 snapshot 不生成 geoip.dat（孤儿文件 fail-closed）。
- 本 PR 合并时**不发布 dist**：当前分发 tag
  `rules-20270102-r7` 不含 geoip.dat，下次统一分发（周更
  或手动 dispatch）起 Raw/Release 才有此文件。geoip.dat
  约 21.7 MB，超过 jsDelivr 单文件 20 MB 限额，镜像通道
  不保证可用，请用 Raw 或 Release。

## 许可证与署名（CC BY 4.0）

DB-IP Country Lite 为 CC BY 4.0，统一署名
`IP Geolocation by DB-IP — https://db-ip.com`。protobuf
二进制无注释位，署名由以下表面承载并由 dist gate 逐项
核验：根 `ATTRIBUTION.md`（geoip.dat 段）与
`attribution.json`（obligation `applies_to` 含三条 dat
路径）、`catalog/geoip-country.json`（note + 每条目
attribution/license/source 且 clients 链接 dat）、根
README 与 mihomo/v2ray/xray README/RULESETS、
`manifest.json` upstream `geoip.dbip.lite`、许可证全文
`licenses/dbip-CC-BY-4.0-LICENSE`。再分发不得移除署名。

## 官方文档检阅（2027-01-02）

| 客户端 | 钉版 | 官方文档 | geoip.dat 写法 |
|---|---|---|---|
| Mihomo | v1.19.36（2026-12-24） | https://wiki.metacubex.one/en/config/general/ ；https://wiki.metacubex.one/en/config/rules/ ；https://wiki.metacubex.one/en/example/conf/ ；https://github.com/MetaCubeX/mihomo/releases | `geodata-mode: true` 使 GEOIP 改用 dat（false 为 mmdb）；`geox-url.geoip` 指向 geoip.dat、`geox-url.geosite` 指向 geosite.dat；规则 `GEOIP,CN,DIRECT,no-resolve` |
| V2Ray | v5.57.2 | https://www.v2fly.org/en_US/config/routing.html ；https://github.com/v2fly/v2ray-core/releases | routing `ip` 字段：`geoip:cn`（小写两字母）、负选 `geoip:!cn`、`ext:geoip.dat:cn` / `ext-ip:geoip.dat:cn` 与 `geoip:cn` 等价；文件放资源目录 |
| Xray | v26.12.31（2026-12-31） | https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/routing.md ；https://github.com/XTLS/Xray-core/releases | routing `ip` 字段：`geoip:cn`、`ext:geoip.dat:cn` 与之等价；文件放资源目录 |

protobuf schema 以 v2fly routercommon `common.proto` 为准
（与 geosite.dat 同族）：

```proto
message GeoIPList { repeated GeoIP entry = 1; }
message GeoIP {
  string country_code = 1;
  repeated CIDR cidr = 2;
  bool inverse_match = 3;
}
message CIDR {
  bytes ip = 1;      // 4 字节 IPv4 / 16 字节 IPv6，网络地址
  uint32 prefix = 2; // CIDR 前缀长度，proto3 省略默认 0
}
```

编码确定性：类别按代码排序，CIDR 按（地址族、网络地址、
前缀长度）排序；主机位非零、非 canonical CIDR、地址族与
matcher 不符、类别码非大写 alpha-2 一律构建失败。解码
严格模式拒绝重复类别/CIDR、`inverse_match`、坏 ip 长度、
越界前缀与主机位非零（`tools/geoip_dat.py`）。

## 对账与门禁

- 内部：`tools/reconcile_internal_products.py` 独立重算
  geoip-country 期望集，逐客户端解码 geoip.dat 全类别
  逐值比对；非 dat 客户端出现 geoip.dat 即失败。
  `tools/internal_snapshot.py` 命名门禁只放行三 dat 客户端
  的顶层 `geoip.dat`(+sidecar)，且须 DB-IP 来源已声明、
  元数据 namespace/format 正确。
- dist：`tools/dist_canonical_gate.py` 解码三份 dat 与
  canonical geoip-country 全类别逐值相等（rendered =
  canonical，unsupported 为 0），三份逐字节一致，路径
  恰为三条；无 DB-IP 时 dat 必须不存在。变异回归
  （改 CIDR、删类别、塞外来类别）见
  `tests/test_geoip_dat.py`，全部拦截。
  `tools/build_dist.py` dbip gate 核验 dat 记录数 =
  catalog 总数、catalog 链接、署名表面与 sidecar。
- 上一版比较：`tools/compare_dist.py` 允许并报告新增
  路径（首个含 geoip.dat 的 dist 相对 r7 新增 6 条），
  但 geoip.dat 三件套不完整即失败；发布后删除任一路径
  仍按删除门禁失败。
- 真实解析：`tools/check_dat_real_parse.py` 以钉版核心
  加载 dat——Mihomo `-t` + external-controller `/rules`
  API 核 GEOIP,CN、V2Ray `v2ray test` 与 Xray
  `xray run -test` 核 `geoip:cn`/`ext:geoip.dat:us`，
  三核心未知类别（XX/xx）负例必须拒绝。validate CI
  跑合成 dat（PR 证据），publish-dist 在发布前对全量
  dist dat 跑同一脚本，失败不发布、保留上一版。
  核心不暴露每类别 CIDR 计数，计数由独立解码打印
  （类别数/总 CIDR/CN 条数）并与 canonical 对账。

## 使用示例（下次统一分发后）

Mihomo（与同类别 RULE-SET 二选一，不要重复叠加）：

```yaml
geodata-mode: true
geo-auto-update: true
geo-update-interval: 24
geox-url:
  geoip: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip.dat"
  geosite: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite.dat"
rules:
  - GEOIP,CN,DIRECT,no-resolve
  - GEOSITE,cn,DIRECT
```

V2Ray / Xray（下载到核心资源目录，无远程自动更新）：

```bash
curl -L -o geoip.dat https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip.dat
curl -L -o geosite.dat https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geosite.dat
```

```json
{"routing": {"rules": [
  {"type": "field", "ip": ["geoip:cn"], "outboundTag": "direct"},
  {"type": "field", "domain": ["geosite:cn"], "outboundTag": "direct"}
]}}
```
