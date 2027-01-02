#!/usr/bin/env python3
"""Render semantically safe Egern native YAML rule-set fragments from approved records.

Two modes:

- ``public`` (default): unchanged public gate. Every record must carry
  ``public_export_allowed=true`` and ``license_status=approved``.
- ``internal``: a narrower, separate path for internal validation only. It
  requires a Database internal snapshot manifest with
  ``public_export=false`` / ``publication_target=internal``, an allowlisted
  source set (v2fly MIT + ipverse CC0-1.0, all ``approved``), and an input
  file whose sha256 matches a manifest ``data_files`` entry. Record license
  status is derived from the manifest, never trusted from the record itself.
  Output is forced under ``<output-dir>/internal/egern/`` with an
  ``INTERNAL_ONLY.txt`` marker. There is no force/skip flag.
"""
from __future__ import annotations
import argparse
import hashlib
import ipaddress
import json
import os
import re
import shutil
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
from internal_snapshot import (  # noqa: E402,F401
    ALLOWED_GEOSITE_SOURCE_FAMILIES,
    ALLOWED_INTERNAL_SOURCES,
    ATTR_RE,
    COUNTRY_METADATA_SEMANTICS,
    COUNTRY_RE,
    DOMAIN_FIELDS,
    EXCLUDED_REASONS,
    FORBIDDEN_OUTPUT_COMPONENTS,
    INTERNAL_GEOIP_SEMANTICS,
    LABEL_RE,
    SHA256_RE,
    V2FLY_SOURCE_ID,
    classify_data_file,
    internal_excluded_key,
    load_internal_manifest,
    require_internal_record,
    safe_rmtree,
    validate_relative_file_name,
    sha256_file,
    validate_internal_manifest,
)

def require_publishable(record: dict[str, Any]) -> None:
    if record.get("public_export_allowed") is not True:
        raise ValueError("record is not approved for public export")
    if record.get("license_status") != "approved":
        raise ValueError("record license status is not approved")


def classify(record: dict[str, Any], mode: str = "public") -> tuple[str, str, str] | None:
    if mode == "public":
        require_publishable(record)
    elif mode == "internal":
        require_internal_record(record)
    else:
        raise ValueError(f"unknown mode: {mode!r}")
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
        if mode == "internal" and semantics == "asn-origin-prefix":
            raise ValueError("asn-origin-prefix is excluded from internal client output")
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
            if mode == "internal":
                raise ValueError("geoip_set (true geolocation) must not be generated in internal mode")
            if family not in {4, 6}:
                raise ValueError("GeoIP prefix has unsupported address_family")
            return ("ip_cidr_set" if family == 4 else "ip_cidr6_set"), prefix, f"geoip-prefix/{record.get('country_code','unknown')}"
        if semantics == "service-prefix":
            # Loyalsoldier/geoip GEOIP service sets (user-approved
            # 2027-01-02, CC-BY-SA-4.0/GPL-3.0 + MaxMind
            # attribution): explicit CIDR sets under
            # geoip-service/<service>, never geoip_set and never
            # merged into geoip-country/rir-country.
            if family not in {4, 6}:
                raise ValueError("GEOIP service prefix has unsupported address_family")
            category = record.get("category")
            if category not in {"cloudflare", "cloudfront", "facebook", "fastly", "google", "netflix", "private", "telegram", "tor", "twitter"}:
                raise ValueError(
                    "service-prefix record requires category in "
                    "cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter")
            return ("ip_cidr_set" if family == 4 else "ip_cidr6_set"), prefix, f"geoip-service/{category}"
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
        if mode == "internal":
            raise ValueError("geoip_set (true geolocation) must not be generated in internal mode")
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
                     "asn-origin-metadata": "asn-origin-metadata"}.get(semantics)
        if namespace is None:
            if mode == "internal":
                raise ValueError(f"unsupported internal asn-metadata semantics: {semantics}")
            namespace = "asn"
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

def classify_all(record: dict[str, Any], mode: str = "public") -> list[tuple[str, str, str]]:
    """All (field, value, namespace) placements.

    Attribute variants also join the base label set, and every
    single-attribute derived variant label@a (a in rule_attributes)
    is placed as well, mirroring internal_snapshot.collect_ir:
    label@a == {rules of label whose attributes contain a} (sing
    A+C derivation from v2fly MIT data, 2027-01-02).
    """
    classified = classify(record, mode=mode)
    if classified is None:
        return []
    field, value, namespace = classified
    placements = [(field, value, namespace)]
    if record.get("dataset_kind") == "geosite" and "@" in namespace:
        base = namespace.split("@", 1)[0]
        placements.append((field, value, base))
        for attr in sorted(set(record.get("rule_attributes") or [])):
            derived = f"{base}@{attr}"
            if derived != namespace:
                placements.append((field, value, derived))
    return placements

