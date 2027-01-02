#!/usr/bin/env python3
"""Canonical per-value reconciliation gate for the final dist tree.

Claude review 2027-01-02 (verified): the old gate checked manifest
self-consistency, counts and two special cases (felixonmars, DB-IP),
so a renderer-level mutation that also updated the product manifest
(dropped/foreign/widened values, a whole missing category, a changed
geosite.dat entry) could publish.  This module closes that hole: it
loads the canonical IR straight from the snapshot (independent of the
renderers), parses the *final* dist files back per client, and asserts
for every distributed namespace

    rendered + unsupported == canonical        (exact (matcher, value) sets)

plus category-set equality (catalog + geosite.dat vs canonical),
geoip.dat full-category decode vs canonical geoip-country (DB-IP
only; absent exactly when the snapshot has no DB-IP categories),
and that unsupported-report regex entries carry the actual regex
values.
Binary .mrs/.srs are compiled by pinned tools from the text products
checked here; the gate asserts their presence is paired 1:1 with the
checked text source.
"""
from __future__ import annotations

import hashlib
import ipaddress
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from geoip_dat import decode_geoip_dat, geoip_entries  # noqa: E402
from geosite_dat import decode_geosite_dat, geosite_entries  # noqa: E402
from internal_snapshot import load_snapshot_ir  # noqa: E402

DISTRIBUTED_PREFIXES = ("geosite/", "rir-country/", "geoip-country/",
                        "geoip-service/")
LIST_MATCHERS = {
    "DOMAIN": "domain", "DOMAIN-SUFFIX": "domain_suffix",
    "DOMAIN-KEYWORD": "domain_keyword", "DOMAIN-REGEX": "domain_regex",
    "IP-CIDR": "ip_cidr4", "IP-CIDR6": "ip_cidr6", "IP-ASN": "asn",
}
QX_MATCHERS = {
    "host": "domain", "host-suffix": "domain_suffix",
    "host-keyword": "domain_keyword", "ip-cidr": "ip_cidr4",
    "ip6-cidr": "ip_cidr6", "ip-asn": "asn",
}
EGERN_LAYERS = {
    "domain-set": "domain", "domain-suffix-set": "domain_suffix",
    "domain-keyword-set": "domain_keyword",
    "domain-regex-set": "domain_regex", "ip-cidr-set": "ip_cidr4",
    "ip-cidr6-set": "ip_cidr6", "asn-set": "asn",
}


def canonical_namespaces(snapshot_manifest: pathlib.Path):
    """(ir, {namespace: {(matcher, value)}}) for distributed namespaces."""
    ir = load_snapshot_ir(snapshot_manifest)
    canonical: dict[str, set] = {}
    for (namespace, matcher), values in ir["grouped"].items():
        if namespace == "asn-registration" or namespace.startswith(
                DISTRIBUTED_PREFIXES):
            canonical.setdefault(namespace, set()).update(
                (matcher, value) for value in values)
    return ir, canonical


def record_namespace(record: dict) -> str:
    if record["type"] == "geosite":
        return f"geosite/{record['label']}"
    if record["type"] in ("rir-country", "geoip-country"):
        return f"{record['type']}/{record['label'].upper()}"
    if record["type"] == "geoip-service":
        # Service labels stay lower-case (google/netflix/...).
        return f"geoip-service/{record['label']}"
    return "asn-registration"


def unsupported_for(client: str, namespace: str, values: set) -> set:
    """Canonical values this client legitimately does not render."""
    if client in ("surge", "loon", "quantumult-x", "shadowrocket"):
        # Shadowrocket: no domain-regex form in the user's
        # real-device format sample (2027-01-02).
        return {(m, v) for m, v in values if m == "domain_regex"}
    if client == "sing-box":
        return {(m, v) for m, v in values if m == "asn"}
    if client in ("v2ray", "xray"):
        # geosite ships via geosite.dat (checked separately);
        # rir-country/asn are not distributed for these clients.
        if namespace.startswith("geosite/"):
            return set(values)
        if namespace.startswith("rir-country/") \
                or namespace == "asn-registration":
            return set(values)
    return set()


