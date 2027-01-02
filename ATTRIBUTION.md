# Attribution

Build: `20270102-a44bb2a0cd79d8a3` (snapshot generated 2027-01-02T00:10:08Z, updated 2027-01-02). This distribution
contains only MIT / CC0-1.0 / WTFPL upstream data listed below.

## Sources actually distributed

- Domain List Community by v2fly contributors (MIT) — v2fly/domain-list-community @ 6b562c47662274fd1c274e0ff6add469d31e3d14, license MIT (geosite rule sets, geosite.dat)
- dnsmasq-china-list by Felix Yan and contributors (WTFPL) — felixonmars/dnsmasq-china-list @ 1353593db277f38fc4fad54ead95b9671183c342, license WTFPL (china-list category only; updated 2027-01-02)
- ipverse/country-ip-blocks (CC0-1.0) — ipverse/country-ip-blocks @ fb7e0ec0b31775074eb1c5c6e663561a657ce99c, license CC0-1.0 (rir-country CIDR sets)
- ipverse/as-metadata (CC0-1.0) — ipverse/as-metadata @ 9559136c58f952ffdb49409b60df0b61d646746a, license CC0-1.0 (asn registration list)

License texts: `licenses/v2fly-LICENSE` (MIT), `licenses/ipverse-CC0-LICENSE` (CC0-1.0), `licenses/felixonmars-WTFPL-LICENSE` (WTFPL).

## Semantics

- `china-list` is the standalone felixonmars/dnsmasq-china-list category (WTFPL, domain_suffix semantics from dnsmasq `server=/domain/` entries; accelerated-domains + google + apple conf files). It is not merged into `cn` or `geolocation-cn`, which remain v2fly-only.
- `geosite` labels follow v2fly/domain-list-community canonical labels. Attribute
  variants keep the canonical label in `catalog/geosite.json`; distributed filenames
  replace `@` with `-at-` and `!` with `not-` (e.g. `google@cn` -> `google-at-cn`,
  `geolocation-!cn` -> `geolocation-not-cn`).
- `rir-country` sets are RIR **registration** country CIDR sets. Registration
  country is not IP geolocation; do not present them as geoip location data.
- `asn` is the aggregate registered-ASN list only; per-ASN prefix sets are not
  distributed in this build.
