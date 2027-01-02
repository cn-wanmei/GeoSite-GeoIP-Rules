#!/usr/bin/env python3
"""Build and gate the public dist tree (layout v2 + 5 fixes).

Input is the internal client products rendered by
tools/build_internal_clients.py from the approved internal-production
snapshot (v2fly MIT + ipverse CC0-1.0 + felixonmars
dnsmasq-china-list WTFPL + DB-IP Country Lite CC BY 4.0 +
Loyalsoldier/geoip GEOIP service sets CC-BY-SA-4.0/GPL-3.0 with
MaxMind GeoLite2 attribution). This tool
is the public export boundary approved by the user on 2027-01-02
(china-list stage C; DB-IP geoip-country task 4; google-cn/apple-cn
补齐, same day; GEOIP cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter 全链纳入,
same day):

- Only MIT/CC0/WTFPL/CC-BY-4.0/CC-BY-SA-4.0+GPL-3.0 allowlisted
  sources may be
  distributed. The china-list (domain_suffix) and google-cn /
  apple-cn (domain/full exact, MetaCubeX meta-rules-dat equivalent)
  categories are standalone felixonmars data, never merged into
  cn/geolocation-cn or google/apple, and are optional: snapshots
  predating them (old Source/Database pins) still build, but a
  felixonmars-category file without the declared WTFPL source fails
  the gate. When the source is declared, all three categories must
  be present with per-client identical counts and exact value sets
  (gate decodes geosite.dat and compares every text client). Likewise geoip-country is standalone DB-IP IP-geolocation
  data, optional for old pins, and every distributed format carries
  the CC BY 4.0 attribution (file headers where the format allows
  comments; catalog/ATTRIBUTION.md/attribution.json/README/manifest
  everywhere). The snapshot
  manifest itself stays public_export=false / publication_target=
  internal (it is an internal artifact); distribution scope is
  asserted here, source by source, fail-closed.
- Distributed clients: mihomo, sing-box, egern, surge, loon, v2ray,
  xray, quantumult-x (dist dir quantumultx/, layout isomorphic to
  loon/; official sample verified 2027-01-02 and the user's
  real-device check passed the same day, full matrix pending, not
  labelled tested) and shadowrocket (dist dir shadowrocket/,
  layout isomorphic to loon/: shadowrocket/<namespace>/
  <category>.list). Shadowrocket has no official public
  rule-syntax documentation; its line forms follow the user's
  real-device format sample (2027-01-02: DOMAIN/DOMAIN-SUFFIX/
  DOMAIN-KEYWORD, IP-CIDR/IP-ASN with no-resolve, no policy
  field), with IP-CIDR6,<cidr>,no-resolve as the consistent
  public community rule-set convention (evidence graded in
  docs/SHADOWROCKET_QUANTUMULTX_EVIDENCE_20270102.md; IPv6
  real-device spot check still pending, not labelled tested).
  Code-layer inclusion only in this change: the next unified
  dist publish carries shadowrocket/; no dist publish here.
- network-registration-country and asn-origin-* namespaces are never
  distributed; rir-country keeps RIR *registration* semantics and is
  never presented as IP geolocation, while geoip-country is DB-IP
  *geolocation* country -- the two namespaces/directories/catalogs
  are strictly separate. geoip.dat (task 5, user-approved
  2027-01-02, docs/GEOIP_DAT.md) ships beside geosite.dat for
  mihomo/v2ray/xray and contains *only* DB-IP geoip-country
  categories (uppercase alpha-2, ZZ kept, no private/lan/service);
  V2Ray/Xray also keep the explicit geoip-country ip fragments.
- geoip-service/{cloudflare,cloudfront,facebook,fastly,google,netflix,private,telegram,tor,twitter} are standalone
  Loyalsoldier/geoip service prefix sets (CC-BY-SA-4.0 AND
  GPL-3.0-only, scope not divided upstream, plus MaxMind GeoLite2
  attribution/EULA obligations), optional for old pins, never
  merged into geoip-country/rir-country and never presented as
  country data, and never written into geoip.dat. Only the latest
  upstream version is distributed; superseded versions are
  destroyed within 30 days (see ATTRIBUTION.md); V2Ray/Xray use
  explicit ip fragments.
- Surge DOMAIN-SET derived files are not distributed in this build
  (the surge README states this); only RULE-SET .list files ship.
- Attribute variant filenames replace "@" with "-at-" and "!" with
  "not-" (google@cn -> google-at-cn, geolocation-!cn ->
  geolocation-not-cn); canonical labels live in catalog/*.json, which
  is an index only and explicitly not a subscription file. Variant
  semantics (sing A+C derivation, 2027-01-02; sing data itself stays
  review-isolated and is never read here): label@a is exactly the
  subset of label rules whose v2fly rule_attributes contain a (the
  geosite.dat attribute-filter semantics), derived in the IR layer;
  legacy exact-set variants label@a+b are retained alongside. The
  canonical gate re-proves both from canonical entries per build.
- Text headers are re-written for distribution; internal-only markers
  must not survive (the gate reverse-scans the whole tree).

The gate runs as part of every build (and standalone via --gate-only):
manifest/sha256sums coverage and hashes, catalog subset, alias
mapping, per-client included+excluded reconciliation against the
internal product manifests, and the reverse scan. Any gate failure
exits non-zero and nothing may be published from that tree.
"""
from __future__ import annotations

import argparse
import collections
import datetime
import hashlib
import json
import pathlib
import re
import shutil
import sys

CLIENTS = ["mihomo", "sing-box", "egern", "surge", "loon",
           "quantumult-x", "shadowrocket", "v2ray", "xray"]
# Dist directory per client (path layout fixed 2027-01-02):
# quantumult-x ships under quantumultx/ and shadowrocket under
# shadowrocket/, both isomorphic to loon/.
DIST_DIR = {client: client for client in CLIENTS}
DIST_DIR["quantumult-x"] = "quantumultx"
RAW = "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist"
# Optional third-party mirror of the same public files; branch
# references are cached up to ~12h, tag references are fixed.
JSDELIVR = "https://cdn.jsdelivr.net/gh/cn-wanmei/GeoSite-GeoIP-Rules@dist"

# Public-export allowlist: source_id -> the only license accepted.
# Snapshot sources outside this map (e.g. sing review data) fail the
# build before any file is written.
ALLOWED_SOURCES = {
    "geosite.v2fly.domain-list-community": "MIT",
    "geosite.felixonmars.dnsmasq-china-list": "WTFPL",
    "geoip.ipverse.as-ip-blocks": "CC0-1.0",
    "geoip.ipverse.as-metadata": "CC0-1.0",
    "geoip.ipverse.country-ip-blocks": "CC0-1.0",
    "geoip.ipverse.geo-ip-blocks": "CC0-1.0",
    "geoip.dbip.lite": "CC-BY-4.0",
    "geoip.loyalsoldier.geoip": "CC-BY-SA-4.0 AND GPL-3.0-only",
}
DBIP_SOURCE_ID = "geoip.dbip.lite"
DBIP_ATTRIBUTION = "IP Geolocation by DB-IP — https://db-ip.com"
LOYAL_SOURCE_ID = "geoip.loyalsoldier.geoip"
LOYAL_ATTRIBUTION = (
    "GeoIP service prefix sets by Loyalsoldier/geoip "
    "(CC-BY-SA-4.0 / GPL-3.0); This product includes GeoLite2 data "
    "created by MaxMind, available from https://www.maxmind.com.")
LOYAL_CATEGORIES = ("cloudflare", "cloudfront", "facebook", "fastly", "google", "netflix", "private", "telegram", "tor", "twitter")
CHINA_LIST_SOURCE_ID = "geosite.felixonmars.dnsmasq-china-list"
CHINA_LIST_LABEL = "china-list"
# felixonmars label -> pinned matcher (google-cn/apple-cn exact/full).
FELIXONMARS_LABEL_MATCHERS = {
    "china-list": "domain_suffix",
    "google-cn": "domain",
    "apple-cn": "domain",
}
# Sources whose data actually appears in the dist tree. The WTFPL
# china-list source is distributed when present but not required, so
# builds from pins predating it keep working until the pin upgrade.
DISTRIBUTED_SOURCES = (
    "geosite.v2fly.domain-list-community",
    "geoip.ipverse.as-metadata",
    "geoip.ipverse.country-ip-blocks",
)
OPTIONAL_DISTRIBUTED_SOURCES = (CHINA_LIST_SOURCE_ID, DBIP_SOURCE_ID,
                                LOYAL_SOURCE_ID)
PUBLIC_EXPORT_SCOPE = (
    "MIT/CC0/WTFPL/CC-BY-4.0/CC-BY-SA-4.0+GPL-3.0: v2fly geosite + "
    "ipverse country-ip-blocks + ipverse as-metadata + felixonmars "
    "dnsmasq-china-list (china-list/google-cn/apple-cn) + DB-IP "
    "Country Lite (geoip-country + geoip.dat, CC BY 4.0 "
    "attribution) + "
    "Loyalsoldier/geoip GEOIP service sets "
    "(geoip-service/cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter, "
    "CC-BY-SA-4.0/GPL-3.0 + MaxMind attribution, latest only)"
)

HEADER_SRC = {
    "geosite": "# source: v2fly/domain-list-community (MIT)",
    "china-list": "# source: felixonmars/dnsmasq-china-list (WTFPL); "
                  "standalone china-list/google-cn/apple-cn categories, "
                  "not merged into cn/geolocation-cn or google/apple",
    "geosite-dat": "# source: v2fly/domain-list-community (MIT)",
    "rir-country": "# source: ipverse/country-ip-blocks (CC0-1.0); "
                   "RIR registration country, not IP geolocation",
    "geoip-country": "# source: DB-IP Country Lite (CC BY 4.0); "
                     "IP geolocation country, not RIR registration\n"
                     "# attribution: IP Geolocation by DB-IP — "
                     "https://db-ip.com",
    "geoip-service": "# source: Loyalsoldier/geoip GEOIP service "
                     "sets (CC-BY-SA-4.0 / GPL-3.0); service prefix "
                     "sets, not country data\n"
                     "# attribution: GeoIP service prefix sets by "
                     "Loyalsoldier/geoip (CC-BY-SA-4.0 / GPL-3.0); "
                     "This product includes GeoLite2 data created "
                     "by MaxMind, available from "
                     "https://www.maxmind.com.",
    "asn": "# source: ipverse/as-metadata (CC0-1.0); "
           "ASN registration list",
}


def stem(label: str) -> str:
    """Distributed filename stem for a canonical label."""
    return label.replace("@", "-at-").replace("!", "not-")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def exclusion_reason(client: str, entry: dict) -> str | None:
    """Why an internal product file is not distributed, or None.

    Anything neither mapped nor excluded here is a hard error, so a
    renderer change can never silently add or drop distributed files.
    """
    top = entry["namespace"].split("/")[0]
    fmt = entry["format"]
    if top == "network-registration-country":
        return "network-registration-country is not distributed"
    if top.startswith("asn-origin"):
        return "asn-origin sets are not distributed"
    if fmt == "surge-domain-set-research":
        return "Surge DOMAIN-SET is not distributed in this build"
    if fmt in ("plain-mirror", "sha256sum"):
        return f"{fmt} sidecar/mirror is not distributed"
    if client in ("v2ray", "xray") and fmt == "routing-rule-fragment-json" \
            and top not in ("geoip-country", "geoip-service"):
        return ("v2ray/xray distribute geosite.dat plus geoip-country/"
                "geoip-service ip fragments only")
    return None


def map_path(client: str, entry: dict):
    """Return (type, label, dist_rel_path) or None when excluded."""
    if exclusion_reason(client, entry) is not None:
        return None
    path, ns, fmt = entry["path"], entry["namespace"], entry["format"]
    top = ns.split("/")[0]
    if client == "mihomo":
        if path == "geosite.dat":
            return ("geosite-dat", None, "mihomo/geosite.dat")
        if path == "geoip.dat" and fmt == "geoip-dat" \
                and ns == "geoip-country":
            return ("geoip-dat", None, "mihomo/geoip.dat")
        if top == "asn-registration":
            return ("asn", "asn-registration",
                    "mihomo/asn/classical/asn-registration.yaml")
        if top == "geosite" and "/" in ns:
            label = ns.split("/", 1)[1]
            if fmt == "classical-yaml":
                return ("geosite", label,
                        f"mihomo/geosite/classical/{stem(label)}.yaml")
            if fmt == "domain-yaml":
                return ("geosite", label,
                        f"mihomo/geosite/domain/{stem(label)}.yaml")
            if fmt == "domain-mrs":
                return ("geosite", label,
                        f"mihomo/geosite/domain/{stem(label)}.mrs")
        if top in ("rir-country", "geoip-country", "geoip-service"):
            cc = ns.split("/", 1)[1].lower()
            if fmt == "classical-yaml":
                return (top, cc, f"mihomo/{top}/classical/{cc}.yaml")
            if fmt == "ipcidr-yaml":
                return (top, cc, f"mihomo/{top}/ipcidr/{cc}.yaml")
            if fmt == "ipcidr-mrs":
                return (top, cc, f"mihomo/{top}/ipcidr/{cc}.mrs")
    if client == "sing-box":
        if top in ("geosite", "rir-country", "geoip-country",
                   "geoip-service"):
            label = ns.split("/", 1)[1]
            name = stem(label) if top == "geosite" else label.lower()
            if fmt == "source-json-v1":
                layer, ext = "source", "json"
            elif fmt == "binary-srs":
                layer, ext = "binary", "srs"
            else:
                return None
            return (top, label if top == "geosite" else name,
                    f"sing-box/{top}/{layer}/{name}.{ext}")
    if client == "egern":
        if top == "asn-registration":
            return ("asn", "asn-registration",
                    "egern/asn/asn-set/asn-registration.yaml")
        if top == "geosite":
            label = ns.split("/", 1)[1]
            m = re.match(
                r".+\.(domain_set|domain_suffix_set|domain_keyword_set"
                r"|domain_regex_set)\.yaml$", path)
            if m:
                layer = m.group(1).replace("_", "-")
                return ("geosite", label,
                        f"egern/geosite/{layer}/{stem(label)}.yaml")
        if top in ("rir-country", "geoip-country", "geoip-service"):
            cc = ns.split("/", 1)[1].lower()
            m = re.match(r".+\.(ip_cidr_set|ip_cidr6_set)\.yaml$", path)
            if m:
                layer = m.group(1).replace("_", "-")
                return (top, cc, f"egern/{top}/{layer}/{cc}.yaml")
    if client in ("surge", "loon", "quantumult-x", "shadowrocket"):
        if fmt != f"{client}-list-research":
            return None
        if client == "surge":
            base = "surge"
            geosite_dir, rir_dir, asn_dst = (
                "surge/geosite/rule-set", "surge/rir-country/rule-set",
                "surge/asn/rule-set/asn-registration.list")
        else:
            # loon/, quantumultx/ and shadowrocket/ share one
            # layout (fixed 2027-01-02): <dir>/geosite/<stem>.list,
            # <dir>/rir-country/<cc>.list, <dir>/asn/*.list.
            base = DIST_DIR[client]
            geosite_dir = f"{base}/geosite"
            rir_dir = f"{base}/rir-country"
            asn_dst = f"{base}/asn/asn-registration.list"
        if top == "asn-registration":
            return ("asn", "asn-registration", asn_dst)
        if top == "geosite":
            label = ns.split("/", 1)[1]
            return ("geosite", label,
                    f"{geosite_dir}/{stem(label)}.list")
        if top in ("rir-country", "geoip-country", "geoip-service"):
            cc = ns.split("/", 1)[1].lower()
            dst = (f"surge/{top}/rule-set/{cc}.list"
                   if client == "surge"
                   else f"{DIST_DIR[client]}/{top}/{cc}.list")
            return (top, cc, dst)
    if client in ("v2ray", "xray"):
        if path == "geosite.dat":
            return ("geosite-dat", None, f"{client}/geosite.dat")
        if path == "geoip.dat" and fmt == "geoip-dat" \
                and ns == "geoip-country":
            return ("geoip-dat", None, f"{client}/geoip.dat")
        if top in ("geoip-country", "geoip-service") \
                and fmt == "routing-rule-fragment-json":
            cc = ns.split("/", 1)[1].lower()
            return (top, cc, f"{client}/{top}/{cc}.json")
    return None


