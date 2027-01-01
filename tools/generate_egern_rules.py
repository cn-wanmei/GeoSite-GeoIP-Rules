#!/usr/bin/env python3
"""Render semantically safe Egern native YAML rule-set fragments from approved records."""
from __future__ import annotations
import argparse
import ipaddress
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Iterable

LABEL_RE = re.compile(r"^[A-Za-z0-9!_-]+$")
ATTR_RE = re.compile(r"^!?[A-Za-z0-9_-]+$")
COUNTRY_RE = re.compile(r"^[A-Z]{2}$")

DOMAIN_FIELDS = {
    "domain": "domain_set",
    "domain_suffix": "domain_suffix_set",
    "domain_keyword": "domain_keyword_set",
    "domain_regex": "domain_regex_set",
}

def require_publishable(record: dict[str, Any]) -> None:
    if record.get("public_export_allowed") is not True:
        raise ValueError("record is not approved for public export")
    if record.get("license_status") != "approved":
        raise ValueError("record license status is not approved")

def classify(record: dict[str, Any]) -> tuple[str, str, str] | None:
    require_publishable(record)
    kind = record.get("dataset_kind")
    if kind == "country-metadata":
        return None
    if kind == "geosite":
        matcher = record.get("matcher_type")
        field = DOMAIN_FIELDS.get(matcher)
        if not field:
            raise ValueError(f"unsupported Egern GeoSite matcher: {matcher}")
        if record.get("label_attribute") or record.get("logical_context") or record.get("invert"):
            raise ValueError("geosite label_attribute/logical_context/invert semantics are not supported yet")
        label = record.get("target_label") or "geosite"
        if not isinstance(label, str) or not LABEL_RE.match(label):
            raise ValueError(f"invalid geosite target_label: {label!r}")
        attrs = record.get("rule_attributes") or []
        if not isinstance(attrs, list) or any(not isinstance(a, str) or not ATTR_RE.match(a) for a in attrs):
            raise ValueError(f"invalid geosite rule_attributes: {attrs!r}")
        value = record.get("matcher_value")
        if not isinstance(value, str) or not value:
            raise ValueError("geosite matcher_value must be a non-empty string")
        namespace = f"geosite/{label}"
        if attrs:
            namespace += "@" + "+".join(sorted(set(attrs)))
        return field, value, namespace
    if kind == "ip-prefix":
        semantics = record.get("semantics")
        prefix = record.get("prefix")
        if not isinstance(prefix, str) or "/" not in prefix:
            raise ValueError("IP prefix record has no valid CIDR")
        try:
            network = ipaddress.ip_network(prefix, strict=True)
        except ValueError as exc:
            raise ValueError(f"IP prefix is not a canonical CIDR: {prefix}") from exc
        family = record.get("address_family")
        if family in {4, 6} and network.version != family:
            raise ValueError("IP prefix address_family does not match CIDR version")
        if semantics in {"rir-delegated-country", "network-registration-country"}:
            field = "ip_cidr_set" if family == 4 else "ip_cidr6_set" if family == 6 else None
            if not field:
                raise ValueError("IP prefix has unsupported address_family")
            country = record.get("country_code")
            if not isinstance(country, str) or not COUNTRY_RE.match(country):
                raise ValueError("registered-country CIDR record requires ISO alpha-2 country_code")
            # Return a namespace label so registered-country data cannot be mistaken for GeoIP.
            namespace = "rir-country" if semantics == "rir-delegated-country" else "network-registration-country"
            return field, prefix, f"{namespace}/{country}"
        if semantics == "ip-geolocation-country":
            if family not in {4, 6}:
                raise ValueError("GeoIP prefix has unsupported address_family")
            return ("ip_cidr_set" if family == 4 else "ip_cidr6_set"), prefix, f"geoip-prefix/{record.get('country_code','unknown')}"
        if semantics == "asn-origin-prefix":
            asn = record.get("asn")
            if not isinstance(asn, int):
                raise ValueError("ASN origin prefix is missing ASN")
            field = "ip_cidr_set" if family == 4 else "ip_cidr6_set" if family == 6 else None
            if not field:
                raise ValueError("ASN origin prefix has unsupported address_family")
            return field, prefix, f"asn-origin/AS{asn}"
        raise ValueError(f"unsupported IP prefix semantics: {semantics}")
    if kind == "geoip-country":
        if record.get("semantics") != "ip-geolocation-country":
            raise ValueError("geoip_set requires true IP geolocation semantics")
        code = record.get("country_code")
        if not isinstance(code, str) or not COUNTRY_RE.match(code.upper()):
            raise ValueError("GeoIP country record requires ISO alpha-2 country_code")
        return "geoip_set", code.upper(), "geoip"
    if kind == "asn-metadata":
        asn = record.get("asn")
        if not isinstance(asn, int) or asn < 0:
            raise ValueError("ASN metadata record has invalid ASN")
        semantics = record.get("semantics")
        namespace = {"asn-registration-metadata": "asn-registration",
                     "asn-origin-metadata": "asn-origin-metadata"}.get(semantics, "asn")
        return "asn_set", f"AS{asn}", namespace
    raise ValueError(f"unsupported Egern record dataset_kind: {kind}")

def render_rule_set(field: str, values: Iterable[str]) -> str:
    unique = sorted(set(values))
    if not unique:
        raise ValueError("refusing to render an empty Egern rule set")
    # JSON string escaping is a valid, deterministic YAML double-quoted scalar subset.
    lines = [f"{field}:"]
    lines.extend(f"  - {json.dumps(value, ensure_ascii=False)}" for value in unique)
    return "\n".join(lines) + "\n"

def classify_all(record: dict[str, Any]) -> list[tuple[str, str, str]]:
    """All (field, value, namespace) placements; attribute variants also join the base label set."""
    classified = classify(record)
    if classified is None:
        return []
    field, value, namespace = classified
    placements = [(field, value, namespace)]
    if record.get("dataset_kind") == "geosite" and "@" in namespace:
        placements.append((field, value, namespace.split("@", 1)[0]))
    return placements

def build_rule_sets(records: Iterable[dict[str, Any]]) -> dict[str, str]:
    grouped: dict[tuple[str, str], set[str]] = {}
    for record in records:
        for field, value, namespace in classify_all(record):
            grouped.setdefault((namespace, field), set()).add(value)
    return {
        f"{namespace}.{field}.yaml": render_rule_set(field, values)
        for (namespace, field), values in sorted(grouped.items())
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Approved canonical records JSONL")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    with args.input.open(encoding="utf-8") as fh:
        records = (json.loads(line) for line in fh if line.strip())
        outputs = build_rule_sets(records)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, content in outputs.items():
        output_path = args.output_dir / name
        output_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = output_path.with_name(output_path.name + ".tmp")
        tmp_path.write_text(content, encoding="utf-8")
        os.replace(tmp_path, output_path)
    print(f"Generated {len(outputs)} Egern YAML rule sets")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
