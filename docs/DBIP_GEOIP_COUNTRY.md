# DB-IP geoip-country 类别（任务 4，2027-01-02）

## 语义与底线

- `geoip-country/<cc>` 是 DB-IP Country Lite 的 **IP 地理位置国家**
  CIDR 集（semantics `ip-geolocation-country`），与 `rir-country/<cc>`
  的 RIR **注册**国家严格分开命名、目录与 catalog，互不合并、
  互不冒充。`zz` 为 DB-IP 未知/保留，原样保留不静默删除。
- 任务 5（2027-01-02 用户批准）起生成 `geoip.dat` 正式版：
  只含本类别 DB-IP 国家码，与 `geosite.dat` 并列分发于
  mihomo/v2ray/xray（详见 `docs/GEOIP_DAT.md`）；V2Ray/Xray
  同时保留显式 `geoip-country/<cc>.json` `{"ip": [...]}` 路由
  片段。`geoip_set`/裸 geoip 标签仍被门禁拒绝，`geoip.dat`
  仅三 dat 客户端 + DB-IP 来源声明时放行。当前 tag r7 不含
  geoip.dat，下次统一分发后才有。
- 数据版本：DB-IP Country Lite 2027-01，664,531 区间
  （IPv4 373,805 / IPv6 290,726）→ 最小 CIDR 1,318,583
  （IPv4 612,591 / IPv6 705,992），251 个国家/地区，CN 15,353 条。
  Source 采集与许可证证据、Database 解析见两仓
  `docs/DBIP_COUNTRY_LITE.md`。

## 许可证与署名（CC BY 4.0）

DB-IP Country Lite 为 CC BY 4.0，必须署名。统一署名文本：
`IP Geolocation by DB-IP — https://db-ip.com`。分发树中署名位置：

- 文本规则文件头（Mihomo classical/ipcidr YAML、Egern ip-cidr
  set YAML、Surge/Loon/Quantumult X .list）：`# attribution: ... (CC BY 4.0)`；
- `catalog/geoip-country.json` 每条目 `attribution`/
  `attribution_url`/`license`/`source`；
- 根 `ATTRIBUTION.md`（来源行 + 语义段）与机器可读
  `attribution.json`（obligations）；
- 根 README 与八客户端 README/RULESETS；
- `manifest.json` upstream `geoip.dbip.lite`
  （license/release/attribution_text/attribution_url）；
- 许可证全文 `licenses/dbip-CC-BY-4.0-LICENSE`。
- JSON/binary 格式（sing-box source/.srs、Mihomo .mrs、V2Ray/Xray
  片段、geoip.dat）无注释位，署名由上述
  catalog/ATTRIBUTION/README/manifest 承载，gate 逐项核验。

## 客户端渲染与对账

geoip-country 只有 `ip_cidr4`/`ip_cidr6` matcher。能力矩阵
（`tools/internal_snapshot.py` CAPABILITY_MATRIX
`ip-geolocation-country`）：Mihomo/sing-box/V2Ray/Xray native；
Egern/Surge/Loon/Quantumult X/Shadowrocket research-native
（格式沿用既有 ip_cidr 证据，未真机，不标 tested；Shadowrocket
不分发，Quantumult X 以 `quantumultx/geoip-country/` 分发）；
派生格式（Mihomo ipcidr .mrs、Surge DOMAIN-SET）derived-lossy
登记。`registered-country-as-geoip` 仍为 unsupported-reject。

逐条对账：内部 `tools/reconcile_internal_products.py` 独立重算
geoip-country 期望集并与各客户端产物逐值比对；dist gate
`dbip_gate_checks` 核验每 label 八客户端计数一致
（rendered + unsupported = canonical，geoip 主产物 unsupported
为 0）、catalog 计数和、cn 文件齐全、文件头/ATTRIBUTION/
attribution.json/manifest/README 署名、geoip.dat 三件套齐全
且全类别解码 = canonical；无 DB-IP
来源的旧 snapshot 仍可构建且不得出现 geoip-country/geoip.dat
产物。

## 分发

`publish-dist.yml` 双 pin 升级至含 DB-IP 的 Source/Database main，
sparse checkout 增加 DB-IP 归档树，snapshot 断言 schema 1.2.0
七来源 + china-list 107,645 + geoip-country 1,318,583 + 署名
精确值。分发 tag 与 Raw 回验结果见 DEVELOPMENT_LOG 回填节。