def assert_public_export_allowlist(snapshot: dict) -> dict:
    """Fail closed unless every snapshot source is
    MIT/CC0/WTFPL/CC-BY-4.0/CC-BY-SA+GPL approved. Required
    distributed sources must be present; china-list, DB-IP
    geoip-country and Loyalsoldier geoip-service are optional
    (see DISTRIBUTED_SOURCES) but, when present, must carry their
    license/attribution evidence."""
    if snapshot.get("snapshot_kind") != "internal-production":
        raise ValueError(
            "snapshot_kind must be internal-production, got "
            f"{snapshot.get('snapshot_kind')!r}; merged/review snapshots "
            "must never reach distribution")
    if snapshot.get("public_export") is not False:
        raise ValueError("snapshot manifest must keep public_export=false "
                         "(internal artifact; scope is asserted here)")
    if snapshot.get("publication_target") != "internal":
        raise ValueError("snapshot publication_target must be internal")
    sources = {}
    for source in snapshot.get("sources", []):
        sid = source.get("source_id")
        if sid not in ALLOWED_SOURCES:
            raise ValueError(
                f"source is not in the public-export "
                f"allowlist: {sid!r}")
        if source.get("license") != ALLOWED_SOURCES[sid]:
            raise ValueError(
                f"source {sid} license must be {ALLOWED_SOURCES[sid]}, "
                f"got {source.get('license')!r}")
        if source.get("license_status") != "approved":
            raise ValueError(
                f"source {sid} license_status must be approved, got "
                f"{source.get('license_status')!r}")
        if sid == CHINA_LIST_SOURCE_ID and (
                not source.get("upstream_repository")
                or not source.get("upstream_commit")):
            raise ValueError(
                "china-list source needs upstream_repository and "
                "upstream_commit for attribution")
        if sid == DBIP_SOURCE_ID and (
                not source.get("upstream_repository")
                or not source.get("upstream_release")
                or source.get("attribution_text") != DBIP_ATTRIBUTION):
            raise ValueError(
                "DB-IP source needs upstream_repository, "
                "upstream_release and the exact CC BY 4.0 attribution "
                f"text {DBIP_ATTRIBUTION!r}")
        if sid == LOYAL_SOURCE_ID and (
                not source.get("upstream_repository")
                or not source.get("upstream_release")
                or not source.get("upstream_commit")
                or source.get("attribution_text") != LOYAL_ATTRIBUTION):
            raise ValueError(
                "Loyalsoldier source needs upstream_repository, "
                "upstream_release, upstream_commit and the exact "
                "CC-BY-SA/GPL + MaxMind attribution text "
                f"{LOYAL_ATTRIBUTION!r}")
        sources[sid] = source
    missing = [sid for sid in DISTRIBUTED_SOURCES if sid not in sources]
    if missing:
        raise ValueError(f"distributed sources missing from snapshot: "
                         f"{missing}")
    return sources


def transform_text(data: bytes, typ: str, build_id: str,
                   updated: str, label: str | None = None) -> bytes:
    """Replace the internal-only header block with a public header.
    build_id is deliberately NOT written to file headers (Claude
    review 2027-01-02): it lives only in manifest.json, so a weekly
    rebuild with unchanged data does not churn every file.
    felixonmars-category files carry the felixonmars/WTFPL source
    line, never the v2fly/MIT one."""
    text = data.decode("utf-8")
    lines = text.split("\n")
    if lines and "INTERNAL ONLY" in lines[0]:
        i = 0
        while i < len(lines) and lines[i].startswith("#"):
            i += 1
        header_src = (HEADER_SRC["china-list"]
                      if label in FELIXONMARS_LABEL_MATCHERS
                      else HEADER_SRC[typ])
        header = ["# GeoSite-GeoIP-Rules",
                  f"# updated={updated}",
                  header_src,
                  f"# attribution: {RAW}/ATTRIBUTION.md"]
        lines = header + lines[i:]
        text = "\n".join(lines)
    elif typ in ("geoip-country", "geoip-service"):
        # Headerless formats (egern *_set yaml): CC BY 4.0 /
        # CC-BY-SA+GPL+MaxMind attribution must still ride the
        # file itself.
        header = ["# GeoSite-GeoIP-Rules",
                  f"# updated={updated}",
                  HEADER_SRC[typ],
                  f"# attribution: {RAW}/ATTRIBUTION.md"]
        text = "\n".join(header + lines)
    return text.encode("utf-8")


GENERAL = {"private", "adblock", "adguard", "easylist", "easyprivacy",
           "greatfire", "gfw", "malware", "phishing", "cryptominers",
           "tracking", "cn"}


def category(base: str) -> str:
    if base.startswith("category-"):
        return "categories"
    if base.startswith(("geolocation-", "tld-")) \
            or base in ("cn", *FELIXONMARS_LABEL_MATCHERS):
        return "regions"
    if base in GENERAL:
        return "general"
    return "services"


def aggregate_client_values(records) -> dict:
    """Per (type, label, client) rule count for catalog/README.

    Most clients ship the same values in several formats (e.g. mihomo
    classical + domain + mrs, sing-box json + srs), so the count is
    the largest single file. Egern instead partitions one label by
    matcher across disjoint *_set files (domain / domain_suffix /
    domain_regex, ip_cidr / ip_cidr6), so its count is the sum;
    taking the max understated e.g. geolocation-cn as 8,784 instead
    of 8,856 and linked the 3-rule domain-regex-set file.
    """
    vals = {}
    for record in records:
        if record["label"] is None:
            continue
        key = (record["type"], record["label"], record["client"])
        if record["client"] == "egern":
            vals[key] = vals.get(key, 0) + record["values"]
        else:
            vals[key] = max(vals.get(key, 0), record["values"])
    return vals


def regex_unsupported_entries(records, client: str,
                              canonical_sets=None) -> list:
    """Per-category domain_regex drops for surge/loon/quantumult-x/
    shadowrocket/mihomo-derived.

    The internal renderer reports unsupported canonical *records*
    once, attributed to the attribute-variant namespace (378 regex
    records in 52 namespaces for the 2027-01-02 snapshot).  That
    does not reconcile per distributed file: the same regex value
    is also absent from the base-label file (e.g. geosite/cn and
    geosite/cn@cn both omit the same 3 regex values), so per-file
    accounting rendered + unsupported = canonical category count
    needs 68 entries / 425 drops.  Derive them from the dist
    records themselves: canonical category count is the egern
    split-set sum (disjoint matcher partitions), rendered is the
    client's own file (surge/loon/quantumultx/shadowrocket .list,
    mihomo domain .yaml).
    """
    canonical = {}
    rendered = {}
    for record in records:
        if record["type"] != "geosite" or record["label"] is None:
            continue
        label = record["label"]
        if record["client"] == "egern":
            canonical[label] = canonical.get(label, 0) + record["values"]
        if client in ("surge", "loon", "quantumult-x",
                       "shadowrocket") \
                and record["client"] == client:
            rendered[label] = record["values"]
        if client == "mihomo" and record["client"] == "mihomo" \
                and record["path"].startswith("mihomo/geosite/domain/") \
                and record["path"].endswith(".yaml"):
            rendered[label] = record["values"]
    entries = []
    for label in sorted(canonical):
        dropped = canonical[label] - rendered.get(label, 0)
        if dropped < 0:
            raise ValueError(
                f"{client} geosite/{label} rendered "
                f"{rendered.get(label, 0)} exceeds canonical "
                f"{canonical[label]}")
        if dropped == 0:
            continue
        # Actual values from canonical IR (never count-only): the
        # gate asserts reported set == canonical set per namespace.
        canon_values = (canonical_sets or {}).get(f"geosite/{label}", set())
        if client == "mihomo":
            for matcher in ("domain_keyword", "domain_regex"):
                values = sorted(v for m, v in canon_values if m == matcher)
                if not values:
                    continue
                entries.append({
                    "capability_status": "derived-lossy",
                    "derived_scope": "mihomo-derived-mrs",
                    "matcher": matcher,
                    "namespace": f"geosite/{stem(label)}",
                    "reason": "derived domain/ipcidr (.mrs) format "
                              "cannot express keyword/regex; kept in "
                              "classical main product",
                    "record_count": len(values),
                    "values": values,
                })
            if canonical_sets is None:
                entries.append({
                    "capability_status": "derived-lossy",
                    "derived_scope": "mihomo-derived-mrs",
                    "matcher": "domain_regex",
                    "namespace": f"geosite/{stem(label)}",
                    "reason": "derived domain/ipcidr (.mrs) format "
                              "cannot express regex; kept in classical "
                              "main product",
                    "record_count": dropped,
                    "values": [],
                })
        else:
            values = sorted(v for m, v in canon_values
                            if m == "domain_regex")
            if canonical_sets is not None and len(values) != dropped:
                raise ValueError(
                    f"{client} geosite/{label} canonical regex count "
                    f"{len(values)} != rendered drop {dropped}")
            entries.append({
                "capability_status": "unsupported-report",
                "matcher": "domain_regex",
                "namespace": f"geosite/{stem(label)}",
                "reason": ("no domain-regex form in the user's "
                           "real-device Shadowrocket format sample "
                           "(2027-01-02) and no official public "
                           "rule-syntax documentation; counted in "
                           "unsupported-report with actual values, "
                           "never silently dropped"
                           if client == "shadowrocket" else
                           "client documents no domain-regex rule "
                           "type (official docs, 2027-01-01); counted "
                           "in unsupported-report with actual values, "
                           "never silently dropped"),
                "record_count": dropped,
                "values": values,
            })
    return entries


def load_product_manifests(internal_dir: pathlib.Path, build_id: str):
    manifests = {}
    for client in CLIENTS:
        pm = json.loads((internal_dir / client
                         / "product-manifest.json").read_text())
        if pm.get("build_id") != build_id:
            raise ValueError(
                f"{client} product-manifest build_id "
                f"{pm.get('build_id')!r} != snapshot build_id {build_id!r}")
        if pm.get("public_export") is not False:
            raise ValueError(f"{client} product-manifest must be an "
                             "internal product (public_export=false)")
        if pm.get("file_count") != len(pm["files"]):
            raise ValueError(f"{client} product-manifest file_count "
                             "does not match files[]")
        if pm.get("total_values") != sum(f["value_count"]
                                         for f in pm["files"]):
            raise ValueError(f"{client} product-manifest total_values "
                             "does not match files[]")
        manifests[client] = pm
    return manifests


def plan_records(manifests: dict):
    """Map every internal file to dist or a named exclusion."""
    records, excluded = [], collections.Counter()
    for client in CLIENTS:
        for entry in manifests[client]["files"]:
            mapped = map_path(client, entry)
            if mapped is None:
                reason = exclusion_reason(client, entry)
                if reason is None:
                    raise ValueError(
                        f"unmapped internal file (renderer drift?): "
                        f"{client} {entry['path']} "
                        f"namespace={entry['namespace']} "
                        f"format={entry['format']}")
                excluded[(client, entry["namespace"].split("/")[0],
                          entry["format"])] += 1
                continue
            typ, label, dst_rel = mapped
            records.append(dict(client=client, type=typ, label=label,
                                src=entry["path"], path=dst_rel,
                                values=entry["value_count"],
                                format=entry["format"],
                                sha256=entry["sha256"]))
    paths = [r["path"] for r in records]
    if len(paths) != len(set(paths)):
        dupes = [p for p, n in collections.Counter(paths).items() if n > 1]
        raise ValueError(f"dist path collisions: {dupes[:5]}")
    return records, excluded


