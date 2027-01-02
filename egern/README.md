# egern 规则集

更新 2027-01-02（build_id 见 ../manifest.json）。来源与许可证见 [`../ATTRIBUTION.md`](../ATTRIBUTION.md)。
全量规则集清单见 [`RULESETS.md`](RULESETS.md)；机器可读索引见 `../catalog/`（索引文件不是订阅）。

## 快速使用

```text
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
# geoip-country/cn: egern/geoip-country/ip-cidr-set/cn.yaml + ip-cidr6-set/cn.yaml（DB-IP，CC BY 4.0）
# geoip-service/google: egern/geoip-service/ip-cidr-set/google.yaml + ip-cidr6-set/google.yaml（Loyalsoldier，CC-BY-SA-4.0/GPL-3.0）
```

## 常用规则集

| 规则集 | 规则数 | Raw URL |
|---|---:|---|
| geosite/google | 1159 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-regex-set/google.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-set/google.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/google.yaml` |
| geosite/youtube | 194 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-set/youtube.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/youtube.yaml` |
| geosite/github | 47 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-regex-set/github.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-set/github.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/github.yaml` |
| geosite/openai | 30 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-regex-set/openai.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-set/openai.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/openai.yaml` |
| geosite/telegram | 22 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/telegram.yaml` |
| geosite/netflix | 28 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-regex-set/netflix.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/netflix.yaml` |
| geosite/category-ads-all | 906 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-regex-set/category-ads-all.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-set/category-ads-all.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/category-ads-all.yaml` |
| geosite/geolocation-cn | 8856 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-regex-set/geolocation-cn.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-set/geolocation-cn.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/geolocation-cn.yaml` |
| geosite/geolocation-!cn | 26186 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-regex-set/geolocation-not-cn.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-set/geolocation-not-cn.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/geolocation-not-cn.yaml` |
| geosite/china-list | 107645 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/china-list.yaml` |
| geosite/google-cn | 112 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-set/google-cn.yaml` |
| geosite/apple-cn | 165 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-set/apple-cn.yaml` |
| rir-country/cn | 7549 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr-set/cn.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr6-set/cn.yaml` |
| rir-country/us | 41186 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr-set/us.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr6-set/us.yaml` |
| rir-country/jp | 3872 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr-set/jp.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr6-set/jp.yaml` |
| rir-country/hk | 4011 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr-set/hk.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr6-set/hk.yaml` |
| rir-country/tw | 1060 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr-set/tw.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr6-set/tw.yaml` |
| rir-country/sg | 2252 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr-set/sg.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr6-set/sg.yaml` |
| geoip-country/cn | 15353 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-country/ip-cidr-set/cn.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-country/ip-cidr6-set/cn.yaml` |
| geoip-country/us | 268012 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-country/ip-cidr-set/us.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-country/ip-cidr6-set/us.yaml` |
| geoip-country/jp | 31168 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-country/ip-cidr-set/jp.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-country/ip-cidr6-set/jp.yaml` |
| geoip-country/hk | 18824 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-country/ip-cidr-set/hk.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-country/ip-cidr6-set/hk.yaml` |
| geoip-country/tw | 11104 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-country/ip-cidr-set/tw.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-country/ip-cidr6-set/tw.yaml` |
| geoip-country/sg | 63600 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-country/ip-cidr-set/sg.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-country/ip-cidr6-set/sg.yaml` |
| geoip-service/cloudflare | 917 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr-set/cloudflare.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr6-set/cloudflare.yaml` |
| geoip-service/cloudfront | 249 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr-set/cloudfront.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr6-set/cloudfront.yaml` |
| geoip-service/facebook | 124 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr-set/facebook.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr6-set/facebook.yaml` |
| geoip-service/fastly | 95 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr-set/fastly.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr6-set/fastly.yaml` |
| geoip-service/google | 6733 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr-set/google.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr6-set/google.yaml` |
| geoip-service/netflix | 122 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr-set/netflix.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr6-set/netflix.yaml` |
| geoip-service/private | 28 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr-set/private.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr6-set/private.yaml` |
| geoip-service/telegram | 12 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr-set/telegram.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr6-set/telegram.yaml` |
| geoip-service/tor | 739 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr-set/tor.yaml` |
| geoip-service/twitter | 20 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr-set/twitter.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geoip-service/ip-cidr6-set/twitter.yaml` |
| asn/asn-registration | 126896 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/asn/asn-set/asn-registration.yaml` |

## 汇总

- 本客户端分发规则文件 3574 个，值合计 1949870（多格式文件重复计数）。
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

- 主通道 Raw：`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/...`（`dist` 为滚动最新，周更发布；固定版本把 `dist` 换成 tag）。
- 可选 jsDelivr 镜像：`https://cdn.jsdelivr.net/gh/cn-wanmei/GeoSite-GeoIP-Rules@dist/egern/...`（路径不变，`@dist` 可换 `@<tag>`）。分支镜像缓存最长约 12 小时，周更后可能延迟；不一致时以 Raw + `../sha256sums.txt` 为准。第三方 CDN 可用性不作承诺。
- 构建失败不发布，`dist` 保持上一版。`../catalog/*.json` 是索引、不是订阅；`cn`/`geolocation-cn` 为 v2fly 类别，`china-list` 为独立类别、互不包含；`rir-country` 是注册国家、不是地理位置；`geoip-country` 是 DB-IP 地理位置国家（CC BY 4.0）；`geoip-service` 是 Loyalsoldier GEOIP 服务集（CC-BY-SA-4.0/GPL-3.0，含 MaxMind 署名）。
- 报错反馈：到仓库 Issues 用「真机报错」/「规则错误」模板，附客户端、版本、完整链接、预期与实际。

## 格式说明

按 matcher 拆分：`geosite/domain-set`（精确域名）、`domain-suffix-set`（后缀）、`domain-regex-set`（正则），`rir-country/ip-cidr-set`、`geoip-country/ip-cidr-set`、`geoip-service/ip-cidr-set`（IPv4）与对应 `ip-cidr6-set`（IPv6），`asn/asn-set/asn-registration.yaml`。同一类别可能同时有多个 set 文件，需分别引用（只引 suffix 会漏精确/正则条目，完整引用见下方常用表）；无对应 matcher 值的类别不出该 set 文件。rule_set 的 match/policy/update_interval 为官方记载字段；集文件内 *_set 格式官方未记载，属 research，未标 tested。
