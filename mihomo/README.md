# mihomo 规则集

更新 2027-01-02（build_id 见 ../manifest.json）。来源与许可证见 [`../ATTRIBUTION.md`](../ATTRIBUTION.md)。
全量规则集清单见 [`RULESETS.md`](RULESETS.md)；机器可读索引见 `../catalog/`（索引文件不是订阅）。

## 快速使用

```text
rule-providers:
  google:
    type: http
    behavior: classical
    format: yaml
    url: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/google.yaml"
    path: ./ruleset/google.yaml
    interval: 86400
  cn:
    type: http
    behavior: ipcidr
    format: mrs
    url: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/rir-country/ipcidr/cn.mrs"
    path: ./ruleset/cn.mrs
    interval: 86400
  china-list:
    type: http
    behavior: classical
    format: yaml
    url: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/china-list.yaml"
    path: ./ruleset/china-list.yaml
    interval: 86400
rules:
  - RULE-SET,google,PROXY
  - RULE-SET,china-list,DIRECT
  - RULE-SET,cn,DIRECT,no-resolve
# geoip-country/cn（DB-IP 地理位置，CC BY 4.0）同理引用 mihomo/geoip-country/ipcidr/cn.mrs
# geoip-service/google: mihomo/geoip-service/ipcidr/google.mrs（Loyalsoldier，CC-BY-SA-4.0/GPL-3.0）
# geoip.dat（DB-IP 地理位置国家，CC BY 4.0；与 geosite.dat 并列，二选一不要与同类别 RULE-SET 重复叠加）：
# geodata-mode: true
# geox-url:
#   geoip: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip.dat"
#   geosite: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite.dat"
# rules:
#   - GEOIP,CN,DIRECT,no-resolve
# 注意：本 geoip.dat 只有 DB-IP 国家类别（含 ZZ 未知），无 private/lan/google 等类别；原配置若引用这些 GEOIP 类别，切换前须改用显式 CIDR/rule-provider 或保留原来源。
```

## 常用规则集

| 规则集 | 规则数 | Raw URL |
|---|---:|---|
| geosite/google | 1159 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/google.yaml` |
| geosite/youtube | 194 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/youtube.yaml` |
| geosite/github | 47 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/github.yaml` |
| geosite/openai | 30 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/openai.yaml` |
| geosite/telegram | 22 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/telegram.yaml` |
| geosite/netflix | 28 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/netflix.yaml` |
| geosite/category-ads-all | 906 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/category-ads-all.yaml` |
| geosite/geolocation-cn | 8856 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/geolocation-cn.yaml` |
| geosite/geolocation-!cn | 26186 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/geolocation-not-cn.yaml` |
| geosite/china-list | 107645 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/china-list.yaml` |
| geosite/google-cn | 112 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/google-cn.yaml` |
| geosite/apple-cn | 165 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite/classical/apple-cn.yaml` |
| rir-country/cn | 7549 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/rir-country/classical/cn.yaml` |
| rir-country/us | 41186 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/rir-country/classical/us.yaml` |
| rir-country/jp | 3872 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/rir-country/classical/jp.yaml` |
| rir-country/hk | 4011 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/rir-country/classical/hk.yaml` |
| rir-country/tw | 1060 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/rir-country/classical/tw.yaml` |
| rir-country/sg | 2252 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/rir-country/classical/sg.yaml` |
| geoip-country/cn | 15353 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip-country/classical/cn.yaml` |
| geoip-country/us | 268012 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip-country/classical/us.yaml` |
| geoip-country/jp | 31168 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip-country/classical/jp.yaml` |
| geoip-country/hk | 18824 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip-country/classical/hk.yaml` |
| geoip-country/tw | 11104 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip-country/classical/tw.yaml` |
| geoip-country/sg | 63600 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip-country/classical/sg.yaml` |
| geoip-service/cloudflare | 917 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip-service/classical/cloudflare.yaml` |
| geoip-service/cloudfront | 249 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip-service/classical/cloudfront.yaml` |
| geoip-service/facebook | 124 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip-service/classical/facebook.yaml` |
| geoip-service/fastly | 95 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip-service/classical/fastly.yaml` |
| geoip-service/google | 6733 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip-service/classical/google.yaml` |
| geoip-service/netflix | 122 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip-service/classical/netflix.yaml` |
| geoip-service/private | 28 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip-service/classical/private.yaml` |
| geoip-service/telegram | 12 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip-service/classical/telegram.yaml` |
| geoip-service/tor | 739 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip-service/classical/tor.yaml` |
| geoip-service/twitter | 20 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip-service/classical/twitter.yaml` |
| asn/asn-registration | 126896 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/asn/classical/asn-registration.yaml` |

## 汇总

- 本客户端分发规则文件 8015 个，值合计 7143567（多格式文件重复计数）。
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

- 主通道 Raw：`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/...`（`dist` 为滚动最新，周更发布；固定版本把 `dist` 换成 tag）。
- 可选 jsDelivr 镜像：`https://cdn.jsdelivr.net/gh/cn-wanmei/GeoSite-GeoIP-Rules@dist/mihomo/...`（路径不变，`@dist` 可换 `@<tag>`）。分支镜像缓存最长约 12 小时，周更后可能延迟；不一致时以 Raw + `../sha256sums.txt` 为准。第三方 CDN 可用性不作承诺。
- 构建失败不发布，`dist` 保持上一版。`../catalog/*.json` 是索引、不是订阅；`cn`/`geolocation-cn` 为 v2fly 类别，`china-list` 为独立类别、互不包含；`rir-country` 是注册国家、不是地理位置；`geoip-country` 是 DB-IP 地理位置国家（CC BY 4.0）；`geoip-service` 是 Loyalsoldier GEOIP 服务集（CC-BY-SA-4.0/GPL-3.0，含 MaxMind 署名）。
- 报错反馈：到仓库 Issues 用「真机报错」/「规则错误」模板，附客户端、版本、完整链接、预期与实际。

## 格式说明

`geosite/classical/*.yaml` 与 `rir-country/classical/*.yaml`、`geoip-country/classical/*.yaml`（DB-IP 地理位置国家，CC BY 4.0）、`geoip-service/classical/*.yaml`（Loyalsoldier GEOIP 服务集十类，CC-BY-SA-4.0/GPL-3.0，含 MaxMind 署名）、`asn/classical/asn-registration.yaml` 为 classical behavior 的 rule-provider payload；`geosite/domain/*.yaml|*.mrs` 为 domain behavior（.mrs 为二进制）；`rir-country/ipcidr/*.yaml|*.mrs`、`geoip-country/ipcidr/*.yaml|*.mrs`、`geoip-service/ipcidr/*.yaml|*.mrs` 为 ipcidr behavior。`geosite.dat` 为 Mihomo geosite 数据文件；`geoip.dat` 为 DB-IP 地理位置国家数据文件（CC BY 4.0，仅 geoip-country 类别、无 private/lan/服务集，须 `geodata-mode: true` + `geox-url.geoip` + `GEOIP,<CC>,<policy>` 引用，见快速使用注释）。domain/ipcidr 派生集不含 keyword/regex/ASN 等不可表示值，明细见 `meta/unsupported-report.json`。
