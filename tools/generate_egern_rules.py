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

LABEL_RE = re.compile(r"^[A-Za-z0-9!_-]+$")
ATTR_RE = re.compile(r"^!?[A-Za-z0-9_-]+$")
COUNTRY_RE = re.compile(r"^[A-Z]{2}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")

DOMAIN_FIELDS = {
    "domain": "domain_set",
    "domain_suffix": "domain_suffix_set",
    "domain_keyword": "domain_keyword_set",
    "domain_regex": "domain_regex_set",
}

# Internal mode allowlist: source_id -> the only license accepted for it.
# Anything else (unknown source, review/restricted/blocked/
# approved-with-obligations, wrong license) is rejected fail-closed.
ALLOWED_INTERNAL_SOURCES = {
    "geosite.v2fly.domain-list-community": "MIT",
    "geoip.ipverse.as-ip-blocks": "CC0-1.0",
    "geoip.ipverse.as-metadata": "CC0-1.0",
    "geoip.ipverse.country-ip-blocks": "CC0-1.0",
    "geoip.ipverse.geo-ip-blocks": "CC0-1.0",
}
V2FLY_SOURCE_ID = "geosite.v2fly.domain-list-community"
ALLOWED_GEOSITE_SOURCE_FAMILIES = {
    "v2fly",
    "geosite.v2fly",
    "domain-list-community",
    "v2fly-domain-list-community",
    V2FLY_SOURCE_ID,
}
INTERNAL_GEOIP_SEMANTICS = {
    "asn-origin-prefix",
    "asn-origin-metadata",
    "rir-delegated-country",
    "rir-delegated-country-metadata",
    "network-registration-country",
    "network-registration-country-metadata",
    "asn-registration-metadata",
}
COUNTRY_METADATA_SEMANTICS = {
    "rir-delegated-country-metadata",
    "network-registration-country-metadata",
}
EXCLUDED_REASONS = {
    "asn-origin-prefix": "per-ASN files are not generated in stage 1; data stays in the snapshot",
    "country-metadata": "metadata records do not produce client rules",
}
FORBIDDEN_OUTPUT_COMPONENTS = {"dist", "public", "raw"}