def build(internal_dir: pathlib.Path, snapshot_manifest: pathlib.Path,
          snapshot_root: pathlib.Path, output_dir: pathlib.Path,
          rules_commit: str, updated: str, tag: str | None) -> dict:
    snapshot = json.loads(snapshot_manifest.read_text())
    sources = assert_public_export_allowlist(snapshot)
    has_china_list = CHINA_LIST_SOURCE_ID in sources
    has_geoip_country = DBIP_SOURCE_ID in sources
    has_geoip_service = LOYAL_SOURCE_ID in sources
    build_id = snapshot["build_id"]
    manifests = load_product_manifests(internal_dir, build_id)
    records, excluded = plan_records(manifests)

    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)

    for record in records:
        src = internal_dir / record["client"] / record["src"]
        data = src.read_bytes()
        if sha256_bytes(data) != record["sha256"]:
            raise ValueError(f"source sha256 mismatch: "
                             f"{record['client']} {record['src']}")
        if src.suffix in (".yaml", ".list"):
            data = transform_text(data, record["type"], build_id,
                                  updated, label=record["label"])
        dst = output_dir / record["path"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)

    # Unsupported reports, scoped to distributed namespaces only.
    # domain_regex entries are re-derived per distributed category
    # file (see regex_unsupported_entries) so that, for every
    # category, rendered + unsupported = canonical category count;
    # the internal per-record attribution (378) understated the
    # per-file drops (425 across base + attribute-variant files).
    regex_unsupported = {}
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from dist_canonical_gate import canonical_namespaces
    _ir, canonical = canonical_namespaces(snapshot_manifest)
    for client in CLIENTS:
        report = json.loads((internal_dir / client
                             / "unsupported-report.json").read_text())
        entries = []
        if client in ("surge", "loon", "quantumult-x",
                       "shadowrocket", "mihomo"):
            regex_entries = regex_unsupported_entries(records, client,
                                                  canonical)
            regex_unsupported[client] = sum(
                e["record_count"] for e in regex_entries
                if e["matcher"] == "domain_regex")
            entries.extend(regex_entries)
        for entry in report["entries"]:
            ns = entry.get("namespace") or ""
            if entry.get("matcher") == "domain_regex" and client in (
                    "surge", "loon", "quantumult-x", "shadowrocket",
                    "mihomo"):
                continue  # replaced by per-category entries above
            if client == "mihomo" and entry.get("derived_scope") \
                    == "mihomo-derived-mrs":
                continue  # replaced above, with actual values
            if ns.startswith(("network-registration-country",
                              "asn-origin")):
                continue
            if entry.get("matcher") in ("asn-origin-prefix",
                                        "country-metadata"):
                continue
            if entry.get("derived_scope") == "surge-domain-set":
                continue  # DOMAIN-SET not distributed in this build
            entry = dict(entry)
            if ns.startswith("geosite/"):
                entry["namespace"] = "geosite/" + stem(ns.split("/", 1)[1])
            entry["reason"] = (
                entry.get("reason", "")
                .replace("official-docs review ", "official docs, ")
                .replace("in stage 1; data stays in the snapshot",
                         "in this distribution"))
            entries.append(entry)
        out = {"client": client,
               "public_export": True,
               "note": "Matchers/values not representable in this "
                       "client's distributed formats; scoped to "
                       "distributed namespaces (geosite, rir-country, "
                       "geoip-country, geoip-service, asn). "
                       "domain_regex entries are per "
                       "distributed category file (base and "
                       "attribute-variant files counted separately), "
                       "so rendered + unsupported = canonical "
                       "category count for every category. Entries "
                       "with derived_scope describe a derived format "
                       "only; the main product still carries those "
                       "values losslessly.",
               "entries": entries}
        path = (output_dir / DIST_DIR[client]
                / "meta/unsupported-report.json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(out, ensure_ascii=False, indent=2)
                        + "\n")

    # Catalog (index only, explicitly not a subscription).
    by_key = collections.defaultdict(lambda: collections.defaultdict(list))
    for record in records:
        if record["label"] is None:
            continue
        by_key[(record["type"], record["label"])][record["client"]].append(
            record["path"])
    vals = aggregate_client_values(records)
    for clients in by_key.values():
        for client in clients:
            clients[client] = sorted(clients[client])

    def catalog_doc(typ, entries, note):
        return {"catalog": typ, "updated": updated,
                "notice": "Index only - NOT a subscription file. Do not "
                          "add this URL as a rule subscription; "
                          "subscribe to the per-client rule files listed "
                          "in each entry. "
                          "此文件仅为索引，不是订阅文件，请勿作为规则订阅添加。",
                "note": note, "entry_count": len(entries),
                "entries": entries}

    geo_entries = []
    for (typ, label), clients in sorted(by_key.items()):
        if typ != "geosite":
            continue
        base, _, attrs = label.partition("@")
        clients = {c: list(p) for c, p in clients.items()}
        for client in ("mihomo", "v2ray", "xray"):
            clients.setdefault(client, []).append(f"{client}/geosite.dat")
        geo_entries.append({
            "label": label, "base_label": base,
            "filename_stem": stem(label),
            "aliases": (["geolocation-not-cn"]
                        if label == "geolocation-!cn" else []),
            "category": category(base),
            "attributes": attrs.split("+") if attrs else [],
            "source": ("felixonmars/dnsmasq-china-list"
                       if label in FELIXONMARS_LABEL_MATCHERS
                       else "v2fly/domain-list-community"),
            "license": ("WTFPL" if label in FELIXONMARS_LABEL_MATCHERS
                        else "MIT"),
            "rule_count": vals.get(("geosite", label, "sing-box"), 0),
            "client_rule_counts": {
                c: vals[("geosite", label, c)] for c in CLIENTS
                if ("geosite", label, c) in vals},
            "updated": updated,
            "clients": {c: clients[c] for c in CLIENTS if c in clients}})

    rir_entries = []
    for (typ, cc), clients in sorted(by_key.items()):
        if typ != "rir-country":
            continue
        rir_entries.append({
            "label": cc, "filename_stem": cc, "category": "regions",
            "attributes": [],
            "semantics": "RIR registration country (not IP geolocation)",
            "source": "ipverse/country-ip-blocks", "license": "CC0-1.0",
            "rule_count": vals.get(("rir-country", cc, "sing-box"), 0),
            "client_rule_counts": {
                c: vals[("rir-country", cc, c)] for c in CLIENTS
                if ("rir-country", cc, c) in vals},
            "updated": updated,
            "clients": {c: clients[c] for c in CLIENTS if c in clients}})

    geoip_entries = []
    for (typ, cc), clients in sorted(by_key.items()):
        if typ != "geoip-country":
            continue
        clients = {c: list(paths) for c, paths in clients.items()}
        for client in ("mihomo", "v2ray", "xray"):
            clients.setdefault(client, []).append(
                f"{client}/geoip.dat")
        geoip_entries.append({
            "label": cc, "filename_stem": cc, "category": "regions",
            "attributes": [],
            "semantics": "IP geolocation country (DB-IP Country Lite; "
                         "not RIR registration)",
            "source": "DB-IP Country Lite", "license": "CC-BY-4.0",
            "attribution": DBIP_ATTRIBUTION,
            "attribution_url": "https://db-ip.com",
            "rule_count": vals.get(("geoip-country", cc, "sing-box"), 0),
            "client_rule_counts": {
                c: vals[("geoip-country", cc, c)] for c in CLIENTS
                if ("geoip-country", cc, c) in vals},
            "updated": updated,
            "clients": {c: clients[c] for c in CLIENTS if c in clients},
            "unsupported_clients": [c for c in CLIENTS
                                    if c not in clients]})

    service_entries = []
    for (typ, label), clients in sorted(by_key.items()):
        if typ != "geoip-service":
            continue
        service_entries.append({
            "label": label, "filename_stem": label,
            "category": "services",
            "attributes": [],
            "semantics": "service-prefix (Loyalsoldier/geoip GEOIP "
                         "service prefix set; not country data, "
                         "not RIR registration, not DB-IP "
                         "geolocation)",
            "source": "Loyalsoldier/geoip",
            "license": "CC-BY-SA-4.0 AND GPL-3.0-only",
            "attribution": LOYAL_ATTRIBUTION,
            "attribution_url": "https://www.maxmind.com",
            "rule_count": vals.get(("geoip-service", label,
                                    "sing-box"), 0),
            "client_rule_counts": {
                c: vals[("geoip-service", label, c)] for c in CLIENTS
                if ("geoip-service", label, c) in vals},
            "updated": updated,
            "clients": {c: clients[c] for c in CLIENTS
                        if c in clients},
            "unsupported_clients": [c for c in CLIENTS
                                    if c not in clients]})

    asn_clients = by_key[("asn", "asn-registration")]
    asn_entries = [{
        "label": "asn-registration", "filename_stem": "asn-registration",
        "category": "general", "attributes": [],
        "semantics": "Aggregate list of registered ASNs (not per-ASN "
                     "prefix sets)",
        "source": "ipverse/as-metadata", "license": "CC0-1.0",
        "rule_count": vals.get(("asn", "asn-registration", "mihomo"), 0),
        "updated": updated,
        "clients": {c: asn_clients[c] for c in CLIENTS
                    if c in asn_clients},
        "unsupported_clients": [c for c in CLIENTS
                                if c not in asn_clients]}]

    (output_dir / "catalog").mkdir()
    catalogs = {
        "geosite": catalog_doc(
            "geosite", geo_entries,
            "label is the canonical v2fly label (may contain @/!); "
            "filename_stem is the distributed filename stem "
            "(@ -> -at-, ! -> not-). geolocation-!cn is distributed as "
            "geolocation-not-cn. category is a heuristic grouping for "
            "browsing only (category-* -> categories; "
            "geolocation-*/tld-*/cn/china-list/google-cn/apple-cn "
            "-> regions; a small general set; else services). "
            "china-list/google-cn/apple-cn, when present, are "
            "felixonmars/dnsmasq-china-list (WTFPL), standalone and "
            "not merged into cn/geolocation-cn or google/apple "
            "(google-cn/apple-cn are domain/full exact, "
            "MetaCubeX-equivalent); all other labels are v2fly (MIT). rule_count is the sing-box source count; "
            "surge/loon/quantumultx/shadowrocket omit "
            "domain_regex values (see "
            "meta/unsupported-report.json). mihomo/v2ray/xray "
            "geosite.dat contains all categories."),
        "rir-country": catalog_doc(
            "rir-country", rir_entries,
            "RIR registration country CIDR sets; registration "
            "semantics, not IP geolocation."),
        "geoip-country": catalog_doc(
            "geoip-country", geoip_entries,
            "DB-IP Country Lite IP geolocation country CIDR sets "
            "(CC BY 4.0). " + DBIP_ATTRIBUTION + ". Geolocation "
            "semantics, strictly separate from rir-country "
            "registration sets; ZZ is DB-IP unknown/reserved. "
            "rule_count is the sing-box source count; every "
            "distributed client renders the same canonical CIDRs "
            "(see meta/unsupported-report.json for derived-format "
            "limits). mihomo/v2ray/xray geoip.dat contains exactly "
            "these DB-IP categories (uppercase alpha-2, ZZ = "
            "unknown/reserved; no rir-country, no geoip-service, "
            "no private/lan) with a .sha256sum sidecar; binary "
            "format carries no comment header, so CC BY 4.0 "
            "attribution rides this catalog, ATTRIBUTION.md, "
            "attribution.json, README/RULESETS and manifest.json."),
        "geoip-service": catalog_doc(
            "geoip-service", service_entries,
            "Loyalsoldier/geoip GEOIP service prefix sets "
            "cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter (CC-BY-SA-4.0 AND "
            "GPL-3.0-only). " + LOYAL_ATTRIBUTION + " Service "
            "semantics, strictly separate from geoip-country "
            "geolocation and rir-country registration; latest "
            "upstream version only, superseded versions destroyed "
            "within 30 days. rule_count is the sing-box source "
            "count; every distributed client renders the same "
            "canonical CIDRs."),
        "asn": catalog_doc(
            "asn", asn_entries,
            "Only the aggregate ASN registration list is distributed; "
            "per-ASN prefix sets are not."),
    }
    for name, doc in catalogs.items():
        (output_dir / f"catalog/{name}.json").write_text(
            json.dumps(doc, ensure_ascii=False, indent=1) + "\n")

    # Licenses, attribution, root README.
    (output_dir / "licenses").mkdir()
    shutil.copyfile(snapshot_root / "licenses/v2fly-LICENSE",
                    output_dir / "licenses/v2fly-LICENSE")
    shutil.copyfile(
        snapshot_root / "licenses/ipverse-country-ip-blocks-LICENSE",
        output_dir / "licenses/ipverse-CC0-LICENSE")
    if has_china_list:
        # WTFPL license text must ship with china-list; accept the
        # snapshot license-file naming variants, fail closed if the
        # Database snapshot carries none of them.
        china_license = next(
            (snapshot_root / "licenses" / name for name in (
                "china-list-LICENSE",
                "felixonmars-LICENSE",
                "felixonmars-dnsmasq-china-list-LICENSE",
                "dnsmasq-china-list-LICENSE")
             if (snapshot_root / "licenses" / name).is_file()), None)
        if china_license is None:
            raise ValueError(
                "china-list source present but no felixonmars license "
                "file under snapshot licenses/ (expected "
                "china-list-LICENSE or felixonmars-LICENSE)")
        shutil.copyfile(
            china_license,
            output_dir / "licenses/felixonmars-WTFPL-LICENSE")
    if has_geoip_country:
        # CC BY 4.0 legalcode must ship with geoip-country.
        dbip_license = next(
            (snapshot_root / "licenses" / name for name in (
                "dbip-CC-BY-4.0-LICENSE", "dbip-LICENSE",
                "DBIP-LICENSE")
             if (snapshot_root / "licenses" / name).is_file()), None)
        if dbip_license is None:
            raise ValueError(
                "DB-IP source present but no CC BY 4.0 license file "
                "under snapshot licenses/ (expected "
                "dbip-CC-BY-4.0-LICENSE)")
        shutil.copyfile(
            dbip_license,
            output_dir / "licenses/dbip-CC-BY-4.0-LICENSE")

    if has_geoip_service:
        # CC-BY-SA-4.0 and GPL-3.0 texts must both ship with
        # geoip-service (dual license, scope not divided upstream).
        for snapshot_name, dist_name in (
                ("loyalsoldier-CC-BY-SA-4.0-LICENSE",
                 "loyalsoldier-CC-BY-SA-4.0-LICENSE"),
                ("loyalsoldier-GPL-3.0-LICENSE",
                 "loyalsoldier-GPL-3.0-LICENSE")):
            license_path = snapshot_root / "licenses" / snapshot_name
            if not license_path.is_file():
                raise ValueError(
                    "Loyalsoldier source present but license file "
                    f"missing under snapshot licenses/: {snapshot_name}")
            shutil.copyfile(license_path,
                            output_dir / "licenses" / dist_name)

    def src_line(sid):
        s = sources[sid]
        pin = s.get("upstream_commit") or s.get("upstream_release")
        return (f"- {s.get('attribution_text') or sid} — "
                f"{s['upstream_repository']} "
                f"@ {pin}, license {s['license']}")

    china_attribution = (
        f"{src_line(CHINA_LIST_SOURCE_ID)} (china-list/google-cn/apple-cn categories only; "
        f"updated {updated})\n" if has_china_list else "")
    china_license_line = (
        ", `licenses/felixonmars-WTFPL-LICENSE` (WTFPL)"
        if has_china_list else "")
    geoip_attribution = (
        f"{src_line(DBIP_SOURCE_ID)} (geoip-country CIDR sets and "
        f"geoip.dat only; "
        f"release {sources[DBIP_SOURCE_ID]['upstream_release']}, "
        f"updated {updated})\n" if has_geoip_country else "")
    geoip_license_line = (
        ", `licenses/dbip-CC-BY-4.0-LICENSE` (CC BY 4.0)"
        if has_geoip_country else "")
    geoip_semantics = (
        "- `geoip-country` sets are DB-IP **IP geolocation** country "
        "CIDR sets (CC BY 4.0): " + DBIP_ATTRIBUTION + ". They are "
        "strictly separate from `rir-country` registration sets; "
        "`zz` is DB-IP unknown/reserved. `mihomo/geoip.dat`, "
        "`v2ray/geoip.dat` and `xray/geoip.dat` (identical bytes, "
        "`.sha256sum` sidecars) contain exactly these DB-IP "
        "categories and nothing else -- no registration country, "
        "no geoip-service, no private/lan category; the binary "
        "format has no comment header, so this file, "
        "`attribution.json`, `catalog/geoip-country.json`, the "
        "client README/RULESETS and `manifest.json` carry the "
        "CC BY 4.0 attribution. V2Ray/Xray also keep explicit "
        "`ip` routing fragments.\n"
        if has_geoip_country else "")
    service_attribution = (
        f"{src_line(LOYAL_SOURCE_ID)} (geoip-service "
        f"cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter CIDR sets only; release "
        f"{sources[LOYAL_SOURCE_ID]['upstream_release']}, updated "
        f"{updated}; latest version only, superseded versions "
        f"destroyed within 30 days)\n"
        if has_geoip_service else "")
    service_license_line = (
        ", `licenses/loyalsoldier-CC-BY-SA-4.0-LICENSE` "
        "(CC-BY-SA-4.0), `licenses/loyalsoldier-GPL-3.0-LICENSE` "
        "(GPL-3.0)" if has_geoip_service else "")
    service_semantics = (
        "- `geoip-service/cloudflare|cloudfront|facebook|fastly|google|netflix|private|telegram|tor|twitter` sets are "
        "Loyalsoldier/geoip **service prefix** CIDR sets "
        "(CC-BY-SA-4.0 AND GPL-3.0-only; the upstream repository "
        "ships both license texts without dividing code/data "
        "scope, so both are carried): " + LOYAL_ATTRIBUTION + " "
        "They derive in part from MaxMind GeoLite2 data (ASN-based "
        "selection; google/telegram also merge the services' "
        "official feeds upstream) and are strictly separate from "
        "`geoip-country` geolocation and `rir-country` "
        "registration. Only the latest upstream version is "
        "distributed; superseded versions stop being distributed "
        "and are destroyed within 30 days (MaxMind GeoLite EULA "
        "obligation); downstream redistribution carries the same "
        "attribution/share-alike/30-day obligations. "
        "geoip-service is never written into geoip.dat (DB-IP "
        "categories only); V2Ray/Xray use explicit `ip` routing "
        "fragments.\n" if has_geoip_service else "")
    china_semantics = (
        "- `china-list` / `google-cn` / `apple-cn` are standalone "
        "felixonmars/dnsmasq-china-list categories (WTFPL): "
        "china-list is domain_suffix (accelerated-domains.conf); "
        "google-cn (google.china.conf) and apple-cn "
        "(apple.china.conf) are domain/full exact, equivalent to "
        "MetaCubeX meta-rules-dat `full:` compilation and "
        "deliberately narrower than dnsmasq suffix semantics. "
        "None is merged into `cn`/`geolocation-cn` or "
        "`google`/`apple`, which remain v2fly-only.\n"
        if has_china_list else "")
    (output_dir / "ATTRIBUTION.md").write_text(f"""# Attribution

Snapshot generated {snapshot['generated_at']}, updated {updated} (build_id: see manifest.json). This distribution
contains only MIT / CC0-1.0 / WTFPL / CC-BY-4.0 / CC-BY-SA-4.0+GPL-3.0 upstream data listed below.

## Sources actually distributed

{src_line('geosite.v2fly.domain-list-community')} (geosite rule sets, geosite.dat)
{china_attribution}{geoip_attribution}{service_attribution}{src_line('geoip.ipverse.country-ip-blocks')} (rir-country CIDR sets)
{src_line('geoip.ipverse.as-metadata')} (asn registration list)

License texts: `licenses/v2fly-LICENSE` (MIT), `licenses/ipverse-CC0-LICENSE` (CC0-1.0){china_license_line}{geoip_license_line}{service_license_line}.

## Semantics

{china_semantics}{geoip_semantics}{service_semantics}- `geosite` labels follow v2fly/domain-list-community canonical labels. Attribute
  variants keep the canonical label in `catalog/geosite.json`; distributed filenames
  replace `@` with `-at-` and `!` with `not-` (e.g. `google@cn` -> `google-at-cn`,
  `geolocation-!cn` -> `geolocation-not-cn`).
- `rir-country` sets are RIR **registration** country CIDR sets. Registration
  country is not IP geolocation; do not present them as geoip location data.
- `asn` is the aggregate registered-ASN list only; per-ASN prefix sets are not
  distributed in this build.
""")

    attribution_doc = {
        "updated": updated,
        "notice": "Machine-readable attribution for every distributed "
                  "source. Index only - NOT a subscription file.",
        "sources": [
            {"source_id": sid,
             "repository": sources[sid].get("upstream_repository"),
             "commit": sources[sid].get("upstream_commit"),
             "release": sources[sid].get("upstream_release"),
             "license": sources[sid]["license"],
             "attribution_text": sources[sid].get("attribution_text"),
             "attribution_url": sources[sid].get("attribution_url")}
            for sid in DISTRIBUTED_SOURCES
            + tuple(s for s in OPTIONAL_DISTRIBUTED_SOURCES
                    if s in sources)],
        "obligations": (
            ([{"source_id": DBIP_SOURCE_ID, "license": "CC-BY-4.0",
               "attribution": DBIP_ATTRIBUTION,
               "attribution_url": "https://db-ip.com",
               "applies_to": "geoip-country/ + mihomo/geoip.dat + "
                             "v2ray/geoip.dat + xray/geoip.dat",
               "license_file": "licenses/dbip-CC-BY-4.0-LICENSE"}]
             if has_geoip_country else [])
            + ([{"source_id": LOYAL_SOURCE_ID,
                 "license": "CC-BY-SA-4.0 AND GPL-3.0-only",
                 "attribution": LOYAL_ATTRIBUTION,
                 "attribution_url": "https://www.maxmind.com",
                 "applies_to": "geoip-service/",
                 "license_files": [
                     "licenses/loyalsoldier-CC-BY-SA-4.0-LICENSE",
                     "licenses/loyalsoldier-GPL-3.0-LICENSE"],
                 "retention": "latest version only; superseded "
                              "versions destroyed within 30 days"}]
               if has_geoip_service else [])),
    }
    (output_dir / "attribution.json").write_text(
        json.dumps(attribution_doc, ensure_ascii=False, indent=1) + "\n")

    tag_line = (f"Fixed version: replace `dist` with tag `{tag}` in any "
                f"Raw URL.\n" if tag else "")
    geoip_readme = (
        f" `geoip-country` category: DB-IP Country Lite (CC BY 4.0) "
        f"release {sources[DBIP_SOURCE_ID]['upstream_release']}, "
        f"updated {updated}; IP geolocation country, separate from "
        f"`rir-country` registration; `mihomo/geoip.dat`, "
        f"`v2ray/geoip.dat`, `xray/geoip.dat` contain exactly "
        f"these DB-IP categories. {DBIP_ATTRIBUTION}."
        if has_geoip_country else "")
    service_readme = (
        f" `geoip-service` category: Loyalsoldier/geoip GEOIP "
        f"service sets cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter "
        f"(CC-BY-SA-4.0 / GPL-3.0) release "
        f"{sources[LOYAL_SOURCE_ID]['upstream_release']}, updated "
        f"{updated}; service prefix sets, separate from "
        f"`geoip-country`/`rir-country`; latest version only, "
        f"superseded versions destroyed within 30 days. "
        f"{LOYAL_ATTRIBUTION}"
        if has_geoip_service else "")
    china_readme = (
        f" `china-list`/`google-cn`/`apple-cn` categories: "
        f"felixonmars/dnsmasq-china-list (WTFPL) @ "
        f"{sources[CHINA_LIST_SOURCE_ID]['upstream_commit']}, "
        f"updated {updated}; standalone (google-cn/apple-cn "
        f"domain/full exact, MetaCubeX-equivalent), not merged into "
        f"`cn`/`geolocation-cn` or `google`/`apple`."
        if has_china_list else "")
    (output_dir / "README.md").write_text(f"""# GeoSite-GeoIP-Rules — dist

Generated rule sets for Mihomo, sing-box, Egern, Surge, Loon,
Quantumult X, Shadowrocket, V2Ray and Xray.
Updated {updated} (build_id: see manifest.json). Sources: v2fly/domain-list-community (MIT),
ipverse (CC0-1.0){", felixonmars/dnsmasq-china-list (WTFPL)" if has_china_list else ""}{", DB-IP Country Lite (CC BY 4.0)" if has_geoip_country else ""}{", Loyalsoldier/geoip GEOIP service sets (CC-BY-SA-4.0 / GPL-3.0)" if has_geoip_service else ""}; see `ATTRIBUTION.md` and `attribution.json`.{china_readme}{geoip_readme}{service_readme}

- Per-client quick start and format notes: `<client>/README.md`
- Full rule-set list per client: `<client>/RULESETS.md`
- Machine-readable index (not a subscription): `catalog/geosite.json`,
  `catalog/rir-country.json`, `catalog/geoip-country.json`,
  `catalog/geoip-service.json`, `catalog/asn.json`
- File hashes and sizes: `manifest.json`, `sha256sums.txt`

Raw URL base: `{RAW}/`
jsDelivr mirror (optional): `{JSDELIVR}/` + same path. Branch mirror
references are cached up to ~12 hours, so after a weekly release the
mirror may lag; tag references are fixed. Raw + `sha256sums.txt` win
on any mismatch. Copy-ready per-client examples and FAQ: repository
README (main branch) and `<client>/README.md` quick start below.
{tag_line}
`rir-country` is RIR registration country, not IP geolocation; `geoip-country`
is DB-IP IP geolocation country (CC BY 4.0, {DBIP_ATTRIBUTION}); `geoip-service`
is Loyalsoldier/geoip service prefix sets cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter
(CC-BY-SA-4.0 / GPL-3.0; {LOYAL_ATTRIBUTION}). Attribute variant
filenames replace `@` with `-at-` and `!` with `not-` (`google@cn` ->
`google-at-cn`, `geolocation-!cn` -> `geolocation-not-cn`); canonical labels are
in the catalog.
""")

    # Per-client README (quick start + common table + summary) and
    # RULESETS.md (full table).
    dat_values = next(r["values"] for r in records
                      if r["path"] == "v2ray/geosite.dat")
    geoip_dat_record = next(
        (r for r in records if r["path"] == "v2ray/geoip.dat"), None)
    geoip_dat_values = (geoip_dat_record["values"]
                        if geoip_dat_record else 0)
    base_count = len({e["base_label"] for e in geo_entries})
    surge_regex = regex_unsupported.get("surge", 0)
    loon_regex = regex_unsupported.get("loon", 0)
    qx_regex = regex_unsupported.get("quantumult-x", 0)
    sr_regex = regex_unsupported.get("shadowrocket", 0)
    format_notes = {
        "mihomo": (
            "`geosite/classical/*.yaml` 与 `rir-country/classical/*.yaml`、"
            "`geoip-country/classical/*.yaml`（DB-IP 地理位置国家，"
            "CC BY 4.0）、`geoip-service/classical/*.yaml`"
            "（Loyalsoldier GEOIP 服务集十类，CC-BY-SA-4.0/GPL-3.0，含 MaxMind 署名）、"
            "`asn/classical/asn-registration.yaml` 为 classical behavior 的 "
            "rule-provider payload；`geosite/domain/*.yaml|*.mrs` 为 domain "
            "behavior（.mrs 为二进制）；`rir-country/ipcidr/*.yaml|*.mrs`、"
            "`geoip-country/ipcidr/*.yaml|*.mrs`、"
            "`geoip-service/ipcidr/*.yaml|*.mrs` "
            "为 ipcidr behavior。`geosite.dat` 为 Mihomo geosite 数据文件；"
            "`geoip.dat` 为 DB-IP 地理位置国家数据文件（CC BY 4.0，"
            "仅 geoip-country 类别、无 private/lan/服务集，"
            "须 `geodata-mode: true` + `geox-url.geoip` + "
            "`GEOIP,<CC>,<policy>` 引用，见快速使用注释）。"
            "domain/ipcidr 派生集不含 keyword/regex/ASN 等不可表示值，"
            "明细见 `meta/unsupported-report.json`。",
            "rule-providers:\n  google:\n    type: http\n"
            "    behavior: classical\n    format: yaml\n"
            f"    url: \"{RAW}/mihomo/geosite/classical/google.yaml\"\n"
            "    path: ./ruleset/google.yaml\n    interval: 86400\n"
            "  cn:\n    type: http\n    behavior: ipcidr\n"
            "    format: mrs\n"
            f"    url: \"{RAW}/mihomo/rir-country/ipcidr/cn.mrs\"\n"
            "    path: ./ruleset/cn.mrs\n    interval: 86400\n"
            "  china-list:\n    type: http\n"
            "    behavior: classical\n    format: yaml\n"
            f"    url: \"{RAW}/mihomo/geosite/classical/china-list.yaml\"\n"
            "    path: ./ruleset/china-list.yaml\n    interval: 86400\n"
            "rules:\n  - RULE-SET,google,PROXY\n"
            "  - RULE-SET,china-list,DIRECT\n"
            "  - RULE-SET,cn,DIRECT,no-resolve\n"
            "# geoip-country/cn（DB-IP 地理位置，CC BY 4.0）同理引用 "
            "mihomo/geoip-country/ipcidr/cn.mrs\n"
            "# geoip-service/google: mihomo/geoip-service/ipcidr/"
            "google.mrs（Loyalsoldier，CC-BY-SA-4.0/GPL-3.0）\n"
            "# geoip.dat（DB-IP 地理位置国家，CC BY 4.0；与 geosite.dat 并列，"
            "二选一不要与同类别 RULE-SET 重复叠加）：\n"
            "# geodata-mode: true\n"
            "# geox-url:\n"
            f"#   geoip: \"{RAW}/mihomo/geoip.dat\"\n"
            f"#   geosite: \"{RAW}/mihomo/geosite.dat\"\n"
            "# rules:\n"
            "#   - GEOIP,CN,DIRECT,no-resolve\n"
            "# 注意：本 geoip.dat 只有 DB-IP 国家类别（含 ZZ 未知），"
            "无 private/lan/google 等类别；原配置若引用这些 GEOIP 类别，"
            "切换前须改用显式 CIDR/rule-provider 或保留原来源。"),
        "sing-box": (
            "`geosite|rir-country|geoip-country|geoip-service/source/*.json` 为 rule-set source"
            "（version 1 JSON），`binary/*.srs` 为编译后的二进制 "
            "rule-set，推荐订阅 .srs。proxy/direct 须替换为已有 outbound "
            "tag；download_detour 在 1.14 已弃用，须经代理下载时按官方 "
            "文档用 http_client。sing-box 无 ASN matcher，本构建"
            "不分发 asn 集（见 `meta/unsupported-report.json`）。",
            "{\"route\": {\"rule_set\": [\n"
            "  {\"type\": \"remote\", \"tag\": \"google\", "
            "\"format\": \"binary\", \"update_interval\": \"1d\",\n"
            f"   \"url\": \"{RAW}/sing-box/geosite/binary/google.srs\"}},\n"
            "  {\"type\": \"remote\", \"tag\": \"china-list\", "
            "\"format\": \"binary\", \"update_interval\": \"1d\",\n"
            f"   \"url\": \"{RAW}/sing-box/geosite/binary/china-list.srs\"}},\n"
            "  {\"type\": \"remote\", \"tag\": \"rir-cn\", "
            "\"format\": \"binary\", \"update_interval\": \"1d\",\n"
            f"   \"url\": \"{RAW}/sing-box/rir-country/binary/cn.srs\"}}\n"
            "], \"rules\": [\n"
            "  {\"rule_set\": \"google\", \"outbound\": \"proxy\"},\n"
            "  {\"rule_set\": \"china-list\", \"outbound\": \"direct\"},\n"
            "  {\"rule_set\": \"rir-cn\", \"outbound\": \"direct\"}]}}"
            "\n# geoip-country/cn: sing-box/geoip-country/binary/cn.srs"
            "（DB-IP，CC BY 4.0）"
            "\n# geoip-service/google: sing-box/geoip-service/binary/"
            "google.srs（Loyalsoldier，CC-BY-SA-4.0/GPL-3.0）"),
        "egern": (
            "按 matcher 拆分：`geosite/domain-set`（精确域名）、"
            "`domain-suffix-set`（后缀）、`domain-regex-set`（正则），"
            "`rir-country/ip-cidr-set`、`geoip-country/ip-cidr-set`、"
            "`geoip-service/ip-cidr-set`（IPv4）"
            "与对应 `ip-cidr6-set`（IPv6），"
            "`asn/asn-set/asn-registration.yaml`。同一类别可能同时有多个 "
            "set 文件，需分别引用（只引 suffix 会漏精确/正则条目，完整引用见"
            "下方常用表）；无对应 matcher 值的类别不出该 set 文件。"
            "rule_set 的 match/policy/update_interval 为官方记载字段；"
            "集文件内 *_set 格式官方未记载，属 research，未标 tested。",
            "rules:\n"
            "  - rule_set:\n"
            f"      match: \"{RAW}/egern/geosite/domain-suffix-set/google.yaml\"\n"
            "      policy: Proxy\n      update_interval: 86400\n"
            "  - rule_set:\n"
            f"      match: \"{RAW}/egern/geosite/domain-suffix-set/china-list.yaml\"\n"
            "      policy: DIRECT\n      update_interval: 86400\n"
            "  - rule_set:\n"
            f"      match: \"{RAW}/egern/rir-country/ip-cidr-set/cn.yaml\"\n"
            "      policy: DIRECT\n      update_interval: 86400\n"
            "  - rule_set:\n"
            f"      match: \"{RAW}/egern/rir-country/ip-cidr6-set/cn.yaml\"\n"
            "      policy: DIRECT\n      update_interval: 86400\n"
            "# geoip-country/cn: egern/geoip-country/ip-cidr-set/cn.yaml"
            " + ip-cidr6-set/cn.yaml（DB-IP，CC BY 4.0）\n"
            "# geoip-service/google: egern/geoip-service/ip-cidr-set/"
            "google.yaml + ip-cidr6-set/google.yaml"
            "（Loyalsoldier，CC-BY-SA-4.0/GPL-3.0）"),
        "surge": (
            "`geosite/rule-set/*.list`、`rir-country/rule-set/*.list`、"
            "`geoip-country/rule-set/*.list`（DB-IP 地理位置国家，"
            "CC BY 4.0）、`geoip-service/rule-set/*.list`"
            "（Loyalsoldier GEOIP 服务集，CC-BY-SA-4.0/GPL-3.0）、"
            "`asn/rule-set/asn-registration.list` 为 RULE-SET 文件"
            "（逐行规则、无 policy）。Surge 无 DOMAIN-REGEX 类型，"
            f"domain_regex 值不入集（共 {surge_regex} 条，见 "
            "`meta/unsupported-report.json`）。本构建未包含 DOMAIN-SET "
            "派生文件；同一文件不得兼作 RULE-SET 与 DOMAIN-SET。",
            "[Rule]\n"
            f"RULE-SET,{RAW}/surge/geosite/rule-set/google.list,Proxy,"
            "update-interval=86400\n"
            f"RULE-SET,{RAW}/surge/geosite/rule-set/china-list.list,"
            "DIRECT,update-interval=86400\n"
            f"RULE-SET,{RAW}/surge/rir-country/rule-set/cn.list,DIRECT,"
            "no-resolve,update-interval=86400\n"
            f"# geoip-country/cn: RULE-SET,{RAW}/surge/geoip-country/"
            "rule-set/cn.list,DIRECT,no-resolve（DB-IP，CC BY 4.0）\n"
            f"# geoip-service/google: RULE-SET,{RAW}/surge/"
            "geoip-service/rule-set/google.list,PROXY,no-resolve"
            "（Loyalsoldier，CC-BY-SA-4.0/GPL-3.0）"),
        "loon": (
            "`geosite/*.list`、`rir-country/*.list`、`geoip-country/*.list`、"
            "`geoip-service/*.list`（Loyalsoldier GEOIP 服务集，"
            "CC-BY-SA-4.0/GPL-3.0）、"
            "`asn/asn-registration.list` 为远程规则文件（逐行规则、"
            "无 policy）。Loon 无 domain-regex 形态，domain_regex 值"
            f"不入集（共 {loon_regex} 条，见 "
            "`meta/unsupported-report.json`）。",
            "[Remote Rule]\n"
            f"{RAW}/loon/geosite/google.list,PROXY\n"
            f"{RAW}/loon/geosite/china-list.list,DIRECT\n"
            f"{RAW}/loon/rir-country/cn.list,DIRECT\n"
            f"# geoip-country/cn: {RAW}/loon/geoip-country/cn.list,DIRECT"
            "（DB-IP，CC BY 4.0）\n"
            f"# geoip-service/google: {RAW}/loon/geoip-service/"
            "google.list,PROXY（Loyalsoldier，CC-BY-SA-4.0/GPL-3.0）"),
        "quantumult-x": (
            "`geosite/*.list`、`rir-country/*.list`、"
            "`geoip-country/*.list`（DB-IP 地理位置国家，CC BY 4.0）、"
            "`geoip-service/*.list`（Loyalsoldier GEOIP 服务集，"
            "CC-BY-SA-4.0/GPL-3.0）、"
            "`asn/asn-registration.list` 为 Quantumult X filter 远程资源"
            "（官方样本 crossutility/Quantumult-X sample.conf v1.9.0 "
            "build 973 / filter.snippet，2027-01-02 复核；App 1.9.1）。"
            "行形态 `host-suffix, example.com, proxy`：小写 "
            "host/host-suffix/host-keyword/ip-cidr/ip6-cidr/ip-asn，"
            "行内 policy 为占位 `proxy`，引用时必须用 `force-policy` "
            "覆盖为你的策略（官方样本：force-policy 存在时文件内 "
            "policy 被忽略）。官方样本无 domain-regex 与 no-resolve "
            f"形态：domain_regex 值不入集（共 {qx_regex} 条，见 "
            "`meta/unsupported-report.json`），IP 行不带 no-resolve，"
            "域名流量可能触发解析。用户真机验证已通过"
            "（2027-01-02）；全量真机矩阵未做，不标 tested。",
            "[filter_remote]\n"
            f"{RAW}/quantumultx/geosite/google.list, tag=google, "
            "force-policy=proxy, enabled=true\n"
            f"{RAW}/quantumultx/rir-country/cn.list, tag=rir-cn, "
            "force-policy=direct, enabled=true\n"
            f"# geoip-country/cn: {RAW}/quantumultx/geoip-country/"
            "cn.list, tag=geoip-cn, force-policy=direct（DB-IP，"
            "CC BY 4.0）\n"
            f"# geoip-service/google: {RAW}/quantumultx/geoip-service/"
            "google.list, tag=geoip-google, force-policy=proxy"
            "（Loyalsoldier，CC-BY-SA-4.0/GPL-3.0）"),
        "shadowrocket": (
            "`geosite/*.list`、`rir-country/*.list`、"
            "`geoip-country/*.list`（DB-IP 地理位置国家，CC BY 4.0）、"
            "`geoip-service/*.list`（Loyalsoldier GEOIP 服务集，"
            "CC-BY-SA-4.0/GPL-3.0）、"
            "`asn/asn-registration.list` 为 Shadowrocket 远程规则集"
            "（RULE-SET 引用，policy 在引用行指定，文件行内无 "
            "policy）。行形态以用户真机格式样本为准（2027-01-02）："
            "`DOMAIN,<域名>`、`DOMAIN-SUFFIX,<域名>`、"
            "`DOMAIN-KEYWORD,<关键词>`、"
            "`IP-CIDR,<IPv4 CIDR>,no-resolve`、"
            "`IP-ASN,<ASN>,no-resolve`；同批 Quantumult X 真机验证"
            "已通过。IPv6 行 `IP-CIDR6,<IPv6 CIDR>,no-resolve` 为"
            "公开社区规则集一致惯例（Shadowrocket 无官方公开规则"
            "语法文档，用户样本未直接含 IPv6 行，证据等级低于真机"
            "样本，待真机抽查 IPv6 类别，不标 tested）。无 "
            "domain-regex 形态：domain_regex 值不入集"
            f"（共 {sr_regex} 条，实际值见 "
            "`meta/unsupported-report.json`，不静默删除）。",
            "[Rule]\n"
            f"RULE-SET,{RAW}/shadowrocket/geosite/google.list,PROXY\n"
            f"RULE-SET,{RAW}/shadowrocket/geosite/china-list.list,"
            "DIRECT\n"
            f"RULE-SET,{RAW}/shadowrocket/rir-country/cn.list,DIRECT\n"
            f"# geoip-country/cn: RULE-SET,{RAW}/shadowrocket/"
            "geoip-country/cn.list,DIRECT（DB-IP，CC BY 4.0）\n"
            f"# geoip-service/google: RULE-SET,{RAW}/shadowrocket/"
            "geoip-service/google.list,PROXY（Loyalsoldier，"
            "CC-BY-SA-4.0/GPL-3.0）\n"
            f"# asn: RULE-SET,{RAW}/shadowrocket/asn/"
            "asn-registration.list,PROXY"),
        "v2ray": (
            f"分发 `geosite.dat`（含全部 {base_count:,} 个 canonical "
            "类别，属性变体以 `geosite:<label>@<attr>` 形式引用，如 "
            "`geosite:google@cn`、`geosite:geolocation-!cn`）与 "
            "`geoip.dat`（仅 DB-IP geoip-country 地理位置国家类别，"
            "CC BY 4.0，以 `geoip:<cc>` 或 `ext:geoip.dat:<cc>` 引用；"
            "无 private/服务集类别）。V2Ray "
            "核心路由无 ASN matcher，本构建不分发 rir-country/asn 集；"
            "`geoip-country/<cc>.json` 为显式 ip 路由片段（DB-IP "
            "地理位置国家，CC BY 4.0）；`geoip-service/<svc>.json` "
            "同为显式 ip 路由片段（Loyalsoldier GEOIP 服务集 "
            "cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter，CC-BY-SA-4.0/GPL-3.0，"
            "含 MaxMind 署名义务，见 ../ATTRIBUTION.md），"
            "geoip-service 不写入 geoip.dat。",
            f"# 1) 下载 geosite.dat 与 geoip.dat 到核心资源目录"
            "（无远程自动更新，更新时重新下载覆盖并重启）：\n"
            f"#    curl -L -o geosite.dat {RAW}/v2ray/geosite.dat\n"
            f"#    curl -L -o geoip.dat {RAW}/v2ray/geoip.dat"
            "  # DB-IP 地理位置国家，CC BY 4.0\n"
            "# 2) routing 中引用类别（proxy/direct 替换为已有 outboundTag）：\n"
            "{\"routing\": {\"rules\": [\n"
            "  {\"type\": \"field\", \"domain\": [\"geosite:google\"], "
            "\"outboundTag\": \"proxy\"},\n"
            "  {\"type\": \"field\", "
            "\"domain\": [\"geosite:china-list\", \"geosite:cn\"], "
            "\"outboundTag\": \"direct\"},\n"
            "  {\"type\": \"field\", \"ip\": [\"geoip:cn\"], "
            "\"outboundTag\": \"direct\"}\n"
            "# geoip:cn 读 geoip.dat 的 CN 类别（DB-IP，CC BY 4.0）；"
            "也可写 ext:geoip.dat:cn。显式片段 geoip-country/cn.json "
            "为同一数据的替代引用，二选一不要重复叠加。\n"
            "# geoip-service/google: 把 geoip-service/google.json 的 "
            "ip 数组并入 field 规则（Loyalsoldier，"
            "CC-BY-SA-4.0/GPL-3.0）\n]}}"),
        "xray": (
            f"分发 `geosite.dat`（含全部 {base_count:,} 个 canonical "
            "类别，属性变体以 `geosite:<label>@<attr>` 形式引用，如 "
            "`geosite:google@cn`、`geosite:geolocation-!cn`）与 "
            "`geoip.dat`（仅 DB-IP geoip-country 地理位置国家类别，"
            "CC BY 4.0，以 `geoip:<cc>` 或 `ext:geoip.dat:<cc>` 引用；"
            "无 private/服务集类别）。Xray "
            "核心路由无 ASN matcher，本构建不分发 rir-country/asn 集；"
            "`geoip-country/<cc>.json` 为显式 ip 路由片段（DB-IP "
            "地理位置国家，CC BY 4.0）；`geoip-service/<svc>.json` "
            "同为显式 ip 路由片段（Loyalsoldier GEOIP 服务集 "
            "cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter，CC-BY-SA-4.0/GPL-3.0，"
            "含 MaxMind 署名义务，见 ../ATTRIBUTION.md），"
            "geoip-service 不写入 geoip.dat。",
            f"# 1) 下载 geosite.dat 与 geoip.dat 到核心资源目录"
            "（无远程自动更新，更新时重新下载覆盖并重启）：\n"
            f"#    curl -L -o geosite.dat {RAW}/xray/geosite.dat\n"
            f"#    curl -L -o geoip.dat {RAW}/xray/geoip.dat"
            "  # DB-IP 地理位置国家，CC BY 4.0\n"
            "# 2) routing 中引用类别（proxy/direct 替换为已有 outboundTag）：\n"
            "{\"routing\": {\"rules\": [\n"
            "  {\"type\": \"field\", \"domain\": [\"geosite:google\"], "
            "\"outboundTag\": \"proxy\"},\n"
            "  {\"type\": \"field\", "
            "\"domain\": [\"geosite:china-list\", \"geosite:cn\"], "
            "\"outboundTag\": \"direct\"},\n"
            "  {\"type\": \"field\", \"ip\": [\"geoip:cn\"], "
            "\"outboundTag\": \"direct\"}\n"
            "# geoip:cn 读 geoip.dat 的 CN 类别（DB-IP，CC BY 4.0）；"
            "也可写 ext:geoip.dat:cn。显式片段 geoip-country/cn.json "
            "为同一数据的替代引用，二选一不要重复叠加。\n"
            "# geoip-service/google: 把 geoip-service/google.json 的 "
            "ip 数组并入 field 规则（Loyalsoldier，"
            "CC-BY-SA-4.0/GPL-3.0）\n]}}"),
    }
    common_geo = ["google", "youtube", "github", "openai", "telegram",
                  "netflix", "category-ads-all", "geolocation-cn",
                  "geolocation-!cn", "china-list", "google-cn",
                  "apple-cn"]
    common_rir = ["cn", "us", "jp", "hk", "tw", "sg"]
    geo_by_label = {e["label"]: e for e in geo_entries}
    rir_by_label = {e["label"]: e for e in rir_entries}
    geoip_by_label = {e["label"]: e for e in geoip_entries}
    service_by_label = {e["label"]: e for e in service_entries}
    client_counts = collections.Counter(r["client"] for r in records)
    client_values = collections.Counter()
    for record in records:
        client_values[record["client"]] += record["values"]

    for client in CLIENTS:
        note, example = format_notes[client]
        rows = []
        if client in ("v2ray", "xray"):
            rows.append(f"| geosite.dat（全部类别） | {dat_values} | "
                        f"`{RAW}/{client}/geosite.dat` |")
            if geoip_dat_values:
                rows.append(
                    f"| geoip.dat（DB-IP 全部国家类别，CC BY 4.0） | "
                    f"{geoip_dat_values} | "
                    f"`{RAW}/{client}/geoip.dat` |")
            for cc in common_rir:
                entry = geoip_by_label.get(cc)
                if entry and client in entry["clients"]:
                    rows.append(
                        f"| geoip-country/{cc} | {entry['rule_count']} | "
                        f"`{RAW}/{entry['clients'][client][0]}` |")
            for svc in LOYAL_CATEGORIES:
                entry = service_by_label.get(svc)
                if entry and client in entry["clients"]:
                    rows.append(
                        f"| geoip-service/{svc} | {entry['rule_count']} | "
                        f"`{RAW}/{entry['clients'][client][0]}` |")
        else:
            for label in common_geo:
                entry = geo_by_label.get(label)
                if not entry or client not in entry["clients"]:
                    continue
                # Egern partitions a label across *_set files; link
                # every part so the row count matches the links.
                paths = (entry["clients"][client] if client == "egern"
                         else entry["clients"][client][:1])
                urls = "<br>".join(f"`{RAW}/{p}`" for p in paths)
                rows.append(
                    f"| geosite/{label} | "
                    f"{entry['client_rule_counts'].get(client, entry['rule_count'])} "
                    f"| {urls} |")
            for cc in common_rir:
                entry = rir_by_label.get(cc)
                if not entry or client not in entry["clients"]:
                    continue
                paths = (entry["clients"][client] if client == "egern"
                         else entry["clients"][client][:1])
                urls = "<br>".join(f"`{RAW}/{p}`" for p in paths)
                count = (entry["client_rule_counts"].get(
                    client, entry["rule_count"])
                    if client == "egern" else entry["rule_count"])
                rows.append(
                    f"| rir-country/{cc} | {count} | {urls} |")
            for cc in common_rir:
                entry = geoip_by_label.get(cc)
                if not entry or client not in entry["clients"]:
                    continue
                paths = (entry["clients"][client] if client == "egern"
                         else entry["clients"][client][:1])
                urls = "<br>".join(f"`{RAW}/{p}`" for p in paths)
                rows.append(
                    f"| geoip-country/{cc} | {entry['rule_count']} | "
                    f"{urls} |")
            for svc in LOYAL_CATEGORIES:
                entry = service_by_label.get(svc)
                if not entry or client not in entry["clients"]:
                    continue
                paths = (entry["clients"][client] if client == "egern"
                         else entry["clients"][client][:1])
                urls = "<br>".join(f"`{RAW}/{pp}`" for pp in paths)
                rows.append(
                    f"| geoip-service/{svc} | {entry['rule_count']} | "
                    f"{urls} |")
            if client in asn_clients:
                rows.append(
                    f"| asn/asn-registration | "
                    f"{asn_entries[0]['rule_count']} | "
                    f"`{RAW}/{asn_clients[client][0]}` |")
        (output_dir / DIST_DIR[client] / "README.md").write_text(f"""# {client} 规则集

更新 {updated}（build_id 见 ../manifest.json）。来源与许可证见 [`../ATTRIBUTION.md`](../ATTRIBUTION.md)。
全量规则集清单见 [`RULESETS.md`](RULESETS.md)；机器可读索引见 `../catalog/`（索引文件不是订阅）。

## 快速使用

```text
{example}
```

## 常用规则集

| 规则集 | 规则数 | Raw URL |
|---|---:|---|
{chr(10).join(rows)}

## 汇总

- 本客户端分发规则文件 {client_counts[client]} 个，值合计 {client_values[client]}（多格式文件重复计数）。
- geosite 类别（含属性变体）{len(geo_entries)} 个；rir-country {len(rir_entries)} 个国家/地区；geoip-country {len(geoip_entries)} 个国家/地区；geoip-service {len(service_entries)} 个服务集（cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter）。
{f"- `china-list`/`google-cn`/`apple-cn` 为 felixonmars/dnsmasq-china-list（WTFPL）独立类别，更新 {updated}，未并入 `cn`/`geolocation-cn` 或 `google`/`apple`；google-cn/apple-cn 为 domain/full 精确匹配（与 MetaCubeX 等量），china-list 为 domain_suffix。" if has_china_list else "- 本构建未包含 `china-list`/`google-cn`/`apple-cn` 类别（snapshot 未含 felixonmars WTFPL 来源）。"}
- 属性变体文件名：`@` -> `-at-`，`!` -> `not-`（如 `google@cn` -> `google-at-cn`，
  `geolocation-!cn` -> `geolocation-not-cn`）；canonical label 见 `../catalog/geosite.json`。
  变体语义：`label@a` 为 label 中属性含 `a` 的全部规则（v2fly MIT 数据派生，
  与 geosite.dat 属性过滤一致）；`label@a+b` 为属性集恰为 {{a, b}} 的精确集合变体。
- `rir-country` 为 RIR 注册国家 CIDR 集，不是 IP 地理位置；`geoip-country` 为 DB-IP
  IP 地理位置国家 CIDR 集（CC BY 4.0，{DBIP_ATTRIBUTION}），与 rir-country 严格分开；
  `geoip-service` 为 Loyalsoldier/geoip GEOIP 服务前缀集（十类，CC-BY-SA-4.0/GPL-3.0，{LOYAL_ATTRIBUTION}），仅分发最新版、旧版 30 天内
  销毁，与 geoip-country/rir-country 严格分开；`asn` 为注册 ASN 汇总表，不是
  per-ASN 前缀集。

## 镜像与更新

- 主通道 Raw：`{RAW}/{DIST_DIR[client]}/...`（`dist` 为滚动最新，周更发布；固定版本把 `dist` 换成 tag）。
- 可选 jsDelivr 镜像：`{JSDELIVR}/{DIST_DIR[client]}/...`（路径不变，`@dist` 可换 `@<tag>`）。分支镜像缓存最长约 12 小时，周更后可能延迟；不一致时以 Raw + `../sha256sums.txt` 为准。第三方 CDN 可用性不作承诺。
- 构建失败不发布，`dist` 保持上一版。`../catalog/*.json` 是索引、不是订阅；`cn`/`geolocation-cn` 为 v2fly 类别，`china-list` 为独立类别、互不包含；`rir-country` 是注册国家、不是地理位置；`geoip-country` 是 DB-IP 地理位置国家（CC BY 4.0）；`geoip-service` 是 Loyalsoldier GEOIP 服务集（CC-BY-SA-4.0/GPL-3.0，含 MaxMind 署名）。
- 报错反馈：到仓库 Issues 用「真机报错」/「规则错误」模板，附客户端、版本、完整链接、预期与实际。

## 格式说明

{note}
""")

        lines = [f"# {client} 全量规则集清单", "",
                 f"更新 {updated}。路径为 dist 相对路径，"
                 f"Raw URL = `{RAW}/` + 路径。"]
        if has_geoip_country:
            lines.append(
                f"`geoip-country` 来源 DB-IP Country Lite"
                f"（CC BY 4.0）release "
                f"{sources[DBIP_SOURCE_ID]['upstream_release']}，"
                f"更新 {updated}；IP 地理位置国家，与 rir-country "
                f"注册国家严格分开。{DBIP_ATTRIBUTION}。")
        if has_geoip_service:
            lines.append(
                f"`geoip-service` 来源 Loyalsoldier/geoip GEOIP "
                f"服务集（CC-BY-SA-4.0 / GPL-3.0）release "
                f"{sources[LOYAL_SOURCE_ID]['upstream_release']}，"
                f"更新 {updated}；cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter "
                f"服务前缀集，与 geoip-country/rir-country 严格"
                f"分开，仅最新版、旧版 30 天内销毁。"
                f"{LOYAL_ATTRIBUTION}")
        if has_china_list:
            lines.append(
                f"`china-list`/`google-cn`/`apple-cn` 来源 felixonmars/dnsmasq-china-list"
                f"（WTFPL）@ "
                f"{sources[CHINA_LIST_SOURCE_ID]['upstream_commit']}，"
                f"更新 {updated}；独立类别，未并入 "
                f"`cn`/`geolocation-cn`。其余 geosite 类别为 "
                f"v2fly/domain-list-community（MIT）。")
        lines.append("")
        if client in ("v2ray", "xray"):
            bases = sorted({e["base_label"] for e in geo_entries})
            lines += [f"`geosite.dat` 含 {len(bases)} 个 canonical 类别"
                      f"（值 {dat_values}），以 `geosite:<label>` 引用；"
                      f"`geoip.dat` 含 DB-IP geoip-country 全部 "
                      f"{len(geoip_entries)} 个国家类别（值 "
                      f"{geoip_dat_values}，CC BY 4.0），以 "
                      f"`geoip:<cc>` / `ext:geoip.dat:<cc>` 引用，"
                      f"无 private/服务集类别。",
                      "", "| 类别 |", "|---|"]
            lines += [f"| {b} |" for b in bases]
            lines += ["", "## geoip-country（DB-IP 地理位置国家，"
                      "CC BY 4.0）", "",
                      "| label | 规则数 | 文件 |", "|---|---:|---|"]
            for entry in geoip_entries:
                if client not in entry["clients"]:
                    continue
                files = "<br>".join(f"`{p}`"
                                    for p in entry["clients"][client])
                lines.append(f"| {entry['label']} | "
                             f"{entry['rule_count']} | {files} |")
            lines += ["", "## geoip-service（Loyalsoldier GEOIP "
                      "服务集，CC-BY-SA-4.0/GPL-3.0）", "",
                      "| label | 规则数 | 文件 |", "|---|---:|---|"]
            for entry in service_entries:
                if client not in entry["clients"]:
                    continue
                files = "<br>".join(f"`{p}`"
                                    for p in entry["clients"][client])
                lines.append(f"| {entry['label']} | "
                             f"{entry['rule_count']} | {files} |")
        else:
            lines += ["## geosite", "", "| label | 规则数 | 文件 |",
                      "|---|---:|---|"]
            for entry in geo_entries:
                if client not in entry["clients"]:
                    continue
                files = "<br>".join(
                    f"`{p}`" for p in entry["clients"][client]
                    if not p.endswith("geosite.dat"))
                lines.append(
                    f"| {entry['label']} | "
                    f"{entry['client_rule_counts'].get(client, entry['rule_count'])} "
                    f"| {files} |")
            if client == "mihomo":
                lines += ["", f"另有 `mihomo/geosite.dat`（全部类别，"
                              f"值 {dat_values}）与 `mihomo/geoip.dat`"
                              f"（DB-IP geoip-country 全部类别，"
                              f"CC BY 4.0，值 {geoip_dat_values}；"
                              f"GEOIP,<CC> 引用，无 private/lan）。"]
            lines += ["", "## rir-country（RIR 注册国家，非地理位置）", "",
                      "| label | 规则数 | 文件 |", "|---|---:|---|"]
            for entry in rir_entries:
                if client not in entry["clients"]:
                    continue
                files = "<br>".join(f"`{p}`"
                                    for p in entry["clients"][client])
                lines.append(f"| {entry['label']} | "
                             f"{entry['rule_count']} | {files} |")
            lines += ["", "## geoip-country（DB-IP 地理位置国家，"
                      "CC BY 4.0）", "",
                      "| label | 规则数 | 文件 |", "|---|---:|---|"]
            for entry in geoip_entries:
                if client not in entry["clients"]:
                    continue
                files = "<br>".join(f"`{p}`"
                                    for p in entry["clients"][client])
                lines.append(f"| {entry['label']} | "
                             f"{entry['rule_count']} | {files} |")
            lines += ["", "## geoip-service（Loyalsoldier GEOIP "
                      "服务集，CC-BY-SA-4.0/GPL-3.0）", "",
                      "| label | 规则数 | 文件 |", "|---|---:|---|"]
            for entry in service_entries:
                if client not in entry["clients"]:
                    continue
                files = "<br>".join(f"`{p}`"
                                    for p in entry["clients"][client])
                lines.append(f"| {entry['label']} | "
                             f"{entry['rule_count']} | {files} |")
            lines += ["", "## asn", ""]
            if client in asn_clients:
                lines.append(
                    f"| asn-registration | {asn_entries[0]['rule_count']} "
                    f"| `{asn_clients[client][0]}` |")
            else:
                lines.append("本客户端无 ASN matcher，不分发 asn 集。")
        (output_dir / DIST_DIR[client] / "RULESETS.md").write_text(
            "\n".join(lines) + "\n")

    # geosite.dat/geoip.dat .sha256sum sidecars (per client).
    for client in ("mihomo", "v2ray", "xray"):
        for dat_name in ("geosite.dat", "geoip.dat"):
            dat_rel = f"{client}/{dat_name}"
            if (output_dir / dat_rel).is_file():
                digest = sha256_bytes(
                    (output_dir / dat_rel).read_bytes())
                (output_dir / f"{dat_rel}.sha256sum").write_text(
                    f"{digest}  {dat_name}\n")

    # Manifest + sha256sums (self-reference handled as documented).
    all_files = sorted(p.relative_to(output_dir).as_posix()
                       for p in output_dir.rglob("*") if p.is_file())
    values_by_path = {r["path"]: r["values"] for r in records}
    manifest_files = []
    for rel in all_files:
        data = (output_dir / rel).read_bytes()
        manifest_files.append({"path": rel, "sha256": sha256_bytes(data),
                               "size_bytes": len(data),
                               "values": values_by_path.get(rel)})
    manifest = {
        "build_id": build_id, "updated": updated,
        "snapshot_generated_at": snapshot["generated_at"],
        "snapshot_manifest_sha256": sha256_bytes(
            snapshot_manifest.read_bytes()),
        "repositories": {
            "cn-wanmei/GeoSite-GeoIP-Source":
                snapshot["source_repository"]["commit_sha"],
            "cn-wanmei/GeoSite-GeoIP-Database":
                snapshot["database_repository"]["commit_sha"],
            "cn-wanmei/GeoSite-GeoIP-Rules": rules_commit},
        "upstream": {
            sid: {"repository": sources[sid]["upstream_repository"],
                  "commit": (sources[sid].get("upstream_commit")
                             or sources[sid].get("upstream_release")),
                  "release": sources[sid].get("upstream_release"),
                  "license": sources[sid]["license"],
                  "attribution_text":
                      sources[sid].get("attribution_text"),
                  "attribution_url":
                      sources[sid].get("attribution_url")}
            for sid in DISTRIBUTED_SOURCES
            + tuple(s for s in OPTIONAL_DISTRIBUTED_SOURCES
                    if s in sources)},
        "public_export_scope": PUBLIC_EXPORT_SCOPE,
        "clients": {c: {"rule_files": client_counts[c],
                        "values": client_values[c]} for c in CLIENTS},
        "file_count": len(all_files) + 2,
        "note": "files[] lists every distributed file except "
                "manifest.json and sha256sums.txt (self-reference); "
                "sha256sums.txt covers manifest.json and all files "
                "except itself.",
        "files": manifest_files,
    }
    if tag:
        manifest["tag"] = tag
        manifest["branch"] = "dist"
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1) + "\n")
    sums = [f"{sha256_bytes((output_dir / rel).read_bytes())}  {rel}"
            for rel in sorted(all_files + ["manifest.json"])]
    (output_dir / "sha256sums.txt").write_text("\n".join(sums) + "\n")

    return {"build_id": build_id, "updated": updated, "tag": tag,
            "records": len(records),
            "client_rule_files": dict(client_counts),
            "client_values": dict(client_values),
            "excluded": {"/".join(k): v
                         for k, v in sorted(excluded.items())},
            "geo_entries": len(geo_entries),
            "rir_entries": len(rir_entries),
            "geoip_country_entries": len(geoip_entries),
            "geoip_service_entries": len(service_entries),
            "geoip_service": (
                {"source": LOYAL_SOURCE_ID,
                 "license": "CC-BY-SA-4.0 AND GPL-3.0-only",
                 "attribution": LOYAL_ATTRIBUTION,
                 "upstream_release":
                     sources[LOYAL_SOURCE_ID]["upstream_release"],
                 "updated": updated,
                 "rule_count": sum(e["rule_count"]
                                   for e in service_entries),
                 "by_category": {
                     svc: vals.get(("geoip-service", svc, "sing-box"), 0)
                     for svc in LOYAL_CATEGORIES}}
                if has_geoip_service else None),
            "geoip_country": (
                {"source": DBIP_SOURCE_ID, "license": "CC-BY-4.0",
                 "attribution": DBIP_ATTRIBUTION,
                 "upstream_release":
                     sources[DBIP_SOURCE_ID]["upstream_release"],
                 "updated": updated,
                 "rule_count": sum(e["rule_count"]
                                   for e in geoip_entries),
                 "cn_rule_count": vals.get(
                     ("geoip-country", "cn", "sing-box"), 0),
                 "geoip_dat": {
                     "paths": [f"{c}/geoip.dat" for c in
                               ("mihomo", "v2ray", "xray")],
                     "categories": len(geoip_entries),
                     "records": geoip_dat_values,
                     "size_bytes": (
                         (output_dir / "v2ray/geoip.dat").stat().st_size
                         if geoip_dat_values else 0),
                     "sha256": (
                         sha256_bytes((output_dir
                                       / "v2ray/geoip.dat").read_bytes())
                         if geoip_dat_values else None)}}
                if has_geoip_country else None),
            **{
                label.replace("-", "_"): (
                    {"source": CHINA_LIST_SOURCE_ID, "license": "WTFPL",
                     "upstream_commit":
                         sources[CHINA_LIST_SOURCE_ID]["upstream_commit"],
                     "updated": updated,
                     "matcher": FELIXONMARS_LABEL_MATCHERS[label],
                     "rule_count": vals.get(
                         ("geosite", label, "sing-box"), 0)}
                    if has_china_list else None)
                for label in FELIXONMARS_LABEL_MATCHERS
            }}


