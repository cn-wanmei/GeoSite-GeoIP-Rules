# Attribution

Build: `20270102-fe77015a6059c658` (snapshot generated 2027-01-02T00:51:40Z, updated 2027-01-02). This distribution
contains only MIT / CC0-1.0 / WTFPL / CC-BY-4.0 upstream data listed below.

## Sources actually distributed

- Domain List Community by v2fly contributors (MIT) — v2fly/domain-list-community @ 6b562c47662274fd1c274e0ff6add469d31e3d14, license MIT (geosite rule sets, geosite.dat)
- dnsmasq-china-list by Felix Yan and contributors (WTFPL) — felixonmars/dnsmasq-china-list @ 1353593db277f38fc4fad54ead95b9671183c342, license WTFPL (china-list/google-cn/apple-cn categories only; updated 2027-01-02)
- IP Geolocation by DB-IP — https://db-ip.com — DB-IP official download portal @ 2027-01, license CC-BY-4.0 (geoip-country CIDR sets only; release 2027-01, updated 2027-01-02)
- ipverse/country-ip-blocks (CC0-1.0) — ipverse/country-ip-blocks @ fb7e0ec0b31775074eb1c5c6e663561a657ce99c, license CC0-1.0 (rir-country CIDR sets)
- ipverse/as-metadata (CC0-1.0) — ipverse/as-metadata @ 9559136c58f952ffdb49409b60df0b61d646746a, license CC0-1.0 (asn registration list)

License texts: `licenses/v2fly-LICENSE` (MIT), `licenses/ipverse-CC0-LICENSE` (CC0-1.0), `licenses/felixonmars-WTFPL-LICENSE` (WTFPL), `licenses/dbip-CC-BY-4.0-LICENSE` (CC BY 4.0).

## Semantics

- `china-list` / `google-cn` / `apple-cn` are standalone felixonmars/dnsmasq-china-list categories (WTFPL): china-list is domain_suffix (accelerated-domains.conf); google-cn (google.china.conf) and apple-cn (apple.china.conf) are domain/full exact, equivalent to MetaCubeX meta-rules-dat `full:` compilation and deliberately narrower than dnsmasq suffix semantics. None is merged into `cn`/`geolocation-cn` or `google`/`apple`, which remain v2fly-only.
- `geoip-country` sets are DB-IP **IP geolocation** country CIDR sets (CC BY 4.0): IP Geolocation by DB-IP — https://db-ip.com. They are strictly separate from `rir-country` registration sets; `zz` is DB-IP unknown/reserved. No geoip.dat is generated; V2Ray/Xray use explicit `ip` routing fragments.
- `geosite` labels follow v2fly/domain-list-community canonical labels. Attribute
  variants keep the canonical label in `catalog/geosite.json`; distributed filenames
  replace `@` with `-at-` and `!` with `not-` (e.g. `google@cn` -> `google-at-cn`,
  `geolocation-!cn` -> `geolocation-not-cn`).
- `rir-country` sets are RIR **registration** country CIDR sets. Registration
  country is not IP geolocation; do not present them as geoip location data.
- `asn` is the aggregate registered-ASN list only; per-ASN prefix sets are not
  distributed in this build.
