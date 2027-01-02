# quantumult-x 规则集

更新 2027-01-02（build_id 见 ../manifest.json）。来源与许可证见 [`../ATTRIBUTION.md`](../ATTRIBUTION.md)。
全量规则集清单见 [`RULESETS.md`](RULESETS.md)；机器可读索引见 `../catalog/`（索引文件不是订阅）。

## 快速使用

```text
[filter_remote]
https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/google.list, tag=google, force-policy=proxy, enabled=true
https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/rir-country/cn.list, tag=rir-cn, force-policy=direct, enabled=true
# geoip-country/cn: https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-country/cn.list, tag=geoip-cn, force-policy=direct（DB-IP，CC BY 4.0）
# geoip-service/google: https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-service/google.list, tag=geoip-google, force-policy=proxy（Loyalsoldier，CC-BY-SA-4.0/GPL-3.0）
```

## 常用规则集

| 规则集 | 规则数 | Raw URL |
|---|---:|---|
| geosite/google | 1157 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/google.list` |
| geosite/youtube | 194 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/youtube.list` |
| geosite/github | 46 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/github.list` |
| geosite/openai | 29 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/openai.list` |
| geosite/telegram | 22 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/telegram.list` |
| geosite/netflix | 24 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/netflix.list` |
| geosite/category-ads-all | 905 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/category-ads-all.list` |
| geosite/geolocation-cn | 8853 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/geolocation-cn.list` |
| geosite/geolocation-!cn | 26028 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/geolocation-not-cn.list` |
| geosite/china-list | 107645 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/china-list.list` |
| geosite/google-cn | 112 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/google-cn.list` |
| geosite/apple-cn | 165 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geosite/apple-cn.list` |
| rir-country/cn | 7549 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/rir-country/cn.list` |
| rir-country/us | 41186 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/rir-country/us.list` |
| rir-country/jp | 3872 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/rir-country/jp.list` |
| rir-country/hk | 4011 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/rir-country/hk.list` |
| rir-country/tw | 1060 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/rir-country/tw.list` |
| rir-country/sg | 2252 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/rir-country/sg.list` |
| geoip-country/cn | 15353 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-country/cn.list` |
| geoip-country/us | 268012 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-country/us.list` |
| geoip-country/jp | 31168 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-country/jp.list` |
| geoip-country/hk | 18824 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-country/hk.list` |
| geoip-country/tw | 11104 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-country/tw.list` |
| geoip-country/sg | 63600 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-country/sg.list` |
| geoip-service/cloudflare | 917 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-service/cloudflare.list` |
| geoip-service/cloudfront | 249 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-service/cloudfront.list` |
| geoip-service/facebook | 124 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-service/facebook.list` |
| geoip-service/fastly | 95 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-service/fastly.list` |
| geoip-service/google | 6733 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-service/google.list` |
| geoip-service/netflix | 122 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-service/netflix.list` |
| geoip-service/private | 28 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-service/private.list` |
| geoip-service/telegram | 12 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-service/telegram.list` |
| geoip-service/tor | 739 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-service/tor.list` |
| geoip-service/twitter | 20 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/geoip-service/twitter.list` |
| asn/asn-registration | 126896 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/asn/asn-registration.list` |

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

- 主通道 Raw：`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/quantumultx/...`（`dist` 为滚动最新，周更发布；固定版本把 `dist` 换成 tag）。
- 可选 jsDelivr 镜像：`https://cdn.jsdelivr.net/gh/cn-wanmei/GeoSite-GeoIP-Rules@dist/quantumultx/...`（路径不变，`@dist` 可换 `@<tag>`）。分支镜像缓存最长约 12 小时，周更后可能延迟；不一致时以 Raw + `../sha256sums.txt` 为准。第三方 CDN 可用性不作承诺。
- 构建失败不发布，`dist` 保持上一版。`../catalog/*.json` 是索引、不是订阅；`cn`/`geolocation-cn` 为 v2fly 类别，`china-list` 为独立类别、互不包含；`rir-country` 是注册国家、不是地理位置；`geoip-country` 是 DB-IP 地理位置国家（CC BY 4.0）；`geoip-service` 是 Loyalsoldier GEOIP 服务集（CC-BY-SA-4.0/GPL-3.0，含 MaxMind 署名）。
- 报错反馈：到仓库 Issues 用「真机报错」/「规则错误」模板，附客户端、版本、完整链接、预期与实际。

## 格式说明

`geosite/*.list`、`rir-country/*.list`、`geoip-country/*.list`（DB-IP 地理位置国家，CC BY 4.0）、`geoip-service/*.list`（Loyalsoldier GEOIP 服务集，CC-BY-SA-4.0/GPL-3.0）、`asn/asn-registration.list` 为 Quantumult X filter 远程资源（官方样本 crossutility/Quantumult-X sample.conf v1.9.0 build 973 / filter.snippet，2027-01-02 复核；App 1.9.1）。行形态 `host-suffix, example.com, proxy`：小写 host/host-suffix/host-keyword/ip-cidr/ip6-cidr/ip-asn，行内 policy 为占位 `proxy`，引用时必须用 `force-policy` 覆盖为你的策略（官方样本：force-policy 存在时文件内 policy 被忽略）。官方样本无 domain-regex 与 no-resolve 形态：domain_regex 值不入集（共 425 条，见 `meta/unsupported-report.json`），IP 行不带 no-resolve，域名流量可能触发解析。用户真机验证已通过（2027-01-02）；全量真机矩阵未做，不标 tested。