def _felixonmars_value_sets(output_dir, label, matcher):
    """Exact value set per distributed text format for one felixonmars
    category, parsed back from the dist files (逐条对账). Returns
    {client_format: set(values)}; raises on any malformed/widened line
    (e.g. DOMAIN-SUFFIX/host-suffix/+./domain_suffix where exact
    domain is pinned, or vice versa)."""
    sets = {}
    sing = json.loads((output_dir
                       / f"sing-box/geosite/source/{label}.json")
                      .read_text())
    sing_values = set()
    for rule in sing.get("rules", []):
        for key, values in rule.items():
            if key != matcher:
                raise ValueError(
                    f"sing-box {label} matcher {key} != {matcher}")
            sing_values.update(values)
    sets["sing-box"] = sing_values

    classical_prefix = ("DOMAIN," if matcher == "domain"
                        else "DOMAIN-SUFFIX,")
    classical = set()
    for line in (output_dir
                 / f"mihomo/geosite/classical/{label}.yaml"
                 ).read_text().splitlines():
        line = line.strip()
        if line.startswith("- "):
            item = line[2:].strip().strip('"')
            if not item.startswith(classical_prefix):
                raise ValueError(
                    f"mihomo classical {label} widened/malformed: {item}")
            classical.add(item[len(classical_prefix):])
    sets["mihomo-classical"] = classical

    domain_yaml = set()
    for line in (output_dir
                 / f"mihomo/geosite/domain/{label}.yaml"
                 ).read_text().splitlines():
        line = line.strip()
        if line.startswith("- "):
            item = json.loads(line[2:].strip())
            if matcher == "domain":
                if item.startswith("+."):
                    raise ValueError(
                        f"mihomo domain {label} widened to suffix: {item}")
                domain_yaml.add(item)
            else:
                if not item.startswith("+."):
                    raise ValueError(
                        f"mihomo domain {label} lost suffix: {item}")
                domain_yaml.add(item[2:])
    sets["mihomo-domain"] = domain_yaml

    egern_layer = "domain-set" if matcher == "domain" else "domain-suffix-set"
    egern = set()
    for line in (output_dir / f"egern/geosite/{egern_layer}/{label}.yaml"
                 ).read_text().splitlines():
        line = line.strip()
        if line.startswith("- "):
            egern.add(json.loads(line[2:].strip()))
    sets["egern"] = egern

    for client, rel in (("surge", f"surge/geosite/rule-set/{label}.list"),
                        ("loon", f"loon/geosite/{label}.list"),
                        ("shadowrocket",
                         f"shadowrocket/geosite/{label}.list")):
        values = set()
        for line in (output_dir / rel).read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if not line.startswith(classical_prefix):
                raise ValueError(
                    f"{client} {label} widened/malformed: {line}")
            values.add(line[len(classical_prefix):])
        sets[client] = values

    qx_prefix = "host," if matcher == "domain" else "host-suffix,"
    qx = set()
    for line in (output_dir / f"quantumultx/geosite/{label}.list"
                 ).read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        # host, example.com, proxy  (placeholder policy field)
        parts = [part.strip() for part in line.split(",")]
        if len(parts) != 3 or parts[0] + "," != qx_prefix:
            raise ValueError(
                f"quantumult-x {label} widened/malformed: {line}")
        qx.add(parts[1])
    sets["quantumult-x"] = qx
    return sets


