# sing-box 规则集

更新 2027-01-02（build_id 见 ../manifest.json）。来源与许可证见 [`../ATTRIBUTION.md`](../ATTRIBUTION.md)。
全量规则集清单见 [`RULESETS.md`](RULESETS.md)；机器可读索引见 `../catalog/`（索引文件不是订阅）。

## 快速使用

```text
{"route": {"rule_set": [
  {"type": "remote", "tag": "google", "format": "binary", "update_interval": "1d",
   "url": "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/google.srs"},
  {"type": "remote", "tag": "china-list", "format": "binary", "update_interval": "1d",
   "url": "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/china-list.srs"},
  {"type": "remote", "tag": "rir-cn", "format": "binary", "update_interval": "1d",
   "url": "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/rir-country/binary/cn.srs"}
], "rules": [
  {"rule_set": "google", "outbound": "proxy"},
  {"rule_set": "china-list", "outbound": "direct"},
  {"rule_set": "rir-cn", "outbound": "direct"}]}}
# geoip-country/cn: sing-box/geoip-country/binary/cn.srs（DB-IP，CC BY 4.0）
# geoip-service/google: sing-box/geoip-service/binary/google.srs（Loyalsoldier，CC-BY-SA-4.0/GPL-3.0）
```

## 常用规则集

| 规则集 | 规则数 | Raw URL |
|---|---:|---|
| geosite/google | 1159 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/google.srs` |
| geosite/youtube | 194 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/youtube.srs` |
| geosite/github | 47 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/github.srs` |
| geosite/openai | 30 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/openai.srs` |
| geosite/telegram | 22 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/telegram.srs` |
| geosite/netflix | 28 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/netflix.srs` |
| geosite/category-ads-all | 906 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/category-ads-all.srs` |
| geosite/geolocation-cn | 8856 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/geolocation-cn.srs` |
| geosite/geolocation-!cn | 26186 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/geolocation-not-cn.srs` |
| geosite/china-list | 107645 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/china-list.srs` |
| geosite/google-cn | 112 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/google-cn.srs` |
| geosite/apple-cn | 165 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/apple-cn.srs` |
| rir-country/cn | 7549 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/rir-country/binary/cn.srs` |
| rir-country/us | 41186 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/rir-country/binary/us.srs` |
| rir-country/jp | 3872 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/rir-country/binary/jp.srs` |
| rir-country/hk | 4011 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/rir-country/binary/hk.srs` |
| rir-country/tw | 1060 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/rir-country/binary/tw.srs` |
| rir-country/sg | 2252 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/rir-country/binary/sg.srs` |
| geoip-country/cn | 15353 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geoip-country/binary/cn.srs` |
| geoip-country/us | 268012 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geoip-country/binary/us.srs` |
| geoip-country/jp | 31168 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geoip-country/binary/jp.srs` |
| geoip-country/hk | 18824 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geoip-country/binary/hk.srs` |
| geoip-country/tw | 11104 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geoip-country/binary/tw.srs` |
| geoip-country/sg | 63600 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geoip-country/binary/sg.srs` |
| geoip-service/cloudflare | 917 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geoip-service/binary/cloudflare.srs` |
| geoip-service/cloudfront | 249 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geoip-service/binary/cloudfront.srs` |
| geoip-service/facebook | 124 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geoip-service/binary/facebook.srs` |
| geoip-service/fastly | 95 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geoip-service/binary/fastly.srs` |
| geoip-service/google | 6733 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geoip-service/binary/google.srs` |
| geoip-service/netflix | 122 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geoip-service/binary/netflix.srs` |
| geoip-service/private | 28 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geoip-service/binary/private.srs` |
| geoip-service/telegram | 12 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geoip-service/binary/telegram.srs` |
| geoip-service/tor | 739 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geoip-service/binary/tor.srs` |
| geoip-service/twitter | 20 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geoip-service/binary/twitter.srs` |

## 汇总

- 本客户端分发规则文件 5352 个，值合计 3645948（多格式文件重复计数）。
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

- 主通道 Raw：`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/...`（`dist` 为滚动最新，周更发布；固定版本把 `dist` 换成 tag）。
- 可选 jsDelivr 镜像：`https://cdn.jsdelivr.net/gh/cn-wanmei/GeoSite-GeoIP-Rules@dist/sing-box/...`（路径不变，`@dist` 可换 `@<tag>`）。分支镜像缓存最长约 12 小时，周更后可能延迟；不一致时以 Raw + `../sha256sums.txt` 为准。第三方 CDN 可用性不作承诺。
- 构建失败不发布，`dist` 保持上一版。`../catalog/*.json` 是索引、不是订阅；`cn`/`geolocation-cn` 为 v2fly 类别，`china-list` 为独立类别、互不包含；`rir-country` 是注册国家、不是地理位置；`geoip-country` 是 DB-IP 地理位置国家（CC BY 4.0）；`geoip-service` 是 Loyalsoldier GEOIP 服务集（CC-BY-SA-4.0/GPL-3.0，含 MaxMind 署名）。
- 报错反馈：到仓库 Issues 用「真机报错」/「规则错误」模板，附客户端、版本、完整链接、预期与实际。

## 格式说明

`geosite|rir-country|geoip-country|geoip-service/source/*.json` 为 rule-set source（version 1 JSON），`binary/*.srs` 为编译后的二进制 rule-set，推荐订阅 .srs。proxy/direct 须替换为已有 outbound tag；download_detour 在 1.14 已弃用，须经代理下载时按官方 文档用 http_client。sing-box 无 ASN matcher，本构建不分发 asn 集（见 `meta/unsupported-report.json`）。