def group_rule_sets(
    records: Iterable[dict[str, Any]], mode: str = "public"
) -> dict[tuple[str, str], set[str]]:
    grouped: dict[tuple[str, str], set[str]] = {}
    for record in records:
        for field, value, namespace in classify_all(record, mode=mode):
            grouped.setdefault((namespace, field), set()).add(value)
    return grouped

def build_rule_sets(records: Iterable[dict[str, Any]], mode: str = "public") -> dict[str, str]:
    grouped = group_rule_sets(records, mode=mode)
    return {
        f"{namespace}.{field}.yaml": render_rule_set(field, values)
        for (namespace, field), values in sorted(grouped.items())
    }

def collect_internal_rule_sets(
    items: Iterable[tuple[dict[str, Any], str]],
) -> tuple[dict[tuple[str, str], set[str]], Counter, int]:
    """Group (record, manifest source_id) pairs under internal gates.

    License status is derived from the manifest allowlist, not trusted from
    the record. Excluded semantics are counted, never rendered.
    """
    grouped: dict[tuple[str, str], set[str]] = {}
    excluded: Counter = Counter()
    total = 0
    for record, source_id in items:
        if source_id not in ALLOWED_INTERNAL_SOURCES:
            raise ValueError(f"source is not in the internal allowlist: {source_id!r}")
        require_internal_record(record, source_id=source_id)
        total += 1
        excluded_key = internal_excluded_key(record)
        if excluded_key is not None:
            excluded[excluded_key] += 1
            continue
        derived = dict(record)
        derived["license"] = ALLOWED_INTERNAL_SOURCES[source_id]
        derived["license_status"] = "approved"
        derived["public_export_allowed"] = False
        for field, value, namespace in classify_all(derived, mode="internal"):
            if field == "geoip_set":
                raise ValueError("geoip_set must not be generated in internal mode")
            grouped.setdefault((namespace, field), set()).add(value)
    return grouped, excluded, total

def render_grouped(grouped: dict[tuple[str, str], set[str]]) -> dict[str, str]:
    outputs = {
        f"{namespace}.{field}.yaml": render_rule_set(field, values)
        for (namespace, field), values in sorted(grouped.items())
    }
    for name, content in outputs.items():
        if ".geoip_set." in name or content.startswith("geoip_set:"):
            raise ValueError("geoip_set must not be generated in internal mode")
    return outputs

def resolve_internal_output_dir(output_dir: Path) -> Path:
    parts = [part.lower() for part in output_dir.parts]
    forbidden = [part for part in parts if part in FORBIDDEN_OUTPUT_COMPONENTS]
    if forbidden:
        raise ValueError(
            f"internal output must not be written under a {forbidden[0]}/ path: {output_dir}")
    if len(parts) >= 2 and parts[-2:] == ["internal", "egern"]:
        target = output_dir
    else:
        target = output_dir / "internal" / "egern"
    if target.is_symlink() or target.parent.is_symlink():
        raise ValueError(
            f"internal output path must not be a symlink: {target}")
    resolved_parts = [p.lower() for p in target.resolve().parts]
    if len(resolved_parts) < 2 or resolved_parts[-2:] != ["internal", "egern"]:
        raise ValueError(
            f"internal output must resolve under internal/egern/: {output_dir}")
    return target

