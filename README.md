# GeoSite-GeoIP-Rules — dist

Generated rule sets for Mihomo, sing-box, Egern, Surge, Loon, V2Ray and Xray.
Build `20270101-35797df122daaa64`, updated 2027-01-02. Sources: v2fly/domain-list-community (MIT),
ipverse (CC0-1.0); see `ATTRIBUTION.md`.

- Per-client quick start and format notes: `<client>/README.md`
- Full rule-set list per client: `<client>/RULESETS.md`
- Machine-readable index (not a subscription): `catalog/geosite.json`,
  `catalog/rir-country.json`, `catalog/asn.json`
- File hashes and sizes: `manifest.json`, `sha256sums.txt`

Raw URL base: `https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/`
Fixed version: replace `dist` with tag `rules-20270102-r2` in any Raw URL.

`rir-country` is RIR registration country, not IP geolocation. Attribute variant
filenames replace `@` with `-at-` and `!` with `not-` (`google@cn` ->
`google-at-cn`, `geolocation-!cn` -> `geolocation-not-cn`); canonical labels are
in the catalog.