def require_publishable(record: dict[str, Any]) -> None:
    if record.get("public_export_allowed") is not True:
        raise ValueError("record is not approved for public export")
    if record.get("license_status") != "approved":
        raise ValueError("record license status is not approved")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_internal_manifest(manifest: Any) -> dict[str, dict[str, Any]]:
    """Validate the gate-critical fields of an internal snapshot manifest.

    Unknown extra fields are tolerated so the Database side can evolve the
    manifest without breaking this consumer; required fields and every
    license/publication gate are enforced strictly.
    """
    if not isinstance(manifest, dict):
        raise ValueError("snapshot manifest must be a JSON object")
    required = [
        "schema_version", "snapshot_kind", "build_id", "generated_at",
        "publication_target", "public_export", "source_repository",
        "database_repository", "sources", "data_files",
    ]
    missing = [key for key in required if key not in manifest]
    if missing:
        raise ValueError(f"snapshot manifest is missing required fields: {missing}")
    if manifest.get("public_export") is not False:
        raise ValueError("internal snapshot manifest must have public_export=false")
    if manifest.get("publication_target") != "internal":
        raise ValueError("internal snapshot manifest must have publication_target=internal")
    for key in ("schema_version", "snapshot_kind", "build_id", "generated_at"):
        if not isinstance(manifest.get(key), str) or not manifest[key]:
            raise ValueError(f"snapshot manifest field {key} must be a non-empty string")
    source_repo = manifest.get("source_repository")
    if not isinstance(source_repo, dict) or not source_repo.get("repository") \
            or not source_repo.get("commit_sha"):
        raise ValueError("snapshot manifest source_repository needs repository and commit_sha")
    database_repo = manifest.get("database_repository")
    if not isinstance(database_repo, dict) or not database_repo.get("commit_sha"):
        raise ValueError("snapshot manifest database_repository needs commit_sha")
    for key, kind in (("counts", dict), ("generation", dict), ("validation", dict)):
        if key in manifest and not isinstance(manifest[key], kind):
            raise ValueError(f"snapshot manifest field {key} must be an object")
    if "excluded_from_client" in manifest \
            and not isinstance(manifest["excluded_from_client"], list):
        raise ValueError("snapshot manifest excluded_from_client must be a list")
    validation = manifest.get("validation")
    if isinstance(validation, dict) and "status" in validation \
            and validation["status"] not in {"passed", "pass", "ok", "success"}:
        raise ValueError("snapshot manifest validation status is not passed")

    sources = manifest.get("sources")
    if not isinstance(sources, list) or not sources:
        raise ValueError("snapshot manifest sources must be a non-empty list")
    sources_by_id: dict[str, dict[str, Any]] = {}
    for source in sources:
        if not isinstance(source, dict):
            raise ValueError("snapshot manifest source entries must be objects")
        source_id = source.get("source_id")
        if source_id not in ALLOWED_INTERNAL_SOURCES:
            raise ValueError(f"source is not in the internal allowlist: {source_id!r}")
        if source_id in sources_by_id:
            raise ValueError(f"duplicate source in snapshot manifest: {source_id}")
        expected_license = ALLOWED_INTERNAL_SOURCES[source_id]
        if source.get("license") != expected_license:
            raise ValueError(
                f"source {source_id} license must be {expected_license}, "
                f"got {source.get('license')!r}")
        if source.get("license_status") != "approved":
            raise ValueError(
                f"source {source_id} license_status must be approved, "
                f"got {source.get('license_status')!r}")
        if not isinstance(source.get("upstream_commit"), str) \
                or not source["upstream_commit"]:
            raise ValueError(f"source {source_id} is missing upstream_commit")
        sources_by_id[source_id] = source

    data_files = manifest.get("data_files")
    if not isinstance(data_files, list) or not data_files:
        raise ValueError("snapshot manifest data_files must be a non-empty list")
    seen_paths: set[str] = set()
    for entry in data_files:
        if not isinstance(entry, dict):
            raise ValueError("snapshot manifest data_files entries must be objects")
        for key in ("path", "role", "source_id", "sha256"):
            if key not in entry:
                raise ValueError(f"snapshot manifest data_file is missing {key}: {entry!r}")
        path = entry["path"]
        if not isinstance(path, str) or not path or path.startswith("/") \
                or ".." in Path(path).parts:
            raise ValueError(f"snapshot manifest data_file path is not a safe relative path: {path!r}")
        if path in seen_paths:
            raise ValueError(f"duplicate data_file path in snapshot manifest: {path}")
        seen_paths.add(path)
        kind = classify_data_file(entry)  # rejects unknown roles / source-role mismatch
        # Multi-source auxiliary files (e.g. Database geoip/source-snapshots.json,
        # role geoip-source-snapshots) carry source_id=null in the snapshot
        # manifest schema. Null is tolerated only for auxiliary files, which
        # produce no client rules; records/canonical/source-files must still
        # name a declared allowlisted source (fail-closed).
        if entry["source_id"] is None:
            if kind != "auxiliary":
                raise ValueError(
                    f"data_file {path} with source_id=null must be auxiliary, "
                    f"got kind {kind!r}")
        elif entry["source_id"] not in sources_by_id:
            raise ValueError(
                f"data_file {path} references undeclared source {entry['source_id']!r}")
        if not isinstance(entry["sha256"], str) or not SHA256_RE.match(entry["sha256"]):
            raise ValueError(f"data_file {path} sha256 must be 64 lowercase hex chars")
    return sources_by_id


def classify_data_file(entry: dict[str, Any]) -> str:
    """Map a manifest data_file to geosite-canonical / geoip-records /
    geoip-source-files / auxiliary, tolerating role naming variants."""
    role = str(entry.get("role", "")).lower()
    path = str(entry.get("path", "")).lower()
    source_id = entry.get("source_id")
    if any(token in role for token in
           ("summary", "license", "attribution", "source-snapshots", "auxiliary")) \
            and "record" not in role and "canonical" not in role:
        kind = "auxiliary"
    elif "source-file" in role or "source_files" in role \
            or path.endswith(".source-files.jsonl"):
        kind = "geoip-source-files"
    elif "geosite" in role or "canonical" in role:
        kind = "geosite-canonical"
    elif "record" in role or path.endswith(".records.jsonl"):
        kind = "geoip-records"
    elif any(token in role for token in ("license", "summary", "attribution", "auxiliary")):
        kind = "auxiliary"
    else:
        raise ValueError(f"unknown data_file role: {entry.get('role')!r} for {entry.get('path')!r}")
    if kind == "geosite-canonical" and source_id != V2FLY_SOURCE_ID:
        raise ValueError("geosite-canonical data_file must come from the v2fly source")
    if kind in {"geoip-records", "geoip-source-files"} \
            and not str(source_id).startswith("geoip.ipverse."):
        raise ValueError(f"{kind} data_file must come from an ipverse source")
    return kind


