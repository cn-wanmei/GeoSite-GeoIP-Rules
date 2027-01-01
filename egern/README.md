# egern 规则集

Build `20270101-a44bb2a0cd79d8a3`，更新 2027-01-02。来源与许可证见 [`../ATTRIBUTION.md`](../ATTRIBUTION.md)。
全量规则集清单见 [`RULESETS.md`](RULESETS.md)；机器可读索引见 `../catalog/`（索引文件不是订阅）。

## 快速使用

```text
# 在 Egern 规则中以 URL 引用对应 set 文件，例如：
# https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/geosite/domain-suffix-set/google.yaml
# https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr-set/cn.yaml
# 具体引用语法以 Egern 官方文档为准。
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
| rir-country/cn | 7549 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr-set/cn.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr6-set/cn.yaml` |
| rir-country/us | 41186 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr-set/us.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr6-set/us.yaml` |
| rir-country/jp | 3872 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr-set/jp.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr6-set/jp.yaml` |
| rir-country/hk | 4011 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr-set/hk.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr6-set/hk.yaml` |
| rir-country/tw | 1060 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr-set/tw.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr6-set/tw.yaml` |
| rir-country/sg | 2252 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr-set/sg.yaml`<br>`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/rir-country/ip-cidr6-set/sg.yaml` |
| asn/asn-registration | 126896 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/egern/asn/asn-set/asn-registration.yaml` |

## 汇总

- 本客户端分发规则文件 2937 个，值合计 618793（多格式文件重复计数）。
- geosite 类别（含属性变体）2075 个；rir-country 238 个国家/地区。
- `china-list` 为 felixonmars/dnsmasq-china-list（WTFPL）独立类别，更新 2027-01-02，未并入 `cn`/`geolocation-cn`。
- 属性变体文件名：`@` -> `-at-`，`!` -> `not-`（如 `google@cn` -> `google-at-cn`，
  `geolocation-!cn` -> `geolocation-not-cn`）；canonical label 见 `../catalog/geosite.json`。
- `rir-country` 为 RIR 注册国家 CIDR 集，不是 IP 地理位置；`asn` 为注册 ASN 汇总表，
  不是 per-ASN 前缀集。

## 格式说明

按 matcher 拆分：`geosite/domain-set`（精确域名）、`domain-suffix-set`（后缀）、`domain-regex-set`（正则），`rir-country/ip-cidr-set`（IPv4）与 `ip-cidr6-set`（IPv6），`asn/asn-set/asn-registration.yaml`。同一类别可能同时有多个 set 文件，需分别引用；无对应 matcher 值的类别不出该 set 文件。
