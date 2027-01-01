#!/usr/bin/env python3
"""Render semantically safe Egern native YAML rule-set fragments from approved records."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
from typing import Any, Iterable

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
        return field, str(record["matcher_value"]), "geosite"
    if kind == "ip-prefix":
        semantics = record.get("semantics")
        prefix = record.get("prefix")
        if not isinstance(prefix, str) or "/" not in prefix:
            raise ValueError("IP prefix record has no valid CIDR")
        family = record.get("address_family")
        if semantics in {"rir-delegated-country", "network-registration-country"}:
            field = "ip_cidr_set" if family == 4 else "ip_cidr6_set" if family == 6 else None
            if not field:
                raise ValueError("IP prefix has unsupported address_family")
            country = record.get("country_code")
            if not country:
                raise ValueError("registered-country CIDR record has no country_code")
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
        if not isinstance(code, str) or len(code) != 2:
            raise ValueError("GeoIP country record requires ISO alpha-2 country_code")
        return "geoip_set", code.upper(), "geoip"
    if kind == "asn-metadata":
        asn = record.get("asn")
        if not isinstance(asn, int) or asn < 0:
            raise ValueError("ASN metadata record has invalid ASN")
        return "asn_set", f"AS{asn}", "asn"
    raise ValueError(f"unsupported Egern record dataset_kind: {kind}")

def render_rule_set(field: str, values: Iterable[str]) -> str:
    unique = sorted(set(values))
    if not unique:
        raise ValueError("refusing to render an empty Egern rule set")
    # JSON string escaping is a valid, deterministic YAML double-quoted scalar subset.
    lines = [f"{field}:"]
    lines.extend(f"  - {json.dumps(value, ensure_ascii=False)}" for value in unique)
    return "\n".join(lines) + "\n"

def build_rule_sets(records: Iterable[dict[str, Any]]) -> dict[str, str]:
    grouped: dict[tuple[str, str], set[str]] = {}
    for record in records:
        classified = classify(record)
        if classified is None:
            continue
        field, value, namespace = classified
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
    records = (json.loads(line) for line in args.input.read_text(encoding="utf-8").splitlines() if line.strip())
    outputs = build_rule_sets(records)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, content in outputs.items():
        output_path = args.output_dir / name
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8")
    print(f"Generated {len(outputs)} Egern YAML rule sets")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