def china_list_gate_checks(records, files, by_label, manifest,
                           output_dir, has_china_list):
    """felixonmars专项对账 as (passed, message) pairs for gate().

    With the WTFPL source declared, every distributed client must
    carry china-list/google-cn/apple-cn with one identical rule
    count, exact identical value sets in every text format, the
    pinned matcher (china-list suffix; google-cn/apple-cn exact),
    geosite.dat entries of the same matcher/values, and felixonmars
    attribution; without it, no felixonmars-category artifact may
    exist (orphan WTFPL data fail-closed).
    """
    results = []

    def check(cond, msg):
        results.append((bool(cond), msg))

    labels = list(FELIXONMARS_LABEL_MATCHERS)
    felix_records = [r for r in records
                     if r["type"] == "geosite" and r["label"] in labels]
    felix_files = [f for f in files
                   if any(label in f for label in labels)]
    if has_china_list:
        vals = aggregate_client_values(records)
        for label, matcher in FELIXONMARS_LABEL_MATCHERS.items():
            entry = by_label.get(label, {})
            check(entry.get("source") == "felixonmars/dnsmasq-china-list"
                  and entry.get("license") == "WTFPL"
                  and entry.get("category") == "regions",
                  f"catalog {label} source/license/category is "
                  "felixonmars/WTFPL/regions")
            counts = {c: vals.get(("geosite", label, c))
                      for c in ("mihomo", "sing-box", "egern", "surge",
                                "loon", "quantumult-x",
                                "shadowrocket")}
            check(all(counts.values())
                  and len(set(counts.values())) == 1,
                  f"{label} per-client rule counts identical {counts}")
            check(entry.get("rule_count") == counts.get("sing-box"),
                  f"catalog {label} rule_count == sing-box count")
            egern_layer = ("domain-set" if matcher == "domain"
                           else "domain-suffix-set")
            expected_paths = {
                f"mihomo/geosite/classical/{label}.yaml",
                f"mihomo/geosite/domain/{label}.yaml",
                f"sing-box/geosite/source/{label}.json",
                f"egern/geosite/{egern_layer}/{label}.yaml",
                f"surge/geosite/rule-set/{label}.list",
                f"loon/geosite/{label}.list",
                f"quantumultx/geosite/{label}.list",
                f"shadowrocket/geosite/{label}.list",
                "licenses/felixonmars-WTFPL-LICENSE",
            }
            # Binary products exist only when the pinned client tools
            # ran; require them then, not in synthetic text-only builds.
            if any(r["path"].endswith(".mrs") for r in records):
                expected_paths.add(f"mihomo/geosite/domain/{label}.mrs")
            if any(r["path"].endswith(".srs") for r in records):
                expected_paths.add(
                    f"sing-box/geosite/binary/{label}.srs")
            check(expected_paths <= set(files),
                  f"{label} files present for all distributed clients "
                  f"(missing={sorted(expected_paths - set(files))})")
            if not expected_paths <= set(files):
                continue
            header = (output_dir
                      / f"mihomo/geosite/classical/{label}.yaml"
                      ).read_text().splitlines()[:6]
            check(any("felixonmars/dnsmasq-china-list (WTFPL)" in line
                      for line in header)
                  and not any("v2fly" in line for line in header),
                  f"{label} header credits felixonmars/WTFPL, not v2fly")
            # 逐条: every text format carries exactly the sing-box set,
            # with the pinned matcher form (no suffix widening).
            try:
                sets = _felixonmars_value_sets(output_dir, label, matcher)
                reference = sets["sing-box"]
                mismatched = {name: (len(values), len(reference))
                              for name, values in sets.items()
                              if values != reference}
                check(not mismatched and len(reference)
                      == counts.get("sing-box"),
                      f"{label} exact value sets identical across "
                      f"mihomo/sing-box/egern/surge/loon/quantumult-x/"
                      f"shadowrocket "
                      f"({matcher}, {len(reference)} values; "
                      f"mismatched={mismatched})")
            except (OSError, ValueError, KeyError) as exc:
                check(False, f"{label} exact value-set parse failed: {exc}")
                reference = set()
            # geosite.dat (mihomo/v2ray/xray) must contain the category
            # with the same matcher (Full for google/apple-cn, Domain
            # for china-list) and the same values.
            try:
                sys.path.insert(0, str(pathlib.Path(__file__).parent))
                from geosite_dat import decode_geosite_dat
                dat_ok = True
                dat_detail = []
                for client in ("mihomo", "v2ray", "xray"):
                    dat = decode_geosite_dat(
                        (output_dir / client / "geosite.dat").read_bytes())
                    entries = dat.get(label, set())
                    dat_values = {value for m, value, _attrs in entries
                                  if m == matcher}
                    if dat_values != reference or len(entries) != len(reference):
                        dat_ok = False
                        dat_detail.append(
                            (client, len(entries), len(dat_values)))
                check(dat_ok,
                      f"{label} geosite.dat (mihomo/v2ray/xray) "
                      f"{matcher} values == canonical "
                      f"({len(reference)}; bad={dat_detail})")
            except (OSError, ValueError, KeyError, ImportError) as exc:
                check(False, f"{label} geosite.dat check failed: {exc}")
        attribution = (output_dir / "ATTRIBUTION.md").read_text()
        check("felixonmars" in attribution and "WTFPL" in attribution
              and "google-cn" in attribution
              and "apple-cn" in attribution
              and manifest.get("updated", "") in attribution,
              "ATTRIBUTION.md carries felixonmars categories/"
              "license/date")
        check(manifest.get("upstream", {}).get(
            CHINA_LIST_SOURCE_ID, {}).get("license") == "WTFPL",
            "manifest upstream felixonmars license is WTFPL")
        for rel in ("README.md", "mihomo/README.md",
                    "mihomo/RULESETS.md", "v2ray/RULESETS.md"):
            text = (output_dir / rel).read_text()
            check(all(label in text for label in labels),
                  f"{rel} mentions china-list/google-cn/apple-cn")
    else:
        check(not felix_records and not felix_files
              and not any(label in by_label for label in labels),
              "no china-list/google-cn/apple-cn artifacts without the "
              f"declared WTFPL source (records={len(felix_records)} "
              f"files={felix_files[:5]})")
    return results