def _payload_items(text: str):
    items = []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("- "):
            item = line[2:].strip()
            if item.startswith('"'):
                item = json.loads(item)
            items.append(item)
    return items


def _parse_classical(text: str, rel: str):
    out = []
    for item in _payload_items(text):
        rule, sep, value = item.partition(",")
        if not sep or rule not in LIST_MATCHERS:
            raise ValueError(f"{rel}: malformed classical line {item!r}")
        if rule in ("IP-CIDR", "IP-CIDR6"):
            value = value.removesuffix(",no-resolve")
        out.append((LIST_MATCHERS[rule], value))
    return out


def _parse_list(text: str, rel: str, client: str):
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if client == "quantumult-x":
            parts = [p.strip() for p in line.split(",")]
            if len(parts) != 3 or parts[0] not in QX_MATCHERS:
                raise ValueError(f"{rel}: malformed QX line {line!r}")
            out.append((QX_MATCHERS[parts[0]], parts[1]))
        else:
            # Strict line shape (mutation gate): domain lines are
            # exactly TYPE,value (a policy suffix must fail, not
            # parse as part of the value); IP-CIDR/IP-CIDR6 lines
            # are exactly TYPE,value,no-resolve for every list
            # client; IP-ASN is TYPE,value,no-resolve for
            # Shadowrocket (user real-device sample 2027-01-02:
            # IP-ASN,20473,no-resolve, no policy field) and
            # TYPE,value for surge/loon.
            parts = line.split(",")
            rule = parts[0]
            if rule not in LIST_MATCHERS or len(parts) < 2:
                raise ValueError(f"{rel}: malformed list line {line!r}")
            needs_no_resolve = rule in ("IP-CIDR", "IP-CIDR6") or (
                client == "shadowrocket" and rule == "IP-ASN")
            if needs_no_resolve:
                if len(parts) != 3 or parts[2] != "no-resolve":
                    raise ValueError(
                        f"{rel}: {client} {rule} line must be exactly "
                        f"{rule},<value>,no-resolve: {line!r}")
            elif len(parts) != 2:
                raise ValueError(
                    f"{rel}: {client} {rule} line must be exactly "
                    f"{rule},<value> (no policy field): {line!r}")
            out.append((LIST_MATCHERS[rule], parts[1]))
    return out


def _parse_sing(text: str, rel: str):
    doc = json.loads(text)
    out = []
    for rule in doc.get("rules", []):
        for key, values in rule.items():
            if key == "ip_cidr":
                for value in values:
                    version = ipaddress.ip_network(value).version
                    out.append((f"ip_cidr{version}", value))
            elif key in ("domain", "domain_suffix", "domain_keyword",
                         "domain_regex"):
                out.extend((key, value) for value in values)
            else:
                raise ValueError(f"{rel}: unknown sing-box matcher {key!r}")
    return out


def _parse_egern(text: str, rel: str, matcher: str):
    field = matcher.replace("domain_", "domain_")  # placeholder, see below
    fields = {"domain": "domain_set", "domain_suffix": "domain_suffix_set",
              "domain_keyword": "domain_keyword_set",
              "domain_regex": "domain_regex_set", "ip_cidr4": "ip_cidr_set",
              "ip_cidr6": "ip_cidr6_set", "asn": "asn_set"}
    field = fields[matcher]
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line == f"{field}:":
            continue
        if line.startswith("- "):
            value = json.loads(line[2:].strip())
            if matcher == "asn":
                if not value.startswith("AS"):
                    raise ValueError(f"{rel}: asn value not AS-prefixed: {value!r}")
                value = value[2:]
            out.append((matcher, value))
        else:
            raise ValueError(f"{rel}: malformed egern line {line!r}")
    return out


