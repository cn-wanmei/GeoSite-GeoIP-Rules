# mihomo 规则集

Build `20270101-a44bb2a0cd79d8a3`，更新 2027-01-02。来源与许可证见 [`../ATTRIBUTION.md`](../ATTRIBUTION.md)。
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
rules:
  - RULE-SET,google,PROXY
  - RULE-SET,cn,DIRECT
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
| rir-country/cn | 7549 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/rir-country/classical/cn.yaml` |
| rir-country/us | 41186 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/rir-country/classical/us.yaml` |
| rir-country/jp | 3872 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/rir-country/classical/jp.yaml` |
| rir-country/hk | 4011 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/rir-country/classical/hk.yaml` |
| rir-country/tw | 1060 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/rir-country/classical/tw.yaml` |
| rir-country/sg | 2252 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/rir-country/classical/sg.yaml` |
| asn/asn-registration | 126896 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/asn/classical/asn-registration.yaml` |

## 汇总

- 本客户端分发规则文件 6925 个，值合计 1831476（多格式文件重复计数）。
- geosite 类别（含属性变体）2075 个；rir-country 238 个国家/地区。
- `china-list` 为 felixonmars/dnsmasq-china-list（WTFPL）独立类别，更新 2027-01-02，未并入 `cn`/`geolocation-cn`。
- 属性变体文件名：`@` -> `-at-`，`!` -> `not-`（如 `google@cn` -> `google-at-cn`，
  `geolocation-!cn` -> `geolocation-not-cn`）；canonical label 见 `../catalog/geosite.json`。
- `rir-country` 为 RIR 注册国家 CIDR 集，不是 IP 地理位置；`asn` 为注册 ASN 汇总表，
  不是 per-ASN 前缀集。

## 格式说明

`geosite/classical/*.yaml` 与 `rir-country/classical/*.yaml`、`asn/classical/asn-registration.yaml` 为 classical behavior 的 rule-provider payload；`geosite/domain/*.yaml|*.mrs` 为 domain behavior（.mrs 为二进制）；`rir-country/ipcidr/*.yaml|*.mrs` 为 ipcidr behavior。`geosite.dat` 为 Mihomo geosite 数据文件。domain/ipcidr 派生集不含 keyword/regex/ASN 等不可表示值，明细见 `meta/unsupported-report.json`。