def write_internal_outputs(
    output_dir: Path,
    outputs: dict[str, str],
    manifest: dict[str, Any],
    manifest_raw: bytes,
    excluded: Counter,
) -> Path:
    """Write internal Egern outputs atomically, preserving the previous
    version until the new one is complete."""
    target = resolve_internal_output_dir(output_dir)
    for name, content in outputs.items():
        if ".geoip_set." in name or content.startswith("geoip_set:"):
            raise ValueError("geoip_set must not be generated in internal mode")
    build_id = manifest["build_id"]
    sources = sorted(manifest["sources"], key=lambda s: s["source_id"])
    internal_only = "\n".join([
        "INTERNAL ONLY - NOT FOR PUBLIC DISTRIBUTION",
        "public_export=false",
        "publication_target=internal",
        f"build_id={build_id}",
        f"snapshot_generated_at={manifest['generated_at']}",
        "sources:",
        *[f"  - {s['source_id']} license={s['license']} "
          f"license_status={s['license_status']} upstream_commit={s['upstream_commit']}"
          for s in sources],
        "Registered-country CIDR sets (rir-country/, network-registration-country/)",
        "are registration semantics, not IP geolocation; no geoip_set is generated.",
        "",
    ])
    files = []
    for name in sorted(outputs):
        content = outputs[name].encode("utf-8")
        files.append({
            "path": name,
            "value_count": sum(1 for line in outputs[name].splitlines()
                               if line.startswith("  - ")),
            "size_bytes": len(content),
            "sha256": hashlib.sha256(content).hexdigest(),
        })
    product_manifest = {
        "schema_version": "1.0.0",
        "kind": "internal-egern-output",
        "public_export": False,
        "publication_target": "internal",
        "build_id": build_id,
        "snapshot_generated_at": manifest["generated_at"],
        "snapshot_manifest_sha256": hashlib.sha256(manifest_raw).hexdigest(),
        "sources": [
            {"source_id": s["source_id"], "license": s["license"],
             "license_status": s["license_status"],
             "upstream_commit": s["upstream_commit"]}
            for s in sources
        ],
        "file_count": len(files),
        "total_values": sum(f["value_count"] for f in files),
        "geoip_set_generated": False,
        "excluded_from_client": [
            {"semantics": key, "record_count": int(excluded.get(key, 0)),
             "reason": EXCLUDED_REASONS[key]}
            for key in sorted(EXCLUDED_REASONS)
        ],
        "files": files,
    }
    all_files: dict[str, bytes] = {
        name: content.encode("utf-8") for name, content in outputs.items()
    }
    all_files["INTERNAL_ONLY.txt"] = internal_only.encode("utf-8")
    all_files["snapshot-manifest.json"] = manifest_raw
    all_files["internal-egern-manifest.json"] = (
        json.dumps(product_manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")

    for name in all_files:
        validate_relative_file_name(name)
    if target.is_symlink() or target.parent.is_symlink():
        raise ValueError(
            f"internal output path must not be a symlink: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    staging = target.parent / f".egern-staging-{os.getpid()}"
    backup = target.parent / f".egern-previous-{os.getpid()}"
    pattern = r"\.egern-(?:staging|previous)-\d+"
    for stale in (staging, backup):
        safe_rmtree(stale, expected_parent=target.parent,
                    name_pattern=pattern)
    try:
        for name, content in sorted(all_files.items()):
            destination = staging / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(content)
        if target.exists():
            os.replace(target, backup)
        try:
            os.replace(staging, target)
        except Exception:
            if backup.exists() and not target.exists():
                os.replace(backup, target)
            raise
        safe_rmtree(backup, expected_parent=target.parent,
                    name_pattern=pattern)
    finally:
        safe_rmtree(staging, expected_parent=target.parent,
                    name_pattern=pattern)
    return target

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Approved canonical records JSONL")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--mode", choices=["public", "internal"], default="public",
                        help="public (default) keeps the public export gate; "
                             "internal requires --snapshot-manifest")
    parser.add_argument("--snapshot-manifest", type=Path, default=None,
                        help="Database internal snapshot manifest (internal mode only)")
    args = parser.parse_args(argv)
    if args.mode == "public":
        if args.snapshot_manifest is not None:
            raise ValueError("--snapshot-manifest is only valid with --mode internal")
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
    # internal mode
    if args.snapshot_manifest is None:
        raise ValueError("--mode internal requires --snapshot-manifest")
    manifest, _sources, manifest_raw = load_internal_manifest(args.snapshot_manifest)
    resolve_internal_output_dir(args.output_dir)  # fail before reading input
    input_sha = sha256_file(args.input)
    matches = [
        entry for entry in manifest["data_files"]
        if entry["sha256"] == input_sha
        and classify_data_file(entry) in {"geosite-canonical", "geoip-records"}
    ]
    if not matches:
        raise ValueError(
            "input file sha256 does not match any records data_file in the snapshot manifest")
    source_ids = {entry["source_id"] for entry in matches}
    if len(source_ids) != 1:
        raise ValueError("input file sha256 matches multiple snapshot sources; refusing")
    source_id = source_ids.pop()
    with args.input.open(encoding="utf-8") as fh:
        records = (json.loads(line) for line in fh if line.strip())
        grouped, excluded, _total = collect_internal_rule_sets(
            (record, source_id) for record in records)
    outputs = render_grouped(grouped)
    target = write_internal_outputs(
        args.output_dir, outputs, manifest, manifest_raw, excluded)
    print(f"Generated {len(outputs)} internal Egern YAML rule sets in {target} "
          f"(excluded: {dict(sorted(excluded.items()))})")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
