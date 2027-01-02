# GeoSite-GeoIP-Rules — dist

Generated rule sets for Mihomo, sing-box, Egern, Surge, Loon,
Quantumult X, Shadowrocket, V2Ray and Xray.
Updated 2027-01-02 (build_id: see manifest.json). Sources: v2fly/domain-list-community (MIT),
ipverse (CC0-1.0), felixonmars/dnsmasq-china-list (WTFPL), DB-IP Country Lite (CC BY 4.0), Loyalsoldier/geoip GEOIP service sets (CC-BY-SA-4.0 / GPL-3.0); see `ATTRIBUTION.md` and `attribution.json`. `china-list`/`google-cn`/`apple-cn` categories: felixonmars/dnsmasq-china-list (WTFPL) @ 1353593db277f38fc4fad54ead95b9671183c342, updated 2027-01-02; standalone (google-cn/apple-cn domain/full exact, MetaCubeX-equivalent), not merged into `cn`/`geolocation-cn` or `google`/`apple`. `geoip-country` category: DB-IP Country Lite (CC BY 4.0) release 2027-01, updated 2027-01-02; IP geolocation country, separate from `rir-country` registration; `mihomo/geoip.dat`, `v2ray/geoip.dat`, `xray/geoip.dat` contain exactly these DB-IP categories. IP Geolocation by DB-IP — https://db-ip.com. `geoip-service` category: Loyalsoldier/geoip GEOIP service sets cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter (CC-BY-SA-4.0 / GPL-3.0) release 202612310016, updated 2027-01-02; service prefix sets, separate from `geoip-country`/`rir-country`; latest version only, superseded versions destroyed within 30 days. GeoIP service prefix sets by Loyalsoldier/geoip (CC-BY-SA-4.0 / GPL-3.0); This product includes GeoLite2 data created by MaxMind, available from https://www.maxmind.com.

- Per-client quick start and format notes: `<client>/README.md`
- Full rule-set list per client: `<client>/RULESETS.md`
- Machine-readable index (not a subscription): `catalog/geosite.json`,
  `catalog/rir-country.json`, `catalog/geoip-country.json`,
  `catalog/geoip-service.json`, `catalog/asn.json`
- File hashes and sizes: `manifest.json`, `sha256sums.txt`

Raw URL base: `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/`
jsDelivr mirror (optional): `https://cdn.jsdelivr.net/gh/cn-wanmei/GeoSite-GeoIP-Rules@dist/` + same path. Branch mirror
references are cached up to ~12 hours, so after a weekly release the
mirror may lag; tag references are fixed. Raw + `sha256sums.txt` win
on any mismatch. Copy-ready per-client examples and FAQ: repository
README (main branch) and `<client>/README.md` quick start below.
Fixed version: replace `dist` with tag `rules-20270102-r9` in any Raw URL.

`rir-country` is RIR registration country, not IP geolocation; `geoip-country`
is DB-IP IP geolocation country (CC BY 4.0, IP Geolocation by DB-IP — https://db-ip.com); `geoip-service`
is Loyalsoldier/geoip service prefix sets cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter
(CC-BY-SA-4.0 / GPL-3.0; GeoIP service prefix sets by Loyalsoldier/geoip (CC-BY-SA-4.0 / GPL-3.0); This product includes GeoLite2 data created by MaxMind, available from https://www.maxmind.com.). Attribute variant
filenames replace `@` with `-at-` and `!` with `not-` (`google@cn` ->
`google-at-cn`, `geolocation-!cn` -> `geolocation-not-cn`); canonical labels are
in the catalog.
