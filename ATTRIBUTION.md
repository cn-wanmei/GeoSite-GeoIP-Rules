# Attribution

Snapshot generated 2027-01-02T05:46:29Z, updated 2027-01-02 (build_id: see manifest.json). This distribution
contains only MIT / CC0-1.0 / WTFPL / CC-BY-4.0 / CC-BY-SA-4.0+GPL-3.0 upstream data listed below.

## Sources actually distributed

- Domain List Community by v2fly contributors (MIT) — v2fly/domain-list-community @ 6b562c47662274fd1c274e0ff6add469d31e3d14, license MIT (geosite rule sets, geosite.dat)
- dnsmasq-china-list by Felix Yan and contributors (WTFPL) — felixonmars/dnsmasq-china-list @ 1353593db277f38fc4fad54ead95b9671183c342, license WTFPL (china-list/google-cn/apple-cn categories only; updated 2027-01-02)
- IP Geolocation by DB-IP — https://db-ip.com — DB-IP official download portal @ 2027-01, license CC-BY-4.0 (geoip-country CIDR sets and geoip.dat only; release 2027-01, updated 2027-01-02)
- GeoIP service prefix sets by Loyalsoldier/geoip (CC-BY-SA-4.0 / GPL-3.0); This product includes GeoLite2 data created by MaxMind, available from https://www.maxmind.com. — Loyalsoldier/geoip @ 5f9d62ce7792bc54d7ce7597baed6194d9519b3a, license CC-BY-SA-4.0 AND GPL-3.0-only (geoip-service cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter CIDR sets only; release 202612310016, updated 2027-01-02; latest version only, superseded versions destroyed within 30 days)
- ipverse/country-ip-blocks (CC0-1.0) — ipverse/country-ip-blocks @ fb7e0ec0b31775074eb1c5c6e663561a657ce99c, license CC0-1.0 (rir-country CIDR sets)
- ipverse/as-metadata (CC0-1.0) — ipverse/as-metadata @ 9559136c58f952ffdb49409b60df0b61d646746a, license CC0-1.0 (asn registration list)

License texts: `licenses/v2fly-LICENSE` (MIT), `licenses/ipverse-CC0-LICENSE` (CC0-1.0), `licenses/felixonmars-WTFPL-LICENSE` (WTFPL), `licenses/dbip-CC-BY-4.0-LICENSE` (CC BY 4.0), `licenses/loyalsoldier-CC-BY-SA-4.0-LICENSE` (CC-BY-SA-4.0), `licenses/loyalsoldier-GPL-3.0-LICENSE` (GPL-3.0).

## Semantics

- `china-list` / `google-cn` / `apple-cn` are standalone felixonmars/dnsmasq-china-list categories (WTFPL): china-list is domain_suffix (accelerated-domains.conf); google-cn (google.china.conf) and apple-cn (apple.china.conf) are domain/full exact, equivalent to MetaCubeX meta-rules-dat `full:` compilation and deliberately narrower than dnsmasq suffix semantics. None is merged into `cn`/`geolocation-cn` or `google`/`apple`, which remain v2fly-only.
- `geoip-country` sets are DB-IP **IP geolocation** country CIDR sets (CC BY 4.0): IP Geolocation by DB-IP — https://db-ip.com. They are strictly separate from `rir-country` registration sets; `zz` is DB-IP unknown/reserved. `mihomo/geoip.dat`, `v2ray/geoip.dat` and `xray/geoip.dat` (identical bytes, `.sha256sum` sidecars) contain exactly these DB-IP categories and nothing else -- no registration country, no geoip-service, no private/lan category; the binary format has no comment header, so this file, `attribution.json`, `catalog/geoip-country.json`, the client README/RULESETS and `manifest.json` carry the CC BY 4.0 attribution. V2Ray/Xray also keep explicit `ip` routing fragments.
- `geoip-service/cloudflare|cloudfront|facebook|fastly|google|netflix|private|telegram|tor|twitter` sets are Loyalsoldier/geoip **service prefix** CIDR sets (CC-BY-SA-4.0 AND GPL-3.0-only; the upstream repository ships both license texts without dividing code/data scope, so both are carried): GeoIP service prefix sets by Loyalsoldier/geoip (CC-BY-SA-4.0 / GPL-3.0); This product includes GeoLite2 data created by MaxMind, available from https://www.maxmind.com. They derive in part from MaxMind GeoLite2 data (ASN-based selection; google/telegram also merge the services' official feeds upstream) and are strictly separate from `geoip-country` geolocation and `rir-country` registration. Only the latest upstream version is distributed; superseded versions stop being distributed and are destroyed within 30 days (MaxMind GeoLite EULA obligation); downstream redistribution carries the same attribution/share-alike/30-day obligations. geoip-service is never written into geoip.dat (DB-IP categories only); V2Ray/Xray use explicit `ip` routing fragments.
- `geosite` labels follow v2fly/domain-list-community canonical labels. Attribute
  variants keep the canonical label in `catalog/geosite.json`; distributed filenames
  replace `@` with `-at-` and `!` with `not-` (e.g. `google@cn` -> `google-at-cn`,
  `geolocation-!cn` -> `geolocation-not-cn`).
- `rir-country` sets are RIR **registration** country CIDR sets. Registration
  country is not IP geolocation; do not present them as geoip location data.
- `asn` is the aggregate registered-ASN list only; per-ASN prefix sets are not
  distributed in this build.