def dbip_gate_checks(records, files, manifest, output_dir,
                     has_geoip_country):
    """geoip-country专项对账 as (passed, message) pairs for gate().

    With the DB-IP CC BY 4.0 source declared, every distributed
    client must carry every geoip-country label with one identical
    canonical count (rendered + unsupported = canonical; geoip
    values are ip_cidr4/6 only, so unsupported is zero for the main
    products) and the attribution must appear in catalog, file
    headers, ATTRIBUTION.md, attribution.json, README and manifest.
    Without it, no geoip-country artifact may exist.
    """
    results = []

    def check(cond, msg):
        results.append((bool(cond), msg))

    geoip_records = [r for r in records if r["type"] == "geoip-country"]
    geoip_files = [f for f in files if "geoip-country" in f
                   and f != "catalog/geoip-country.json"]
    if has_geoip_country:
        doc = json.loads(
            (output_dir / "catalog/geoip-country.json").read_text())
        entries = doc["entries"]
        check(bool(entries) and all(
            e.get("source") == "DB-IP Country Lite"
            and e.get("license") == "CC-BY-4.0"
            and e.get("attribution") == DBIP_ATTRIBUTION
            and "geolocation" in e.get("semantics", "")
            for e in entries),
            "catalog geoip-country source/license/attribution/"
            "semantics is DB-IP/CC-BY-4.0/geolocation")
        vals = aggregate_client_values(records)
        labels = sorted({r["label"] for r in geoip_records})
        mismatched = []
        for cc in labels:
            counts = {c: vals.get(("geoip-country", cc, c))
                      for c in CLIENTS}
            if None in counts.values() \
                    or len(set(counts.values())) != 1:
                mismatched.append((cc, counts))
        check(not mismatched,
              "geoip-country per-client counts identical for every "
              f"label (rendered+unsupported=canonical; "
              f"mismatched={mismatched[:3]})")
        check(sum(e["rule_count"] for e in entries) == sum(
            vals.get(("geoip-country", cc, "sing-box"), 0)
            for cc in labels),
            "catalog geoip-country rule_count sum == canonical total")
        cn = next((e for e in entries if e["label"] == "cn"), None)
        check(cn is not None and cn["rule_count"] > 0,
              "catalog geoip-country cn present")
        expected_paths = {
            "mihomo/geoip-country/classical/cn.yaml",
            "mihomo/geoip-country/ipcidr/cn.yaml",
            "sing-box/geoip-country/source/cn.json",
            "egern/geoip-country/ip-cidr-set/cn.yaml",
            "egern/geoip-country/ip-cidr6-set/cn.yaml",
            "surge/geoip-country/rule-set/cn.list",
            "loon/geoip-country/cn.list",
            "quantumultx/geoip-country/cn.list",
            "shadowrocket/geoip-country/cn.list",
            "v2ray/geoip-country/cn.json",
            "xray/geoip-country/cn.json",
            "mihomo/geoip.dat",
            "mihomo/geoip.dat.sha256sum",
            "v2ray/geoip.dat",
            "v2ray/geoip.dat.sha256sum",
            "xray/geoip.dat",
            "xray/geoip.dat.sha256sum",
            "catalog/geoip-country.json",
            "licenses/dbip-CC-BY-4.0-LICENSE",
            "attribution.json",
        }
        if any(r["path"].endswith(".mrs") for r in records):
            expected_paths.add("mihomo/geoip-country/ipcidr/cn.mrs")
        if any(r["path"].endswith(".srs") for r in records):
            expected_paths.add("sing-box/geoip-country/binary/cn.srs")
        check(expected_paths <= set(files),
              "geoip-country cn files present for all distributed "
              f"clients (missing={sorted(expected_paths - set(files))})")
        for rel in ("mihomo/geoip-country/classical/cn.yaml",
                    "surge/geoip-country/rule-set/cn.list",
                    "loon/geoip-country/cn.list",
                    "quantumultx/geoip-country/cn.list",
                    "shadowrocket/geoip-country/cn.list",
                    "egern/geoip-country/ip-cidr-set/cn.yaml"):
            header = (output_dir / rel).read_text().splitlines()[:8]
            check(any(DBIP_ATTRIBUTION in line for line in header)
                  and any("CC BY 4.0" in line for line in header),
                  f"{rel} header carries DB-IP CC BY 4.0 attribution")
        attribution = (output_dir / "ATTRIBUTION.md").read_text()
        check(DBIP_ATTRIBUTION in attribution
              and "CC BY 4.0" in attribution
              and manifest.get("updated", "") in attribution,
              "ATTRIBUTION.md carries DB-IP attribution/license/date")
        attr_doc = json.loads(
            (output_dir / "attribution.json").read_text())
        check(any(o.get("source_id") == DBIP_SOURCE_ID
                  and o.get("attribution") == DBIP_ATTRIBUTION
                  for o in attr_doc.get("obligations", [])),
              "attribution.json carries DB-IP obligation")
        upstream = manifest.get("upstream", {}).get(DBIP_SOURCE_ID, {})
        check(upstream.get("license") == "CC-BY-4.0"
              and upstream.get("attribution_text") == DBIP_ATTRIBUTION
              and bool(upstream.get("release")),
              "manifest upstream DB-IP license/attribution/release")
        for rel in ("README.md", "mihomo/README.md",
                    "sing-box/README.md", "v2ray/README.md",
                    "xray/README.md",
                    "mihomo/RULESETS.md", "v2ray/RULESETS.md",
                    "xray/RULESETS.md"):
            check("geoip-country" in (output_dir / rel).read_text()
                  and "DB-IP" in (output_dir / rel).read_text(),
                  f"{rel} mentions geoip-country/DB-IP")
        # geoip.dat: exactly the three dat clients, identical
        # bytes, sidecars verify, catalog entries link it, and the
        # attribution surfaces name it (binary has no header).
        dat_paths = sorted(f for f in files
                           if f.endswith("/geoip.dat"))
        check(dat_paths == ["mihomo/geoip.dat", "v2ray/geoip.dat",
                            "xray/geoip.dat"],
              f"geoip.dat exactly at mihomo/v2ray/xray "
              f"(found={dat_paths})")
        dat_records = [r for r in records
                       if r["type"] == "geoip-dat"]
        check(sorted(r["path"] for r in dat_records) == dat_paths
              and len({r["values"] for r in dat_records}) == 1
              and dat_records[0]["values"] == sum(
                  e["rule_count"] for e in entries),
              "geoip.dat records == catalog geoip-country total "
              f"({[r['values'] for r in dat_records]})")
        check(all(
            {f"{c}/geoip.dat" for c in ("mihomo", "v2ray", "xray")}
            <= {path for paths in e["clients"].values()
                for path in paths}
            for e in entries),
            "catalog geoip-country entries link geoip.dat x3")
        for rel in ("ATTRIBUTION.md", "README.md",
                    "mihomo/README.md", "v2ray/README.md",
                    "xray/README.md"):
            text = (output_dir / rel).read_text()
            check("geoip.dat" in text and DBIP_ATTRIBUTION in text,
                  f"{rel} names geoip.dat with DB-IP attribution")
        check(any("geoip.dat" in str(o.get("applies_to", ""))
                  for o in attr_doc.get("obligations", [])
                  if o.get("source_id") == DBIP_SOURCE_ID),
              "attribution.json DB-IP obligation applies to geoip.dat")
    else:
        check(not geoip_records and not geoip_files
              and not any(f.endswith("/geoip.dat")
                          or f.endswith("/geoip.dat.sha256sum")
                          for f in files),
              "no geoip-country/geoip.dat artifacts without the "
              "declared DB-IP source "
              f"(records={len(geoip_records)} "
              f"files={geoip_files[:5]})")
    return results


