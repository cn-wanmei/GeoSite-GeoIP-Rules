# GeoSite-GeoIP-Rules — dist

Generated rule sets for Mihomo, sing-box, Egern, Surge, Loon,
Quantumult X, V2Ray and Xray.
Build `20270102-fe77015a6059c658`, updated 2027-01-02. Sources: v2fly/domain-list-community (MIT),
ipverse (CC0-1.0), felixonmars/dnsmasq-china-list (WTFPL), DB-IP Country Lite (CC BY 4.0); see `ATTRIBUTION.md` and `attribution.json`. `china-list`/`google-cn`/`apple-cn` categories: felixonmars/dnsmasq-china-list (WTFPL) @ 1353593db277f38fc4fad54ead95b9671183c342, updated 2027-01-02; standalone (google-cn/apple-cn domain/full exact, MetaCubeX-equivalent), not merged into `cn`/`geolocation-cn` or `google`/`apple`. `geoip-country` category: DB-IP Country Lite (CC BY 4.0) release 2027-01, updated 2027-01-02; IP geolocation country, separate from `rir-country` registration. IP Geolocation by DB-IP — https://db-ip.com.

- Per-client quick start and format notes: `<client>/README.md`
- Full rule-set list per client: `<client>/RULESETS.md`
- Machine-readable index (not a subscription): `catalog/geosite.json`,
  `catalog/rir-country.json`, `catalog/geoip-country.json`, `catalog/asn.json`
- File hashes and sizes: `manifest.json`, `sha256sums.txt`

Raw URL base: `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/`
jsDelivr mirror (optional): `https://cdn.jsdelivr.net/gh/cn-wanmei/GeoSite-GeoIP-Rules@dist/` + same path. Branch mirror
references are cached up to ~12 hours, so after a weekly release the
mirror may lag; tag references are fixed. Raw + `sha256sums.txt` win
on any mismatch. Copy-ready per-client examples and FAQ: repository
README (main branch) and `<client>/README.md` quick start below.
Fixed version: replace `dist` with tag `rules-20270102-r6` in any Raw URL.

`rir-country` is RIR registration country, not IP geolocation; `geoip-country`
is DB-IP IP geolocation country (CC BY 4.0, IP Geolocation by DB-IP — https://db-ip.com). Attribute variant
filenames replace `@` with `-at-` and `!` with `not-` (`google@cn` ->
`google-at-cn`, `geolocation-!cn` -> `geolocation-not-cn`); canonical labels are
in the catalog.
