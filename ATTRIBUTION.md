# Attribution

Build: `20270101-35797df122daaa64` (snapshot generated 2027-01-01T22:21:04Z). This distribution
contains only MIT / CC0-1.0 upstream data listed below.

## Sources actually distributed

- Domain List Community by v2fly contributors (MIT) — v2fly/domain-list-community @ a54b319844636541ebe75d7b0d35cf390cd631a6, license MIT (geosite rule sets, geosite.dat)
- ipverse/country-ip-blocks (CC0-1.0) — ipverse/country-ip-blocks @ 69be18f77c1e71c7875682ed4cd3702bb324109a, license CC0-1.0 (rir-country CIDR sets)
- ipverse/as-metadata (CC0-1.0) — ipverse/as-metadata @ 88e788704a02e73521e64e092fc576ba3fd24787, license CC0-1.0 (asn registration list)

License texts: `licenses/v2fly-LICENSE` (MIT), `licenses/ipverse-CC0-LICENSE` (CC0-1.0).

## Semantics

- `geosite` labels follow v2fly/domain-list-community canonical labels. Attribute
  variants keep the canonical label in `catalog/geosite.json`; distributed filenames
  replace `@` with `-at-` and `!` with `not-` (e.g. `google@cn` -> `google-at-cn`,
  `geolocation-!cn` -> `geolocation-not-cn`).
- `rir-country` sets are RIR **registration** country CIDR sets. Registration
  country is not IP geolocation; do not present them as geoip location data.
- `asn` is the aggregate registered-ASN list only; per-ASN prefix sets are not
  distributed in this build.
