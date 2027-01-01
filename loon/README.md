# loon 规则集

Build `20270101-a44bb2a0cd79d8a3`，更新 2027-01-02。来源与许可证见 [`../ATTRIBUTION.md`](../ATTRIBUTION.md)。
全量规则集清单见 [`RULESETS.md`](RULESETS.md)；机器可读索引见 `../catalog/`（索引文件不是订阅）。

## 快速使用

```text
[Remote Rule]
https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/google.list,PROXY
https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/rir-country/cn.list,DIRECT
```

## 常用规则集

| 规则集 | 规则数 | Raw URL |
|---|---:|---|
| geosite/google | 1157 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/google.list` |
| geosite/youtube | 194 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/youtube.list` |
| geosite/github | 46 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/github.list` |
| geosite/openai | 29 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/openai.list` |
| geosite/telegram | 22 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/telegram.list` |
| geosite/netflix | 24 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/netflix.list` |
| geosite/category-ads-all | 905 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/category-ads-all.list` |
| geosite/geolocation-cn | 8853 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/geolocation-cn.list` |
| geosite/geolocation-!cn | 26028 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/geolocation-not-cn.list` |
| geosite/china-list | 107645 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/geosite/china-list.list` |
| rir-country/cn | 7549 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/rir-country/cn.list` |
| rir-country/us | 41186 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/rir-country/us.list` |
| rir-country/jp | 3872 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/rir-country/jp.list` |
| rir-country/hk | 4011 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/rir-country/hk.list` |
| rir-country/tw | 1060 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/rir-country/tw.list` |
| rir-country/sg | 2252 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/rir-country/sg.list` |
| asn/asn-registration | 126896 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/loon/asn/asn-registration.list` |

## 汇总

- 本客户端分发规则文件 2314 个，值合计 618368（多格式文件重复计数）。
- geosite 类别（含属性变体）2075 个；rir-country 238 个国家/地区。
- `china-list` 为 felixonmars/dnsmasq-china-list（WTFPL）独立类别，更新 2027-01-02，未并入 `cn`/`geolocation-cn`。
- 属性变体文件名：`@` -> `-at-`，`!` -> `not-`（如 `google@cn` -> `google-at-cn`，
  `geolocation-!cn` -> `geolocation-not-cn`）；canonical label 见 `../catalog/geosite.json`。
- `rir-country` 为 RIR 注册国家 CIDR 集，不是 IP 地理位置；`asn` 为注册 ASN 汇总表，
  不是 per-ASN 前缀集。

## 格式说明

`geosite/*.list`、`rir-country/*.list`、`asn/asn-registration.list` 为远程规则文件（逐行规则、无 policy）。Loon 无 domain-regex 形态，domain_regex 值不入集（共 425 条，见 `meta/unsupported-report.json`）。
