# v2ray 规则集

Build `20270101-a44bb2a0cd79d8a3`，更新 2027-01-02。来源与许可证见 [`../ATTRIBUTION.md`](../ATTRIBUTION.md)。
全量规则集清单见 [`RULESETS.md`](RULESETS.md)；机器可读索引见 `../catalog/`（索引文件不是订阅）。

## 快速使用

```text
"routing": {"rules": [
  {"type": "field", "domain": ["geosite:google"], "outboundTag": "proxy"},
  {"type": "field", "domain": ["geosite:cn"], "outboundTag": "direct"}
]}
```

## 常用规则集

| 规则集 | 规则数 | Raw URL |
|---|---:|---|
| geosite.dat（全部类别） | 229739 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geosite.dat` |

## 汇总

- 本客户端分发规则文件 1 个，值合计 229739（多格式文件重复计数）。
- geosite 类别（含属性变体）2075 个；rir-country 238 个国家/地区。
- `china-list` 为 felixonmars/dnsmasq-china-list（WTFPL）独立类别，更新 2027-01-02，未并入 `cn`/`geolocation-cn`。
- 属性变体文件名：`@` -> `-at-`，`!` -> `not-`（如 `google@cn` -> `google-at-cn`，
  `geolocation-!cn` -> `geolocation-not-cn`）；canonical label 见 `../catalog/geosite.json`。
- `rir-country` 为 RIR 注册国家 CIDR 集，不是 IP 地理位置；`asn` 为注册 ASN 汇总表，
  不是 per-ASN 前缀集。

## 格式说明

仅分发 `geosite.dat`（含全部 1,573 个 canonical 类别，属性变体以 `geosite:<label>@<attr>` 形式引用，如 `geosite:google@cn`、`geosite:geolocation-!cn`）。V2Ray 核心路由无 ASN matcher，本构建不分发 rir-country/asn 集。