def parse_record(output_dir: pathlib.Path, record: dict):
    """Parsed [(matcher, value)] for a primary text record, else None."""
    client, fmt, rel = record["client"], record["format"], record["path"]
    path = output_dir / rel
    if client == "mihomo" and fmt == "classical-yaml":
        return _parse_classical(path.read_text(encoding="utf-8"), rel)
    if client == "sing-box" and fmt == "source-json-v1":
        return _parse_sing(path.read_text(encoding="utf-8"), rel)
    if client == "egern" and fmt == "egern-yaml-research":
        layer = rel.split("/")[2] if "/geosite/" in rel or \
            "/rir-country/" in rel or "/geoip-country/" in rel or \
            "/geoip-service/" in rel else "asn-set"
        return _parse_egern(path.read_text(encoding="utf-8"), rel,
                            EGERN_LAYERS[layer])
    if client in ("surge", "loon", "quantumult-x", "shadowrocket") \
            and fmt == f"{client}-list-research":
        return _parse_list(path.read_text(encoding="utf-8"), rel, client)
    if client in ("v2ray", "xray") and fmt == "routing-rule-fragment-json":
        doc = json.loads(path.read_text(encoding="utf-8"))
        return [(f"ip_cidr{ipaddress.ip_network(v).version}", v)
                for v in doc.get("ip", [])]
    return None


def _diff_summary(expected: set, actual: set) -> str:
    missing = sorted(expected - actual)[:3]
    extra = sorted(actual - expected)[:3]
    return (f"missing={len(expected - actual)} e.g. {missing}; "
            f"extra={len(actual - expected)} e.g. {extra}")


