# v2ray 规则集

更新 2027-01-02（build_id 见 ../manifest.json）。来源与许可证见 [`../ATTRIBUTION.md`](../ATTRIBUTION.md)。
全量规则集清单见 [`RULESETS.md`](RULESETS.md)；机器可读索引见 `../catalog/`（索引文件不是订阅）。

## 快速使用

```text
# 1) 下载 geosite.dat 与 geoip.dat 到核心资源目录（无远程自动更新，更新时重新下载覆盖并重启）：
#    curl -L -o geosite.dat https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geosite.dat
#    curl -L -o geoip.dat https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip.dat  # DB-IP 地理位置国家，CC BY 4.0
# 2) routing 中引用类别（proxy/direct 替换为已有 outboundTag）：
{"routing": {"rules": [
  {"type": "field", "domain": ["geosite:google"], "outboundTag": "proxy"},
  {"type": "field", "domain": ["geosite:china-list", "geosite:cn"], "outboundTag": "direct"},
  {"type": "field", "ip": ["geoip:cn"], "outboundTag": "direct"}
# geoip:cn 读 geoip.dat 的 CN 类别（DB-IP，CC BY 4.0）；也可写 ext:geoip.dat:cn。显式片段 geoip-country/cn.json 为同一数据的替代引用，二选一不要重复叠加。
# geoip-service/google: 把 geoip-service/google.json 的 ip 数组并入 field 规则（Loyalsoldier，CC-BY-SA-4.0/GPL-3.0）
]}}
```

## 常用规则集

| 规则集 | 规则数 | Raw URL |
|---|---:|---|
| geosite.dat（全部类别） | 230016 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geosite.dat` |
| geoip.dat（DB-IP 全部国家类别，CC BY 4.0） | 1318583 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip.dat` |
| geoip-country/cn | 15353 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip-country/cn.json` |
| geoip-country/us | 268012 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip-country/us.json` |
| geoip-country/jp | 31168 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip-country/jp.json` |
| geoip-country/hk | 18824 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip-country/hk.json` |
| geoip-country/tw | 11104 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip-country/tw.json` |
| geoip-country/sg | 63600 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip-country/sg.json` |
| geoip-service/cloudflare | 917 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip-service/cloudflare.json` |
| geoip-service/cloudfront | 249 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip-service/cloudfront.json` |
| geoip-service/facebook | 124 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip-service/facebook.json` |
| geoip-service/fastly | 95 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip-service/fastly.json` |
| geoip-service/google | 6733 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip-service/google.json` |
| geoip-service/netflix | 122 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip-service/netflix.json` |
| geoip-service/private | 28 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip-service/private.json` |
| geoip-service/telegram | 12 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip-service/telegram.json` |
| geoip-service/tor | 739 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip-service/tor.json` |
| geoip-service/twitter | 20 | `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/geoip-service/twitter.json` |

## 汇总

- 本客户端分发规则文件 263 个，值合计 2876221（多格式文件重复计数）。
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

- 主通道 Raw：`https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/v2ray/...`（`dist` 为滚动最新，周更发布；固定版本把 `dist` 换成 tag）。
- 可选 jsDelivr 镜像：`https://cdn.jsdelivr.net/gh/cn-wanmei/GeoSite-GeoIP-Rules@dist/v2ray/...`（路径不变，`@dist` 可换 `@<tag>`）。分支镜像缓存最长约 12 小时，周更后可能延迟；不一致时以 Raw + `../sha256sums.txt` 为准。第三方 CDN 可用性不作承诺。
- 构建失败不发布，`dist` 保持上一版。`../catalog/*.json` 是索引、不是订阅；`cn`/`geolocation-cn` 为 v2fly 类别，`china-list` 为独立类别、互不包含；`rir-country` 是注册国家、不是地理位置；`geoip-country` 是 DB-IP 地理位置国家（CC BY 4.0）；`geoip-service` 是 Loyalsoldier GEOIP 服务集（CC-BY-SA-4.0/GPL-3.0，含 MaxMind 署名）。
- 报错反馈：到仓库 Issues 用「真机报错」/「规则错误」模板，附客户端、版本、完整链接、预期与实际。

## 格式说明

分发 `geosite.dat`（含全部 1,575 个 canonical 类别，属性变体以 `geosite:<label>@<attr>` 形式引用，如 `geosite:google@cn`、`geosite:geolocation-!cn`）与 `geoip.dat`（仅 DB-IP geoip-country 地理位置国家类别，CC BY 4.0，以 `geoip:<cc>` 或 `ext:geoip.dat:<cc>` 引用；无 private/服务集类别）。V2Ray 核心路由无 ASN matcher，本构建不分发 rir-country/asn 集；`geoip-country/<cc>.json` 为显式 ip 路由片段（DB-IP 地理位置国家，CC BY 4.0）；`geoip-service/<svc>.json` 同为显式 ip 路由片段（Loyalsoldier GEOIP 服务集 cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter，CC-BY-SA-4.0/GPL-3.0，含 MaxMind 署名义务，见 ../ATTRIBUTION.md），geoip-service 不写入 geoip.dat。
