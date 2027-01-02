#!/usr/bin/env python3
"""Independent reconciliation of internal client products.

Recomputes expected per-namespace matcher value sets directly from the
snapshot record files (not reusing renderer grouping code) and compares
them exactly against every client product tree present under
<output>/internal (stage 3 Mihomo/sing-box/Egern; stage 4 Surge/
Shadowrocket/Quantumult X/Loon lists and V2Ray/Xray routing
fragments), plus unsupported-report accounting. Binary products
(.mrs/.srs) are verified by the pinned client tools separately
(mihomo -t / sing-box decompile); geosite.dat is checked against its
sha256sum sidecar here; geoip.dat (DB-IP geoip-country only) is
decoded in full and compared category-by-category against the
independently recomputed geoip-country sets, and must be absent
from every non-dat client and from snapshots without DB-IP data.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geoip_dat import decode_geoip_dat  # noqa: E402
from internal_snapshot import (  # noqa: E402
    CHINA_LIST_LABEL, CHINA_LIST_SOURCE_ID, DBIP_SOURCE_ID,
    FELIXONMARS_LABEL_MATCHERS, LOYAL_CATEGORIES, LOYAL_SOURCE_ID,
    load_internal_manifest)


def expected_sets(manifest: dict[str, Any], root: Path):
    grouped: dict[tuple[str, str], set[str]] = defaultdict(set)
    excluded: Counter = Counter()
    total = 0
    for entry in manifest["data_files"]:
        if entry["role"] not in ("geosite-canonical",) and \
                not entry["path"].endswith(".records.jsonl"):
            continue
        with (root / entry["path"]).open(encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                record = json.loads(line)
                total += 1
                semantics = record.get("semantics")
                if semantics == "asn-origin-prefix":
                    excluded["asn-origin-prefix"] += 1
                    continue
                if record.get("dataset_kind") == "country-metadata":
                    excluded["country-metadata"] += 1
                    continue
                if record["dataset_kind"] == "geosite":
                    # felixonmars专项: WTFPL records are exactly
                    # china-list/domain_suffix or google-cn/apple-cn
                    # domain (full/exact), and those labels come from
                    # that source only (independent of the renderer
                    # gate, recomputed here).
                    if entry.get("source_id") == CHINA_LIST_SOURCE_ID:
                        if FELIXONMARS_LABEL_MATCHERS.get(
                                record["target_label"]) \
                                != record["matcher_type"] \
                                or record.get("rule_attributes"):
                            raise ValueError(
                                "felixonmars record is not plain "
                                "china-list/google-cn/apple-cn with its "
                                f"pinned matcher: {record!r}")
                    elif record["target_label"] in FELIXONMARS_LABEL_MATCHERS:
                        raise ValueError(
                            f"{record['target_label']} record from "
                            "non-felixonmars "
                            f"source {entry.get('source_id')!r}")
                    namespace = f"geosite/{record['target_label']}"
                    attrs = sorted(set(record.get("rule_attributes") or []))
                    placements = [namespace]
                    if attrs:
                        placements.append(namespace + "@" + "+".join(attrs))
                        # Single-attribute derived variants label@a,
                        # recomputed independently (sing A+C
                        # derivation; mirrors collect_ir semantics).
                        for attr in attrs:
                            derived = namespace + "@" + attr
                            if derived not in placements:
                                placements.append(derived)
                    for ns in placements:
                        grouped[(ns, record["matcher_type"])].add(
                            record["matcher_value"])
                elif record["dataset_kind"] == "ip-prefix":
                    # geoip-country (DB-IP geolocation) recomputed
                    # independently; source/semantics both checked.
                    if semantics == "ip-geolocation-country":
                        if entry.get("source_id") != DBIP_SOURCE_ID:
                            raise ValueError(
                                "ip-geolocation-country record from "
                                f"non-DB-IP source {entry.get('source_id')!r}")
                        base = "geoip-country"
                    elif entry.get("source_id") == DBIP_SOURCE_ID:
                        raise ValueError(
                            "DB-IP record is not ip-geolocation-country: "
                            f"{semantics!r}")
                    elif semantics == "service-prefix":
                        # geoip-service (Loyalsoldier) recomputed
                        # independently; source/category checked.
                        if entry.get("source_id") != LOYAL_SOURCE_ID:
                            raise ValueError(
                                "service-prefix record from "
                                "non-Loyalsoldier source "
                                f"{entry.get('source_id')!r}")
                        if record.get("category") not in LOYAL_CATEGORIES \
                                or record.get("country_code") is not None:
                            raise ValueError(
                                "service-prefix record category/"
                                f"country_code invalid: {record!r}")
                        grouped[(f"geoip-service/{record['category']}",
                                 f"ip_cidr{record['address_family']}")].add(
                                     record["prefix"])
                        continue
                    elif entry.get("source_id") == LOYAL_SOURCE_ID:
                        raise ValueError(
                            "Loyalsoldier record is not "
                            f"service-prefix: {semantics!r}")
                    elif semantics == "rir-delegated-country":
                        base = "rir-country"
                    elif semantics == "network-registration-country":
                        base = "network-registration-country"
                    else:
                        raise ValueError(
                            f"unexpected ip-prefix semantics {semantics!r}")
                    grouped[(f"{base}/{record['country_code']}",
                             f"ip_cidr{record['address_family']}")].add(
                                 record["prefix"])
                elif record["dataset_kind"] == "asn-metadata":
                    ns = ("asn-registration"
                          if semantics == "asn-registration-metadata"
                          else "asn-origin-metadata")
                    grouped[(ns, "asn")].add(str(record["asn"]))
                else:
                    raise ValueError(f"unexpected record {record['dataset_kind']}")
    return grouped, excluded, total


def _yaml_payload(path: Path) -> list[str]:
    values = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("  - "):
            raw = line[4:]
            values.append(json.loads(raw) if raw.startswith('"') else raw)
    return values


_MIHOMO_REVERSE = {"DOMAIN": "domain", "DOMAIN-SUFFIX": "domain_suffix",
                   "DOMAIN-KEYWORD": "domain_keyword",
                   "DOMAIN-REGEX": "domain_regex", "IP-CIDR": "ip_cidr4",
                   "IP-CIDR6": "ip_cidr6", "IP-ASN": "asn"}


def check_mihomo(client_dir: Path, expected) -> int:
    checked = 0
    namespaces = sorted({ns for ns, _ in expected})
    for namespace in namespaces:
        path = client_dir / f"{namespace}.yaml"
        if not path.is_file():
            raise ValueError(f"mihomo classical missing: {namespace}")
        actual: dict[str, set[str]] = defaultdict(set)
        for line in _yaml_payload(path):
            rule, _, rest = line.partition(",")
            matcher = _MIHOMO_REVERSE[rule]
            value = rest
            if matcher in ("ip_cidr4", "ip_cidr6"):
                if not value.endswith(",no-resolve"):
                    raise ValueError(f"mihomo CIDR without no-resolve: {line}")
                value = value[: -len(",no-resolve")]
            actual[matcher].add(value)
        for matcher in _MIHOMO_REVERSE.values():
            if actual.get(matcher, set()) != expected.get((namespace, matcher), set()):
                raise ValueError(
                    f"mihomo mismatch {namespace} {matcher}: "
                    f"product {len(actual.get(matcher, set()))} vs "
                    f"expected {len(expected.get((namespace, matcher), set()))}")
            checked += len(actual.get(matcher, set()))
    return checked


def check_sing_box(client_dir: Path, expected) -> int:
    checked = 0
    for namespace in sorted({ns for ns, _ in expected}):
        if expected.get((namespace, "asn")):
            if (client_dir / f"{namespace}.json").exists():
                raise ValueError(f"sing-box ASN file must not exist: {namespace}")
            continue
        doc = json.loads((client_dir / f"{namespace}.json")
                         .read_text(encoding="utf-8"))
        if doc.get("version") != 1:
            raise ValueError(f"sing-box version != 1: {namespace}")
        actual: dict[str, set[str]] = defaultdict(set)
        for rule in doc["rules"]:
            for matcher, values in rule.items():
                if matcher == "ip_cidr":
                    for value in values:
                        actual["ip_cidr6" if ":" in value else "ip_cidr4"].add(value)
                else:
                    if matcher == "domain_suffix" and any(
                            v.startswith(".") for v in values):
                        raise ValueError(
                            f"sing-box domain_suffix leading dot: {namespace}")
                    actual[matcher].update(values)
        for matcher in ("domain", "domain_suffix", "domain_keyword",
                        "domain_regex", "ip_cidr4", "ip_cidr6"):
            if actual.get(matcher, set()) != expected.get((namespace, matcher), set()):
                raise ValueError(f"sing-box mismatch {namespace} {matcher}")
            checked += len(actual.get(matcher, set()))
    return checked


_EGERN_REVERSE = {"domain_set": "domain", "domain_suffix_set": "domain_suffix",
                  "domain_keyword_set": "domain_keyword",
                  "domain_regex_set": "domain_regex",
                  "ip_cidr_set": "ip_cidr4", "ip_cidr6_set": "ip_cidr6",
                  "asn_set": "asn"}


def check_egern(client_dir: Path, expected) -> int:
    checked = 0
    for (namespace, matcher), values in sorted(expected.items()):
        field = {v: k for k, v in _EGERN_REVERSE.items()}[matcher]
        path = client_dir / f"{namespace}.{field}.yaml"
        if not path.is_file():
            raise ValueError(f"egern missing: {path}")
        actual = set(_yaml_payload(path))
        wanted = {f"AS{v}" if matcher == "asn" else v for v in values}
        if actual != wanted:
            raise ValueError(f"egern mismatch {namespace} {matcher}")
        checked += len(actual)
    return checked


_LIST_REVERSE = {"DOMAIN": "domain", "DOMAIN-SUFFIX": "domain_suffix",
                 "DOMAIN-KEYWORD": "domain_keyword", "IP-CIDR": "ip_cidr4",
                 "IP-CIDR6": "ip_cidr6", "IP-ASN": "asn"}
_QX_REVERSE = {"host": "domain", "host-suffix": "domain_suffix",
               "host-keyword": "domain_keyword", "ip-cidr": "ip_cidr4",
               "ip6-cidr": "ip_cidr6", "ip-asn": "asn"}


def check_list_client(client: str, client_dir: Path, expected) -> int:
    """Stage 4 .list products; domain_regex is unsupported-report for
    all four clients, so it must be absent from the files.
    Shadowrocket IP-CIDR/IP-CIDR6/IP-ASN lines must carry exactly
    no-resolve and no policy field (user real-device format sample
    2027-01-02; IP-CIDR6 community convention)."""
    reverse = _QX_REVERSE if client == "quantumult-x" else _LIST_REVERSE
    checked = 0
    for namespace in sorted({ns for ns, _ in expected}):
        path = client_dir / f"{namespace}.list"
        if not path.is_file():
            raise ValueError(f"{client} list missing: {namespace}")
        actual: dict[str, set[str]] = defaultdict(set)
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line or line.startswith("#"):
                continue
            parts = [p.strip() for p in line.split(",")]
            rule = parts[0]
            if rule not in reverse:
                raise ValueError(f"{client} unknown rule type: {line}")
            matcher = reverse[rule]
            value = parts[1]
            if client == "quantumult-x":
                if len(parts) != 3 or parts[2] != "proxy":
                    raise ValueError(
                        f"quantumult-x placeholder policy missing: {line}")
            elif matcher in ("ip_cidr4", "ip_cidr6") or (
                    client == "shadowrocket" and matcher == "asn"):
                if parts[2:] != ["no-resolve"]:
                    raise ValueError(
                        f"{client} IP rule without exact no-resolve "
                        f"(policy field forbidden): {line}")
            elif len(parts) != 2:
                raise ValueError(f"{client} unexpected fields: {line}")
            actual[matcher].add(value)
        for matcher in reverse.values():
            if actual.get(matcher, set()) != expected.get(
                    (namespace, matcher), set()):
                raise ValueError(
                    f"{client} mismatch {namespace} {matcher}: "
                    f"product {len(actual.get(matcher, set()))} vs "
                    f"expected {len(expected.get((namespace, matcher), set()))}")
            checked += len(actual.get(matcher, set()))
    return checked


def check_surge_domain_set(client_dir: Path, expected) -> int:
    """Surge DOMAIN-SET derived files (2027-01-02): bare line = exact
    domain, leading-dot line = domain_suffix; keyword/regex/IP/ASN
    must be absent (derived-lossy, carried by the RULE-SET main
    product). Paths must stay under surge-domain-set/, separate from
    the RULE-SET .list paths (same file must not serve as both)."""
    checked = 0
    for namespace in sorted({ns for ns, _ in expected}):
        if not namespace.startswith("geosite/"):
            continue
        wanted = set(expected.get((namespace, "domain"), set()))
        wanted |= {"." + v for v in
                   expected.get((namespace, "domain_suffix"), set())}
        path = client_dir / "surge-domain-set" / f"{namespace}.txt"
        if not wanted:
            if path.exists():
                raise ValueError(
                    f"surge domain-set file must not exist: {namespace}")
            continue
        if not path.is_file():
            raise ValueError(f"surge domain-set missing: {namespace}")
        actual = set()
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line or line.startswith("#"):
                continue
            if "," in line or any(c.isspace() for c in line):
                raise ValueError(f"surge domain-set bad line: {line}")
            actual.add(line)
        if actual != wanted:
            raise ValueError(
                f"surge domain-set mismatch {namespace}: product "
                f"{len(actual)} vs expected {len(wanted)}")
        checked += len(actual)
    return checked


_V2RAY_PREFIX_REVERSE = {"full:": "domain", "domain:": "domain_suffix",
                         "keyword:": "domain_keyword",
                         "regexp:": "domain_regex"}


def check_v2ray_xray(client: str, client_dir: Path, expected) -> int:
    checked = 0
    for namespace in sorted({ns for ns, _ in expected}):
        if expected.get((namespace, "asn")):
            if (client_dir / f"{namespace}.json").exists():
                raise ValueError(f"{client} ASN file must not exist: {namespace}")
            continue
        fragment = json.loads((client_dir / f"{namespace}.json")
                              .read_text(encoding="utf-8"))
        if set(fragment) not in ({"domain"}, {"ip"}):
            raise ValueError(f"{client} fragment keys: {namespace} {fragment.keys()}")
        actual: dict[str, set[str]] = defaultdict(set)
        for value in fragment.get("domain", []):
            for prefix, matcher in _V2RAY_PREFIX_REVERSE.items():
                if value.startswith(prefix):
                    actual[matcher].add(value[len(prefix):])
                    break
            else:
                raise ValueError(f"{client} unprefixed domain value: {value}")
        for value in fragment.get("ip", []):
            if value.lower().startswith(("geoip:", "ext:")):
                raise ValueError(f"{client} geoip naming forbidden: {value}")
            actual["ip_cidr6" if ":" in value else "ip_cidr4"].add(value)
        for matcher in ("domain", "domain_suffix", "domain_keyword",
                        "domain_regex", "ip_cidr4", "ip_cidr6"):
            if actual.get(matcher, set()) != expected.get(
                    (namespace, matcher), set()):
                raise ValueError(f"{client} mismatch {namespace} {matcher}")
            checked += len(actual.get(matcher, set()))
    dat = (client_dir / "geosite.dat").read_bytes()
    checksum = (client_dir / "geosite.dat.sha256sum").read_text().split()[0]
    if hashlib.sha256(dat).hexdigest() != checksum:
        raise ValueError(f"{client} geosite.dat sha256sum mismatch")
    return checked


def check_geoip_dat(client: str, client_dir: Path, expected) -> dict:
    """geoip.dat == independently recomputed geoip-country sets."""
    wanted: dict[str, set] = {}
    for (namespace, matcher), values in expected.items():
        if namespace.startswith("geoip-country/"):
            cc = namespace[len("geoip-country/"):].lower()
            wanted.setdefault(cc, set()).update(
                (matcher, v) for v in values)
    dat_path = client_dir / "geoip.dat"
    if client not in ("mihomo", "v2ray", "xray"):
        if dat_path.exists():
            raise ValueError(f"{client} must not carry geoip.dat")
        return {"present": False}
    if not wanted:
        if dat_path.exists():
            raise ValueError(
                f"{client} geoip.dat without DB-IP geoip-country data")
        return {"present": False}
    if not dat_path.is_file():
        raise ValueError(f"{client} geoip.dat missing")
    raw = dat_path.read_bytes()
    checksum = (client_dir / "geoip.dat.sha256sum").read_text().split()[0]
    if hashlib.sha256(raw).hexdigest() != checksum:
        raise ValueError(f"{client} geoip.dat sha256sum mismatch")
    actual = decode_geoip_dat(raw)
    if actual != wanted:
        bad = [cc for cc in sorted(set(actual) | set(wanted))
               if actual.get(cc) != wanted.get(cc)]
        raise ValueError(
            f"{client} geoip.dat != canonical geoip-country "
            f"(bad categories {bad[:3]})")
    return {"present": True, "categories": len(actual),
            "values": sum(len(v) for v in actual.values()),
            "size_bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest()}


def reconcile(manifest_path: Path, internal_root: Path,
              snapshot_root: Path | None = None) -> dict[str, Any]:
    manifest, _sources, _raw = load_internal_manifest(manifest_path)
    root = snapshot_root if snapshot_root is not None else manifest_path.parent
    expected, excluded, total = expected_sets(manifest, root)
    china_values = expected.get(
        (f"geosite/{CHINA_LIST_LABEL}", "domain_suffix"), set())
    geoip_country_values = sum(
        len(values) for (ns, _matcher), values in expected.items()
        if ns.startswith("geoip-country/"))
    geoip_service_values = sum(
        len(values) for (ns, _matcher), values in expected.items()
        if ns.startswith("geoip-service/"))
    result: dict[str, Any] = {
        "input_records": total,
        "excluded": dict(excluded),
        "china_list": ({"source": CHINA_LIST_SOURCE_ID,
                        "license": "WTFPL",
                        "values": len(china_values)}
                       if china_values else None),
        **{
            label.replace("-", "_"): (
                {"source": CHINA_LIST_SOURCE_ID, "license": "WTFPL",
                 "values": len(expected.get(
                     (f"geosite/{label}", "domain"), set()))}
                if expected.get((f"geosite/{label}", "domain"))
                else None)
            for label in ("google-cn", "apple-cn")
        },
        "geoip_country": ({"source": DBIP_SOURCE_ID,
                           "license": "CC-BY-4.0",
                           "values": geoip_country_values}
                          if geoip_country_values else None),
        "geoip_service": ({"source": LOYAL_SOURCE_ID,
                           "license": "CC-BY-SA-4.0 AND GPL-3.0-only",
                           "values": geoip_service_values}
                          if geoip_service_values else None)}
    checkers = (("mihomo", check_mihomo), ("sing-box", check_sing_box),
                ("egern", check_egern),
                ("surge", lambda d, e: check_list_client("surge", d, e)),
                ("shadowrocket",
                 lambda d, e: check_list_client("shadowrocket", d, e)),
                ("quantumult-x",
                 lambda d, e: check_list_client("quantumult-x", d, e)),
                ("loon", lambda d, e: check_list_client("loon", d, e)),
                ("v2ray", lambda d, e: check_v2ray_xray("v2ray", d, e)),
                ("xray", lambda d, e: check_v2ray_xray("xray", d, e)))
    for client, checker in checkers:
        client_dir = internal_root / client
        if not client_dir.is_dir():
            continue
        result[client] = {"values_checked": checker(client_dir, expected)}
        result[client]["geoip_dat"] = check_geoip_dat(
            client, client_dir, expected)
        report = json.loads((client_dir / "unsupported-report.json")
                            .read_text(encoding="utf-8"))
        acc = report["accounting"]
        if acc["input_records"] != total or \
                acc["rendered_records"] + acc["unsupported_records"] \
                + acc["excluded_records"] != total:
            raise ValueError(f"{client} accounting does not reconcile: {acc}")
        result[client]["accounting"] = acc
        product = json.loads((client_dir / "product-manifest.json")
                             .read_text(encoding="utf-8"))
        if product.get("public_export") is not False:
            raise ValueError(f"{client} product is not internal-only")
        result[client]["file_count"] = product["file_count"]
        result[client]["total_values"] = product["total_values"]
        if client == "surge" and any(
                f["path"].startswith("surge-domain-set/")
                for f in product.get("files", [])):
            result[client]["derived_values_checked"] = \
                check_surge_domain_set(client_dir, expected)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot-manifest", type=Path, required=True)
    parser.add_argument("--snapshot-root", type=Path, default=None)
    parser.add_argument("--internal-root", type=Path, required=True,
                        help="<output>/internal with client product trees")
    args = parser.parse_args(argv)
    print(json.dumps(reconcile(args.snapshot_manifest, args.internal_root,
                               snapshot_root=args.snapshot_root),
                     ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