def canonical_gate_checks(snapshot_manifest, output_dir, records, files,
                          stem) -> list:
    """(passed, message) pairs; never raises on data mismatch."""
    results = []

    def check(cond, msg):
        results.append((bool(cond), msg))

    try:
        ir, canonical = canonical_namespaces(snapshot_manifest)
    except Exception as exc:  # snapshot itself unreadable: fail closed
        return [(False, f"canonical IR load failed: {exc}")]

    # Category-set equality: catalog vs canonical.
    for name, prefix in (("geosite", "geosite/"),
                         ("rir-country", "rir-country/"),
                         ("geoip-country", "geoip-country/"),
                         ("geoip-service", "geoip-service/")):
        try:
            doc = json.loads(
                (output_dir / f"catalog/{name}.json").read_text())
            catalog_labels = {e["label"] for e in doc["entries"]}
        except Exception as exc:
            check(False, f"catalog/{name} unreadable: {exc}")
            continue
        if name == "geosite":
            canonical_labels = {ns[len(prefix):] for ns in canonical
                                if ns.startswith(prefix)}
        else:
            canonical_labels = {ns[len(prefix):].lower() for ns in canonical
                                if ns.startswith(prefix)}
        check(catalog_labels == canonical_labels,
              f"catalog {name} category set == canonical "
              f"({len(catalog_labels)} vs {len(canonical_labels)}; "
              f"missing={sorted(canonical_labels - catalog_labels)[:3]} "
              f"extra={sorted(catalog_labels - canonical_labels)[:3]})")

    # Attribute-variant derivation proof (sing A+C, 2027-01-02):
    # recompute every variant namespace directly from the canonical
    # geosite entries (label -> {(matcher, value, attrs)}), independent
    # of the grouped-IR placement code, and assert exact equality:
    #   label@a   == {rules of label whose attrs contain a}
    #   label@a+b == {rules of label whose attr set is exactly {a, b}}
    # No sing data is read; derivation is v2fly-canonical only.
    expected_variants: dict[str, set] = {}
    for label, entries in geosite_entries(ir).items():
        for matcher, value, attrs in entries:
            if not attrs:
                continue
            expected_variants.setdefault(
                f"geosite/{label}@" + "+".join(attrs), set()).add(
                    (matcher, value))
            for attr in attrs:
                expected_variants.setdefault(
                    f"geosite/{label}@{attr}", set()).add((matcher, value))
    actual_variants = {ns: values for ns, values in canonical.items()
                       if ns.startswith("geosite/") and "@" in ns}
    variant_bad = [ns for ns in sorted(
        set(expected_variants) | set(actual_variants))
        if expected_variants.get(ns) != actual_variants.get(ns)]
    check(not variant_bad,
          f"attribute-variant derivation proof: {len(expected_variants)} "
          f"variant namespaces == canonical attr-subset recomputation "
          f"(bad={variant_bad[:3]})")

    # Per-client rendered + unsupported == canonical, per namespace.
    clients = sorted({r["client"] for r in records})
    for client in clients:
        parsed: dict[str, list] = {}
        parse_errors = []
        for record in records:
            if record["client"] != client:
                continue
            try:
                values = parse_record(output_dir, record)
            except Exception as exc:
                parse_errors.append(str(exc))
                continue
            if values is None:
                continue
            parsed.setdefault(record_namespace(record), []).extend(values)
        check(not parse_errors,
              f"{client} dist files parse cleanly (errors={parse_errors[:3]})")
        mismatched = []
        for namespace, values in sorted(canonical.items()):
            expected = values - unsupported_for(client, namespace, values)
            actual_list = parsed.get(namespace, [])
            actual = set(actual_list)
            if actual != expected or len(actual_list) != len(actual):
                mismatched.append(
                    f"{namespace}: {_diff_summary(expected, actual)}"
                    + ("; duplicates present"
                       if len(actual_list) != len(actual) else ""))
        extra_ns = sorted(set(parsed) - set(canonical))
        if extra_ns:
            mismatched.append(f"foreign namespaces {extra_ns[:3]}")
        check(not mismatched,
              f"{client} rendered+unsupported == canonical per namespace "
              f"({len(canonical)} namespaces; "
              f"mismatched={mismatched[:3]})")

    # Mihomo derived domain/ipcidr YAML == canonical derived subset.
    derived_bad = []
    for record in records:
        if record["client"] != "mihomo" or record["format"] not in (
                "domain-yaml", "ipcidr-yaml"):
            continue
        namespace = record_namespace(record)
        values = canonical.get(namespace, set())
        if record["format"] == "domain-yaml":
            expected = {(m, v) for m, v in values
                        if m in ("domain", "domain_suffix")}
            actual = set()
            for item in _payload_items(
                    (output_dir / record["path"]).read_text()):
                if item.startswith("+."):
                    actual.add(("domain_suffix", item[2:]))
                else:
                    actual.add(("domain", item))
        else:
            expected = {(m, v) for m, v in values
                        if m in ("ip_cidr4", "ip_cidr6")}
            actual = {(f"ip_cidr{ipaddress.ip_network(v).version}", v)
                      for v in _payload_items(
                          (output_dir / record["path"]).read_text())}
        if actual != expected:
            derived_bad.append(
                f"{record['path']}: {_diff_summary(expected, actual)}")
    check(not derived_bad,
          f"mihomo derived domain/ipcidr == canonical subset "
          f"(bad={derived_bad[:3]})")

    # Binary products paired 1:1 with checked text sources.
    file_set = set(files)
    unpaired = []
    for rel in sorted(file_set):
        if rel.endswith(".srs"):
            if rel.replace("/binary/", "/source/")[:-4] + ".json" \
                    not in file_set:
                unpaired.append(rel)
        if rel.endswith(".mrs"):
            if rel[:-4] + ".yaml" not in file_set:
                unpaired.append(rel)
    check(not unpaired,
          f"binary .mrs/.srs paired with text source (bad={unpaired[:3]})")

    # geosite.dat: full category decode vs canonical, all three clients.
    expected_dat = {label.lower(): set(values)
                    for label, values in geosite_entries(ir).items()}
    for client in ("mihomo", "v2ray", "xray"):
        rel = f"{client}/geosite.dat"
        try:
            actual_dat = decode_geosite_dat((output_dir / rel).read_bytes())
        except Exception as exc:
            check(False, f"{rel} decode failed: {exc}")
            continue
        bad = [label for label in sorted(
            set(expected_dat) | set(actual_dat))
            if expected_dat.get(label) != actual_dat.get(label)]
        detail = ""
        if bad:
            label = bad[0]
            detail = (f"; first {label}: "
                      + _diff_summary(
                          {(m, v) for m, v, _a in expected_dat.get(label, set())},
                          {(m, v) for m, v, _a in actual_dat.get(label, set())}))
        check(not bad,
              f"{rel} all {len(expected_dat)} categories == canonical "
              f"(bad={bad[:3]}{detail})")

    # geoip.dat: full category decode vs canonical geoip-country,
    # all three dat clients, byte-identical.  Without DB-IP
    # categories no geoip.dat may exist anywhere in the tree.
    expected_geoip = geoip_entries(ir)
    geoip_paths = sorted(f for f in files
                         if f.endswith("/geoip.dat")
                         or f == "geoip.dat")
    if not expected_geoip:
        check(not geoip_paths,
              f"no geoip.dat without DB-IP geoip-country "
              f"(found={geoip_paths})")
    else:
        check(geoip_paths == ["mihomo/geoip.dat", "v2ray/geoip.dat",
                              "xray/geoip.dat"],
              f"geoip.dat exactly at mihomo/v2ray/xray "
              f"(found={geoip_paths})")
        dat_hashes = set()
        for client in ("mihomo", "v2ray", "xray"):
            rel = f"{client}/geoip.dat"
            try:
                raw = (output_dir / rel).read_bytes()
                dat_hashes.add(hashlib.sha256(raw).hexdigest())
                actual_geoip = decode_geoip_dat(raw)
            except Exception as exc:
                check(False, f"{rel} decode failed: {exc}")
                continue
            bad = [label for label in sorted(
                set(expected_geoip) | set(actual_geoip))
                if expected_geoip.get(label)
                != actual_geoip.get(label)]
            detail = ""
            if bad:
                label = bad[0]
                detail = (f"; first {label}: "
                          + _diff_summary(
                              expected_geoip.get(label, set()),
                              actual_geoip.get(label, set())))
            check(not bad,
                  f"{rel} all {len(expected_geoip)} DB-IP "
                  f"categories == canonical geoip-country "
                  f"({sum(len(v) for v in expected_geoip.values())} "
                  f"CIDRs; bad={bad[:3]}{detail})")
        check(len(dat_hashes) == 1,
              "geoip.dat byte-identical across mihomo/v2ray/xray")

    # Unsupported reports: regex entries carry actual values, and the
    # reported set equals the canonical regex set per namespace.
    dist_dir = {"quantumult-x": "quantumultx"}
    for client in ("surge", "loon", "quantumult-x", "shadowrocket",
                   "mihomo"):
        rel = f"{dist_dir.get(client, client)}/meta/unsupported-report.json"
        try:
            report = json.loads((output_dir / rel).read_text())
        except Exception as exc:
            check(False, f"{rel} unreadable: {exc}")
            continue
        reported = {}
        for entry in report.get("entries", []):
            if entry.get("matcher") not in ("domain_regex",
                                            "domain_keyword"):
                continue
            if client != "mihomo" and entry.get("matcher") != "domain_regex":
                continue
            if client == "mihomo" and entry.get("derived_scope") \
                    != "mihomo-derived-mrs":
                continue
            reported[(entry.get("namespace"), entry["matcher"])] = entry
        bad = []
        for namespace, values in sorted(canonical.items()):
            if not namespace.startswith("geosite/"):
                continue
            matchers = ("domain_regex", "domain_keyword") \
                if client == "mihomo" else ("domain_regex",)
            for matcher in matchers:
                expected = {v for m, v in values if m == matcher}
                key = (f"geosite/{stem(namespace[len('geosite/'):])}",
                       matcher)
                entry = reported.get(key)
                if not expected:
                    if entry is not None:
                        bad.append(f"{key}: spurious entry")
                    continue
                if entry is None:
                    bad.append(f"{key}: missing entry ({len(expected)} values)")
                elif set(entry.get("values") or []) != expected \
                        or entry.get("record_count") != len(expected):
                    bad.append(
                        f"{key}: reported values != canonical "
                        f"({len(entry.get('values') or [])} vs "
                        f"{len(expected)})")
        check(not bad,
              f"{client} unsupported-report regex values == canonical "
              f"per namespace (bad={bad[:3]})")
    return results