def loyalsoldier_gate_checks(records, files, manifest, output_dir,
                             has_geoip_service):
    """geoip-service专项对账 as (passed, message) pairs for gate().

    With the Loyalsoldier CC-BY-SA-4.0/GPL-3.0 source declared,
    exactly cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter must be present, every
    distributed client must carry each with one identical canonical
    count, and the CC-BY-SA/GPL + MaxMind attribution must appear in
    catalog, file headers, ATTRIBUTION.md, attribution.json,
    README/RULESETS and manifest, with both license texts shipped.
    Without it, no geoip-service artifact may exist.
    """
    results = []

    def check(cond, msg):
        results.append((bool(cond), msg))

    service_records = [r for r in records
                       if r["type"] == "geoip-service"]
    service_files = [f for f in files if "geoip-service" in f
                     and f != "catalog/geoip-service.json"]
    if has_geoip_service:
        doc = json.loads(
            (output_dir / "catalog/geoip-service.json").read_text())
        entries = doc["entries"]
        check(sorted(e["label"] for e in entries)
              == sorted(LOYAL_CATEGORIES)
              and all(
                  e.get("source") == "Loyalsoldier/geoip"
                  and e.get("license")
                  == "CC-BY-SA-4.0 AND GPL-3.0-only"
                  and e.get("attribution") == LOYAL_ATTRIBUTION
                  and "service-prefix" in e.get("semantics", "")
                  for e in entries),
              "catalog geoip-service exactly ten categories with Loyalsoldier/CC-BY-SA+GPL/"
              "MaxMind attribution/service-prefix semantics")
        vals = aggregate_client_values(records)
        mismatched = []
        for svc in LOYAL_CATEGORIES:
            counts = {c: vals.get(("geoip-service", svc, c))
                      for c in CLIENTS}
            if None in counts.values() \
                    or len(set(counts.values())) != 1 \
                    or not list(counts.values())[0]:
                mismatched.append((svc, counts))
        check(not mismatched,
              "geoip-service per-client counts identical for "
              "cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter "
              f"(mismatched={mismatched[:3]})")
        check(sum(e["rule_count"] for e in entries) == sum(
            vals.get(("geoip-service", svc, "sing-box"), 0)
            for svc in LOYAL_CATEGORIES),
            "catalog geoip-service rule_count sum == canonical total")
        expected_paths = {"catalog/geoip-service.json",
                          "licenses/loyalsoldier-CC-BY-SA-4.0-LICENSE",
                          "licenses/loyalsoldier-GPL-3.0-LICENSE",
                          "attribution.json"}
        for svc in LOYAL_CATEGORIES:
            expected_paths |= {
                f"mihomo/geoip-service/classical/{svc}.yaml",
                f"mihomo/geoip-service/ipcidr/{svc}.yaml",
                f"sing-box/geoip-service/source/{svc}.json",
                f"surge/geoip-service/rule-set/{svc}.list",
                f"loon/geoip-service/{svc}.list",
                f"quantumultx/geoip-service/{svc}.list",
                f"shadowrocket/geoip-service/{svc}.list",
                f"v2ray/geoip-service/{svc}.json",
                f"xray/geoip-service/{svc}.json",
            }
            # Egern splits by family; google has both families in
            # the pinned release, others checked via counts above.
            if svc == "google":
                expected_paths |= {
                    "egern/geoip-service/ip-cidr-set/google.yaml",
                    "egern/geoip-service/ip-cidr6-set/google.yaml",
                }
        if any(r["path"].endswith(".mrs") for r in records):
            expected_paths.add(
                "mihomo/geoip-service/ipcidr/google.mrs")
        if any(r["path"].endswith(".srs") for r in records):
            expected_paths.add(
                "sing-box/geoip-service/binary/google.srs")
        check(expected_paths <= set(files),
              "geoip-service files present for all distributed "
              f"clients (missing={sorted(expected_paths - set(files))})")
        for rel in ("mihomo/geoip-service/classical/google.yaml",
                    "surge/geoip-service/rule-set/google.list",
                    "loon/geoip-service/google.list",
                    "quantumultx/geoip-service/google.list",
                    "shadowrocket/geoip-service/google.list",
                    "egern/geoip-service/ip-cidr-set/google.yaml"):
            if rel not in files:
                check(False, f"{rel} missing for header check")
                continue
            header = (output_dir / rel).read_text().splitlines()[:8]
            check(any("Loyalsoldier/geoip" in line
                      and "CC-BY-SA-4.0" in line for line in header)
                  and any("MaxMind" in line for line in header),
                  f"{rel} header carries Loyalsoldier CC-BY-SA/"
                  "GPL + MaxMind attribution")
        attribution = (output_dir / "ATTRIBUTION.md").read_text()
        check(LOYAL_ATTRIBUTION in attribution
              and "CC-BY-SA-4.0" in attribution
              and "GPL-3.0" in attribution
              and "30 days" in attribution
              and manifest.get("updated", "") in attribution,
              "ATTRIBUTION.md carries Loyalsoldier/MaxMind "
              "attribution, dual license, 30-day retention, date")
        attr_doc = json.loads(
            (output_dir / "attribution.json").read_text())
        check(any(o.get("source_id") == LOYAL_SOURCE_ID
                  and o.get("attribution") == LOYAL_ATTRIBUTION
                  for o in attr_doc.get("obligations", [])),
              "attribution.json carries Loyalsoldier obligation")
        upstream = manifest.get("upstream", {}).get(LOYAL_SOURCE_ID, {})
        check(upstream.get("license")
              == "CC-BY-SA-4.0 AND GPL-3.0-only"
              and upstream.get("attribution_text") == LOYAL_ATTRIBUTION
              and bool(upstream.get("release")),
              "manifest upstream Loyalsoldier license/attribution/"
              "release")
        for rel in ("README.md", "mihomo/README.md",
                    "sing-box/README.md", "egern/README.md",
                    "surge/README.md", "loon/README.md",
                    "quantumultx/README.md",
                    "shadowrocket/README.md", "v2ray/README.md",
                    "xray/README.md", "mihomo/RULESETS.md",
                    "v2ray/RULESETS.md"):
            text = (output_dir / rel).read_text()
            check("geoip-service" in text and "Loyalsoldier" in text
                  and "MaxMind" in text,
                  f"{rel} mentions geoip-service/Loyalsoldier/MaxMind")
        check(sorted(f for f in files if f.endswith("/geoip.dat"))
              in ([], ["mihomo/geoip.dat", "v2ray/geoip.dat",
                       "xray/geoip.dat"]),
              "geoip.dat only as DB-IP trio; geoip-service never "
              "written into it (canonical gate decodes it against "
              "geoip-country only)")
    else:
        check(not service_records and not service_files,
              "no geoip-service artifacts without the declared "
              f"Loyalsoldier source (records={len(service_records)} "
              f"files={service_files[:5]})")
    return results


