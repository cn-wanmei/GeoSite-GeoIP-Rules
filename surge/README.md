# surge 规则集

更新 2027-01-02（build_id 见 ../manifest.json）。来源与许可证见 [`../ATTRIBUTION.md`](../ATTRIBUTION.md)。
全量规则集清单见 [`RULESETS.md`](RULESETS.md)；机器可读索引见 `../catalog/`（索引文件不是订阅）。

## 快速使用

```text
[Rule]
RULE-SET,https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/google.list,Proxy,update-interval=86400
RULE-SET,https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/china-list.list,DIRECT,update-interval=86400
RULE-SET,https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/rir-country/rule-set/cn.list,DIRECT,no-resolve,update-interval=86400
# geoip-country/cn: RULE-SET,https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-country/rule-set/cn.list,DIRECT,no-resolve（DB-IP，CC BY 4.0）
# geoip-service/google: RULE-SET,https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-service/rule-set/google.list,PROXY,no-resolve（Loyalsoldier，CC-BY-SA-4.0/GPL-3.0）
```

## 常用规则集

| 规则集 | 规则数 | Raw URL |
|---|---:|---|
| geosite/google | 1157 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/google.list` |
| geosite/youtube | 194 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/youtube.list` |
| geosite/github | 46 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/github.list` |
| geosite/openai | 29 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/openai.list` |
| geosite/telegram | 22 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/telegram.list` |
| geosite/netflix | 24 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/netflix.list` |
| geosite/category-ads-all | 905 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/category-ads-all.list` |
| geosite/geolocation-cn | 8853 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/geolocation-cn.list` |
| geosite/geolocation-!cn | 26028 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/geolocation-not-cn.list` |
| geosite/china-list | 107645 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/china-list.list` |
| geosite/google-cn | 112 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/google-cn.list` |
| geosite/apple-cn | 165 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geosite/rule-set/apple-cn.list` |
| rir-country/cn | 7549 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/rir-country/rule-set/cn.list` |
| rir-country/us | 41186 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/rir-country/rule-set/us.list` |
| rir-country/jp | 3872 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/rir-country/rule-set/jp.list` |
| rir-country/hk | 4011 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/rir-country/rule-set/hk.list` |
| rir-country/tw | 1060 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/rir-country/rule-set/tw.list` |
| rir-country/sg | 2252 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/rir-country/rule-set/sg.list` |
| geoip-country/cn | 15353 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-country/rule-set/cn.list` |
| geoip-country/us | 268012 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-country/rule-set/us.list` |
| geoip-country/jp | 31168 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-country/rule-set/jp.list` |
| geoip-country/hk | 18824 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-country/rule-set/hk.list` |
| geoip-country/tw | 11104 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-country/rule-set/tw.list` |
| geoip-country/sg | 63600 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-country/rule-set/sg.list` |
| geoip-service/cloudflare | 917 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-service/rule-set/cloudflare.list` |
| geoip-service/cloudfront | 249 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-service/rule-set/cloudfront.list` |
| geoip-service/facebook | 124 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-service/rule-set/facebook.list` |
| geoip-service/fastly | 95 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-service/rule-set/fastly.list` |
| geoip-service/google | 6733 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-service/rule-set/google.list` |
| geoip-service/netflix | 122 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-service/rule-set/netflix.list` |
| geoip-service/private | 28 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-service/rule-set/private.list` |
| geoip-service/telegram | 12 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-service/rule-set/telegram.list` |
| geoip-service/tor | 739 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-service/rule-set/tor.list` |
| geoip-service/twitter | 20 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/geoip-service/rule-set/twitter.list` |
| asn/asn-registration | 126896 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/asn/rule-set/asn-registration.list` |

## 汇总

- 本客户端分发规则文件 2677 个，值合计 1949445（多格式文件重复计数）。
- geosite 类别（含属性变体）2177 个；rir-country 238 个国家/地区；geoip-country 251 个国家/地区；geoip-service 10 个服务集（cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter）。
- `china-list`/`google-cn`/`apple-cn` 为 felixonmars/dnsmasq-china-list（WTFPL）独立类别，更新 2027-01-02，未并入 `cn`/`geolocation-cn` 或 `google`/`apple`；google-cn/apple-cn 为 domain/full 精确匹配（与 MetaCubeX 等量），china-list 为 domain_suffix。
- 属性变体文件名：`@` -> `-at-`，`!` -> `not-`（如 `google@cn` -> `google-at-cn`，
  `geolocation-!cn` -> `geolocation-not-cn`）；canonical label 见 `../catalog/geosite.json`。
  变体语义：`label@a` 为 label 中属性含 `a` 的全部规则（v2fly MIT 数据派生，
  与 geosite.dat 属性过滤一致）；`label@a+b` 为属性集恰为 {a, b} 的精确集合变体。
- `rir-country` 为 RIR 注册国家 CIDR 集，不是 IP 地理位置；`geoip-country` 为 DB-IP
  IP 地理位置国家 CIDR 集（CC BY 4.0，IP Geolocation by DB-IP — https://db-ip.com），与 rir-country 严格分开；
  `geoip-service` 为 Loyalsoldier/geoip GEOIP 服务前缀集（十类，CC-BY-SA-4.0/GPL-3.0，GeoIP service prefix sets by Loyalsoldier/geoip (CC-BY-SA-4.0 / GPL-3.0); This product includes GeoLite2 data created by MaxMind, available from https://www.maxmind.com.），仅分发最新版、旧版 30 天内
  销毁，与 geoip-country/rir-country 严格分开；`asn` 为注册 ASN 汇总表，不是
  per-ASN 前缀集。

## 镜像与更新

- 主通道 Raw：`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/surge/...`（`dist` 为滚动最新，周更发布；固定版本把 `dist` 换成 tag）。
- 可选 jsDelivr 镜像：`https://cdn.jsdelivr.net/gh/cn-wanmei/GeoSite-GeoIP-Rules@dist/surge/...`（路径不变，`@dist` 可换 `@<tag>`）。分支镜像缓存最长约 12 小时，周更后可能延迟；不一致时以 Raw + `../sha256sums.txt` 为准。第三方 CDN 可用性不作承诺。
- 构建失败不发布，`dist` 保持上一版。`../catalog/*.json` 是索引、不是订阅；`cn`/`geolocation-cn` 为 v2fly 类别，`china-list` 为独立类别、互不包含；`rir-country` 是注册国家、不是地理位置；`geoip-country` 是 DB-IP 地理位置国家（CC BY 4.0）；`geoip-service` 是 Loyalsoldier GEOIP 服务集（CC-BY-SA-4.0/GPL-3.0，含 MaxMind 署名）。
- 报错反馈：到仓库 Issues 用「真机报错」/「规则错误」模板，附客户端、版本、完整链接、预期与实际。

## 格式说明

`geosite/rule-set/*.list`、`rir-country/rule-set/*.list`、`geoip-country/rule-set/*.list`（DB-IP 地理位置国家，CC BY 4.0）、`geoip-service/rule-set/*.list`（Loyalsoldier GEOIP 服务集，CC-BY-SA-4.0/GPL-3.0）、`asn/rule-set/asn-registration.list` 为 RULE-SET 文件（逐行规则、无 policy）。Surge 无 DOMAIN-REGEX 类型，domain_regex 值不入集（共 425 条，见 `meta/unsupported-report.json`）。本构建未包含 DOMAIN-SET 派生文件；同一文件不得兼作 RULE-SET 与 DOMAIN-SET。
