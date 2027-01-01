# sing-box 规则集

Build `20270101-35797df122daaa64`，更新 2027-01-02。来源与许可证见 [`../ATTRIBUTION.md`](../ATTRIBUTION.md)。
全量规则集清单见 [`RULESETS.md`](RULESETS.md)；机器可读索引见 `../catalog/`（索引文件不是订阅）。

## 快速使用

```text
"route": {"rule_set": [
  {"type": "remote", "tag": "google", "format": "binary",
   "url": "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/google.srs", "download_detour": "proxy"},
  {"type": "remote", "tag": "cn", "format": "binary",
   "url": "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/rir-country/binary/cn.srs", "download_detour": "proxy"}
], "rules": [{"rule_set": "google", "outbound": "proxy"},
            {"rule_set": "cn", "outbound": "direct"}]}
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
| geosite/geolocation-!cn | 26184 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/geosite/binary/geolocation-not-cn.srs` |
| rir-country/cn | 7550 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/rir-country/binary/cn.srs` |
| rir-country/us | 41177 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/rir-country/binary/us.srs` |
| rir-country/jp | 3872 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/rir-country/binary/jp.srs` |
| rir-country/hk | 4011 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/rir-country/binary/hk.srs` |
| rir-country/tw | 1057 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/rir-country/binary/tw.srs` |
| rir-country/sg | 2253 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/sing-box/rir-country/binary/sg.srs` |

## 汇总

- 本客户端分发规则文件 4624 个，值合计 768486（多格式文件重复计数）。
- geosite 类别（含属性变体）2074 个；rir-country 238 个国家/地区。
- 属性变体文件名：`@` -> `-at-`，`!` -> `not-`（如 `google@cn` -> `google-at-cn`，
  `geolocation-!cn` -> `geolocation-not-cn`）；canonical label 见 `../catalog/geosite.json`。
- `rir-country` 为 RIR 注册国家 CIDR 集，不是 IP 地理位置；`asn` 为注册 ASN 汇总表，
  不是 per-ASN 前缀集。

## 格式说明

`geosite|rir-country/source/*.json` 为 rule-set source（version 1 JSON），`binary/*.srs` 为编译后的二进制 rule-set，推荐订阅 .srs。sing-box 无 ASN matcher，本构建不分发 asn 集（见 `meta/unsupported-report.json`）。