def gate(internal_dir: pathlib.Path, snapshot_manifest: pathlib.Path,
         output_dir: pathlib.Path) -> dict:
    """Verify a built dist tree; raise ValueError on any failure."""
    snapshot = json.loads(snapshot_manifest.read_text())
    gate_sources = assert_public_export_allowlist(snapshot)
    has_china_list = CHINA_LIST_SOURCE_ID in gate_sources
    has_geoip_country = DBIP_SOURCE_ID in gate_sources
    has_geoip_service = LOYAL_SOURCE_ID in gate_sources
    manifests = load_product_manifests(internal_dir, snapshot["build_id"])
    records, _excluded = plan_records(manifests)
    fails, notes = [], []

    def check(cond, msg):
        (notes if cond else fails).append(("PASS " if cond else "FAIL ")
                                          + msg)

    files = sorted(p.relative_to(output_dir).as_posix()
                   for p in output_dir.rglob("*") if p.is_file())
    total_bytes = sum((output_dir / f).stat().st_size for f in files)

    bad_names = [f for f in files if "@" in f or "!" in f]
    check(not bad_names, f"filenames without @/! (bad={bad_names[:5]})")

    # shadowrocket is a distributed client since the user
    # real-device format sample (2027-01-02), so it is no longer a
    # reverse-scan marker; review/pending/internal markers stay.
    markers = [b"INTERNAL ONLY", b"public_export=false",
               b'"public_export": false', b"hidden_files", b"/home/hatch",
               b"network-registration",
               b"asn-origin", b"INTERNAL_ONLY"]
    hits = collections.Counter()
    hit_examples = {}
    internal_legit = internal_other = 0
    internal_other_ex = []
    pending_review = []
    for rel in files:
        data = (output_dir / rel).read_bytes()
        low = data.lower()
        for marker in markers:
            if marker.lower() in low:
                hits[marker.decode()] += 1
                hit_examples.setdefault(marker.decode(), rel)
        if rel.endswith((".yaml", ".list", ".json", ".md", ".txt")):
            for line in data.decode("utf-8", "ignore").splitlines():
                ll = line.lower()
                if "internal" in ll:
                    is_rule_file = ("/geosite/" in rel
                                    and not rel.endswith(".md"))
                    if is_rule_file and not ll.lstrip().startswith("#") \
                            and (re.search(
                                r"[a-z0-9-]*internal[a-z0-9-]*\.[a-z]{2,}",
                                ll)
                                or re.search(
                                    r"(?<![a-z0-9-])internal(?![a-z0-9-])",
                                    ll)):
                        internal_legit += 1
                    else:
                        internal_other += 1
                        if len(internal_other_ex) < 5:
                            internal_other_ex.append((rel, line[:120]))
                if re.search(r"\bpending\b", ll) or re.search(
                        r"sing[^\n]{0,30}review", ll):
                    if not re.search(r"[a-z0-9-]+\.[a-z]{2,}", ll):
                        pending_review.append((rel, line[:120]))
    check(not hits, "reverse-scan markers absent "
                    f"(hits={dict(hits)} ex={hit_examples})")
    check(internal_other == 0,
          "'internal' only in legit domain values "
          f"(legit_lines={internal_legit} other={internal_other} "
          f"ex={internal_other_ex})")
    check(not pending_review,
          f"no pending/sing-review detail lines (hits={pending_review[:5]})")

    manifest = json.loads((output_dir / "manifest.json").read_text())
    mpaths = {f["path"] for f in manifest["files"]}
    check(mpaths == set(files) - {"manifest.json", "sha256sums.txt"},
          f"manifest covers all but itself+sha256sums ({len(mpaths)})")
    bad = []
    for entry in manifest["files"]:
        data = (output_dir / entry["path"]).read_bytes()
        if sha256_bytes(data) != entry["sha256"] \
                or len(data) != entry["size_bytes"]:
            bad.append(entry["path"])
    check(not bad, f"manifest sha256/size verify (bad={bad[:5]})")
    sums = {}
    for line in (output_dir / "sha256sums.txt").read_text().splitlines():
        digest, path = line.split("  ", 1)
        sums[path] = digest
    check(set(sums) == set(files) - {"sha256sums.txt"},
          f"sha256sums coverage ({len(sums)})")
    bad = [p for p, h in sums.items()
           if sha256_bytes((output_dir / p).read_bytes()) != h]
    check(not bad, f"sha256sums verify (bad={bad[:5]})")
    check(manifest["file_count"] == len(files),
          "manifest file_count matches disk")
    check(manifest.get("public_export_scope") == PUBLIC_EXPORT_SCOPE,
          "manifest public_export_scope is MIT/CC0/WTFPL/CC-BY-4.0/"
          "CC-BY-SA+GPL")
    expected_upstream = set(DISTRIBUTED_SOURCES) | {
        s for s in OPTIONAL_DISTRIBUTED_SOURCES if s in gate_sources}
    check(set(manifest.get("upstream", {})) == expected_upstream,
          "manifest upstream is exactly the distributed "
          "MIT/CC0/WTFPL/CC-BY-4.0/CC-BY-SA+GPL sources")

    cat_paths = set()
    cat_counts = {}
    for name in ("geosite", "rir-country", "geoip-country",
                 "geoip-service", "asn"):
        doc = json.loads((output_dir / f"catalog/{name}.json").read_text())
        cat_counts[name] = len(doc["entries"])
        check("NOT a subscription" in doc["notice"],
              f"catalog/{name} marked non-subscription")
        for entry in doc["entries"]:
            for paths in entry["clients"].values():
                cat_paths.update(paths)
    expected_counts = {
        "geosite": len({r["label"] for r in records
                        if r["type"] == "geosite"}),
        "rir-country": len({r["label"] for r in records
                            if r["type"] == "rir-country"}),
        "geoip-country": len({r["label"] for r in records
                              if r["type"] == "geoip-country"}),
        "geoip-service": len({r["label"] for r in records
                              if r["type"] == "geoip-service"}),
        "asn": 1,
    }
    check(cat_paths <= mpaths,
          f"catalog paths subset of manifest ({len(cat_paths)} paths, "
          f"missing={sorted(cat_paths - mpaths)[:5]})")
    check(cat_counts == expected_counts,
          f"catalog entry counts {cat_counts} == {expected_counts}")
    alias = [f for f in files if "geolocation-not-cn" in f]
    check(len(alias) >= 10,
          f"geolocation-not-cn alias files present ({len(alias)})")
    geo = json.loads((output_dir / "catalog/geosite.json").read_text())
    by_label = {e["label"]: e for e in geo["entries"]}
    if "geolocation-!cn" in by_label:
        entry = by_label["geolocation-!cn"]
        check(entry["filename_stem"] == "geolocation-not-cn"
              and entry["aliases"] == ["geolocation-not-cn"],
              "catalog maps geolocation-!cn -> geolocation-not-cn")
    if "google@cn" in by_label:
        check(by_label["google@cn"]["filename_stem"] == "google-at-cn",
              "catalog maps google@cn -> google-at-cn")

    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from dist_canonical_gate import canonical_gate_checks
    for passed, msg in canonical_gate_checks(
            snapshot_manifest, output_dir, records, files, stem):
        check(passed, msg)
    build_id = snapshot["build_id"]
    leaked = [rel for rel in files if rel != "manifest.json"
              and build_id.encode() in (output_dir / rel).read_bytes()]
    check(not leaked,
          f"build_id only in manifest.json (leaked={leaked[:5]})")
    for client in ("mihomo", "v2ray", "xray"):
        for dat_name in ("geosite.dat", "geoip.dat"):
            sidecar = output_dir / client / f"{dat_name}.sha256sum"
            dat = output_dir / client / dat_name
            if dat_name == "geoip.dat" and not has_geoip_country:
                check(not dat.is_file() and not sidecar.is_file(),
                      f"{client}/geoip.dat absent without DB-IP")
                continue
            check(sidecar.is_file() and dat.is_file()
                  and sidecar.read_text()
                  == f"{sha256_bytes(dat.read_bytes())}  {dat_name}\n",
                  f"{client}/{dat_name}.sha256sum verifies")
    for passed, msg in china_list_gate_checks(
            records, files, by_label, manifest, output_dir,
            has_china_list):
        check(passed, msg)
    for passed, msg in dbip_gate_checks(
            records, files, manifest, output_dir, has_geoip_country):
        check(passed, msg)
    for passed, msg in loyalsoldier_gate_checks(
            records, files, manifest, output_dir, has_geoip_service):
        check(passed, msg)

    for client in CLIENTS:
        pm = manifests[client]
        incl = [r for r in records if r["client"] == client]
        excl_files = pm["file_count"] - len(incl)
        excl_values = pm["total_values"] - sum(r["values"] for r in incl)
        check(excl_files >= 0 and excl_values >= 0,
              f"{client} included+excluded == internal "
              f"({len(incl)}+{excl_files} files, "
              f"{sum(r['values'] for r in incl)}+{excl_values} values)")
        on_disk = [f for f in files
                   if f.startswith(DIST_DIR[client] + "/")
                   and not f.endswith(("README.md", "RULESETS.md",
                                        "meta/unsupported-report.json",
                                        "geosite.dat.sha256sum",
                                        "geoip.dat.sha256sum"))]
        check(sorted(on_disk) == sorted(r["path"] for r in incl),
              f"{client} dist rule files on disk == included "
              f"({len(on_disk)} vs {len(incl)})")
        man_vals = sum(f["values"] or 0 for f in manifest["files"]
                       if f["path"].startswith(DIST_DIR[client] + "/"))
        check(man_vals == sum(r["values"] for r in incl),
              f"{client} manifest values == included values "
              f"({man_vals} vs {sum(r['values'] for r in incl)})")
        for doc in ("README.md", "RULESETS.md",
                    "meta/unsupported-report.json"):
            check((output_dir / DIST_DIR[client] / doc).exists(),
                  f"{client}/{doc} exists")

    for rel in ("README.md", "ATTRIBUTION.md", "manifest.json",
                "sha256sums.txt", "catalog/geosite.json",
                "catalog/rir-country.json", "catalog/geoip-country.json",
                "catalog/geoip-service.json",
                "catalog/asn.json", "attribution.json",
                "licenses/v2fly-LICENSE", "licenses/ipverse-CC0-LICENSE"):
        check((output_dir / rel).exists(), f"root {rel} exists")

    def payload_lines(rel):
        lines = (output_dir / rel).read_text().splitlines()
        return [l for l in lines if l.strip() and not l.startswith("#")]

    google = next((f for f in manifests["mihomo"]["files"]
                   if f["path"] == "geosite/google.yaml"), None)
    if google:
        lines = payload_lines("mihomo/geosite/classical/google.yaml")
        check(len(lines) - 1 == google["value_count"],
              f"mihomo google payload lines {len(lines) - 1} == "
              f"{google['value_count']} (minus payload:)")
    google = next((f for f in manifests["surge"]["files"]
                   if f["path"] == "geosite/google.list"), None)
    if google:
        lines = payload_lines("surge/geosite/rule-set/google.list")
        check(len(lines) == google["value_count"],
              f"surge google lines {len(lines)} == {google['value_count']}")

    report = {"files": len(files), "total_bytes": total_bytes,
              "pass": notes, "fail": fails}
    if fails:
        raise ValueError("dist gate failed:\n" + "\n".join(fails))
    return report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--internal-dir", type=pathlib.Path, required=True,
                        help="dir containing <client>/product-manifest.json")
    parser.add_argument("--snapshot-manifest", type=pathlib.Path,
                        required=True)
    parser.add_argument("--snapshot-root", type=pathlib.Path, default=None,
                        help="default: snapshot manifest's directory")
    parser.add_argument("--output-dir", type=pathlib.Path, required=True,
                        help="dist tree to write (or verify with "
                             "--gate-only)")
    parser.add_argument("--rules-commit", required=True,
                        help="Rules main commit recorded in manifest.json")
    parser.add_argument("--updated", default=None,
                        help="YYYY-MM-DD (default: today, UTC)")
    parser.add_argument("--tag", default=None,
                        help="release tag, e.g. rules-20270102 or same-day revision "
                        "rules-20270102-r2")
    parser.add_argument("--summary-out", type=pathlib.Path, default=None)
    parser.add_argument("--gate-report-out", type=pathlib.Path,
                        default=None)
    parser.add_argument("--gate-only", action="store_true",
                        help="verify an existing dist tree, do not build")
    args = parser.parse_args(argv)

    updated = args.updated or datetime.datetime.now(
        datetime.timezone.utc).strftime("%Y-%m-%d")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", updated):
        parser.error("--updated must be YYYY-MM-DD")
    if args.tag and not re.fullmatch(r"rules-\d{8}(-r\d+)?", args.tag):
        parser.error("--tag must look like rules-YYYYMMDD or "
                     "rules-YYYYMMDD-rN (same-day revision)")
    snapshot_root = args.snapshot_root or args.snapshot_manifest.parent

    summary = None
    if not args.gate_only:
        summary = build(args.internal_dir, args.snapshot_manifest,
                        snapshot_root, args.output_dir, args.rules_commit,
                        updated, args.tag)
    report = gate(args.internal_dir, args.snapshot_manifest,
                  args.output_dir)
    if summary is not None:
        summary["files"] = report["files"]
        summary["total_bytes"] = report["total_bytes"]
        summary["gate_checks_passed"] = len(report["pass"])
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        if args.summary_out:
            args.summary_out.write_text(
                json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    if args.gate_report_out:
        args.gate_report_out.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"ALL GATES PASS ({len(report['pass'])} checks, "
          f"{report['files']} files, {report['total_bytes']} bytes)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