def load_internal_manifest(path: Path) -> tuple[dict[str, Any], dict[str, dict[str, Any]], bytes]:
    raw = path.read_bytes()
    try:
        manifest = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"snapshot manifest is not valid JSON: {path}") from exc
    sources_by_id = validate_internal_manifest(manifest)
    return manifest, sources_by_id, raw


def require_internal_record(
    record: dict[str, Any],
    source_id: str | None = None,
) -> None:
    """Internal-mode record gate. License is derived from the manifest by the
    caller; a record claiming public export or a non-approved license status
    contradicts the internal snapshot and is rejected fail-closed."""
    if "public_export_allowed" in record and record["public_export_allowed"] is not False:
        raise ValueError("internal record must have public_export_allowed=false")
    if "license_status" in record and record["license_status"] != "approved":
        raise ValueError("internal record license status is not approved")
    kind = record.get("dataset_kind")
    if kind == "geosite":
        if source_id is not None and source_id != V2FLY_SOURCE_ID:
            raise ValueError("geosite canonical records must come from the v2fly source")
        family = record.get("source_family")
        if not isinstance(family, str) or "sing" in family.lower() or (
                family not in ALLOWED_GEOSITE_SOURCE_FAMILIES
                and "v2fly" not in family.lower()):
            raise ValueError(f"geosite source_family is not in the internal allowlist: {family!r}")
        snapshots = record.get("source_snapshots")
        if not isinstance(snapshots, list) or not snapshots:
            raise ValueError("geosite canonical record is missing source_snapshots provenance")
        for snapshot in snapshots:
            if not isinstance(snapshot, dict) \
                    or snapshot.get("license_status") != "approved":
                raise ValueError("geosite source_snapshot license status is not approved")
            if snapshot.get("license") not in (None, "MIT"):
                raise ValueError("geosite source_snapshot license must be MIT")
            snapshot_source = snapshot.get("source_id")
            if snapshot_source is not None and (
                    not isinstance(snapshot_source, str)
                    or "sing" in snapshot_source.lower()
                    or "v2fly" not in snapshot_source.lower()):
                raise ValueError("geosite source_snapshot is not from the v2fly source")
    elif kind in {"ip-prefix", "asn-metadata", "country-metadata"}:
        if source_id is not None and not source_id.startswith("geoip.ipverse."):
            raise ValueError("geoip records must come from an ipverse source")
        semantics = record.get("semantics")
        if semantics not in INTERNAL_GEOIP_SEMANTICS:
            raise ValueError(f"geoip semantics is not in the internal allowlist: {semantics!r}")
    elif kind == "geoip-country" or record.get("semantics") == "ip-geolocation-country":
        raise ValueError("geoip_set (true geolocation) must not be generated in internal mode")
    else:
        raise ValueError(f"unsupported internal record dataset_kind: {kind}")


def internal_excluded_key(record: dict[str, Any]) -> str | None:
    """Semantics excluded from stage-1 client output but counted/registered."""
    if record.get("semantics") == "asn-origin-prefix":
        return "asn-origin-prefix"
    if record.get("dataset_kind") == "country-metadata" \
            or record.get("semantics") in COUNTRY_METADATA_SEMANTICS:
        return "country-metadata"
    return None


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
    """All (field, value, namespace) placements; attribute variants also join the base label set."""
    classified = classify(record, mode=mode)
    if classified is None:
        return []
    field, value, namespace = classified
    placements = [(field, value, namespace)]
    if record.get("dataset_kind") == "geosite" and "@" in namespace:
        placements.append((field, value, namespace.split("@", 1)[0]))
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
        return output_dir
    return output_dir / "internal" / "egern"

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

    target.parent.mkdir(parents=True, exist_ok=True)
    staging = target.parent / f".egern-staging-{os.getpid()}"
    backup = target.parent / f".egern-previous-{os.getpid()}"
    for stale in (staging, backup):
        if stale.exists():
            shutil.rmtree(stale)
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
        if backup.exists():
            shutil.rmtree(backup)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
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
