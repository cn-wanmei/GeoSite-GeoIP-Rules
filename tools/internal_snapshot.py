#!/usr/bin/env python3
"""Shared fail-closed gate layer for internal client renderers (stage 3.0).

Single source of truth for: internal snapshot manifest validation
(public_export=false, publication_target=internal, snapshot_kind
allowlist = internal-production only -- merged/review snapshots are
rejected), source allowlist (v2fly MIT + ipverse CC0-1.0 +
felixonmars dnsmasq-china-list WTFPL + DB-IP Country Lite CC-BY-4.0
with mandatory attribution + Loyalsoldier/geoip GEOIP service sets
CC-BY-SA-4.0/GPL-3.0 with MaxMind attribution, approved only; sing review
data is not allowlisted and cannot enter), data_file
sha256/size/record_count verification, geoip source_file_id referential
integrity, neutral grouped IR, per-client capability matrix and
unsupported-report accounting, attribution sidecars, and atomic
internal output writing under <output>/internal/<client>/.

No renderer may copy these gates; Mihomo/sing-box/Egern all consume
this module. There is no force/skip flag.
"""
from __future__ import annotations
import hashlib
import ipaddress
import json
import os
import re
import shutil
from collections import Counter
from pathlib import Path
from typing import Any, Iterable, Iterator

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
    # User-approved 2027-01-02 (stage C + google/apple-cn补齐):
    # felixonmars dnsmasq-china-list, WTFPL, distributed only as the
    # standalone china-list (domain_suffix) and google-cn/apple-cn
    # (domain/full exact, MetaCubeX-equivalent) categories (never
    # merged into cn/geolocation-cn or google/apple).
    "geosite.felixonmars.dnsmasq-china-list": "WTFPL",
    "geoip.ipverse.as-ip-blocks": "CC0-1.0",
    "geoip.ipverse.as-metadata": "CC0-1.0",
    "geoip.ipverse.country-ip-blocks": "CC0-1.0",
    "geoip.ipverse.geo-ip-blocks": "CC0-1.0",
    # User-approved 2027-01-02 (task 4): DB-IP Country Lite, CC BY 4.0
    # approved-with-obligations upstream; distributed only as the
    # geoip-country category (IP geolocation country) with the DB-IP
    # attribution carried end to end, never merged into rir-country.
    "geoip.dbip.lite": "CC-BY-4.0",
    # User-approved 2027-01-02: Loyalsoldier/geoip GEOIP service
    # sets cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter, CC-BY-SA-4.0 + GPL-3.0
    # dual license (scope not divided upstream) with MaxMind
    # GeoLite2 attribution/EULA obligations; distributed only as
    # the geoip-service category, latest version only (superseded
    # versions destroyed within 30 days), never merged into
    # geoip-country or rir-country.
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
V2FLY_SOURCE_ID = "geosite.v2fly.domain-list-community"
CHINA_LIST_SOURCE_ID = "geosite.felixonmars.dnsmasq-china-list"
CHINA_LIST_LABEL = "china-list"
# felixonmars label -> the only matcher it may carry. google-cn /
# apple-cn are exact (domain/full) to stay equivalent to MetaCubeX
# meta-rules-dat; widening them to domain_suffix is rejected.
FELIXONMARS_LABEL_MATCHERS = {
    "china-list": "domain_suffix",
    "google-cn": "domain",
    "apple-cn": "domain",
}
GEOSITE_SOURCE_IDS = {V2FLY_SOURCE_ID, CHINA_LIST_SOURCE_ID}
ALLOWED_GEOSITE_SOURCE_FAMILIES = {
    "v2fly",
    "geosite.v2fly",
    "domain-list-community",
    "v2fly-domain-list-community",
    V2FLY_SOURCE_ID,
}
ALLOWED_CHINA_LIST_SOURCE_FAMILIES = {
    "felixonmars",
    "geosite.felixonmars",
    "dnsmasq-china-list",
    "felixonmars-dnsmasq-china-list",
    CHINA_LIST_SOURCE_ID,
}
INTERNAL_GEOIP_SEMANTICS = {
    "asn-origin-prefix",
    "asn-origin-metadata",
    "rir-delegated-country",
    "rir-delegated-country-metadata",
    "network-registration-country",
    "network-registration-country-metadata",
    "asn-registration-metadata",
    "ip-geolocation-country",
    "service-prefix",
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

SAFE_COMPONENT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def validate_safe_component(value: str, what: str) -> str:
    """A single path component (build_id, client, version name): no
    separators, no absolute path, no "." / ".." traversal."""
    if not isinstance(value, str) or value in (".", "..") \
            or not SAFE_COMPONENT_RE.fullmatch(value):
        raise ValueError(f"unsafe {what} (must be one path component): "
                         f"{value!r}")
    return value


def validate_relative_file_name(name: str) -> str:
    """A relative file path inside an output tree: no absolute path, no
    ".." / "." / empty components, no backslash separators."""
    if not isinstance(name, str) or not name or "\\" in name \
            or "\x00" in name:
        raise ValueError(f"unsafe output file name: {name!r}")
    parts = name.split("/")
    if name.startswith("/") or any(p in ("", ".", "..") for p in parts):
        raise ValueError(f"unsafe output file name: {name!r}")
    return name


def safe_rmtree(path: Path, *, expected_parent: Path,
                allowed_names: set[str] | None = None,
                name_pattern: str | None = None) -> None:
    """Delete a directory tree only if it is exactly where the caller
    expects: a real (non-symlink) direct child of ``expected_parent``
    with an allowed name. Refuses the filesystem root, the expected
    parent itself, anything outside it, and symlinks (a pre-planted
    symlink or a manifest-controlled ``../`` / absolute path must never
    turn cleanup into arbitrary-directory deletion). Missing path is a
    no-op."""
    path = Path(path)
    if path.is_symlink():
        raise ValueError(f"refusing to delete symlink: {path}")
    if not path.exists():
        return
    if not path.is_dir():
        raise ValueError(f"refusing to delete non-directory: {path}")
    resolved = path.resolve()
    parent = Path(expected_parent).resolve()
    if resolved == Path(resolved.anchor) or resolved == parent \
            or resolved.parent != parent:
        raise ValueError(
            f"refusing to delete outside expected root {parent}: {path}")
    if allowed_names is not None and path.name not in allowed_names:
        raise ValueError(f"refusing to delete unexpected name: {path}")
    if name_pattern is not None \
            and not re.fullmatch(name_pattern, path.name):
        raise ValueError(f"refusing to delete unexpected name: {path}")
    shutil.rmtree(resolved)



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
    if "snapshot_kind" in manifest \
            and manifest.get("snapshot_kind") != "internal-production":
        raise ValueError(
            "snapshot_kind is not in the renderer allowlist "
            f"(only internal-production): {manifest.get('snapshot_kind')!r}; "
            "merged/review snapshots must never reach a client renderer")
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
        if source_id == DBIP_SOURCE_ID:
            if not isinstance(source.get("upstream_release"), str) \
                    or not source["upstream_release"]:
                raise ValueError(
                    "DB-IP source is missing upstream_release pin")
            if source.get("attribution_text") != DBIP_ATTRIBUTION:
                raise ValueError(
                    "DB-IP source attribution_text must be "
                    f"{DBIP_ATTRIBUTION!r} (CC BY 4.0 obligation)")
        elif not isinstance(source.get("upstream_commit"), str) \
                or not source["upstream_commit"]:
            raise ValueError(f"source {source_id} is missing upstream_commit")
        if source_id == LOYAL_SOURCE_ID:
            if not isinstance(source.get("upstream_release"), str) \
                    or not source["upstream_release"]:
                raise ValueError(
                    "Loyalsoldier source is missing upstream_release pin")
            if source.get("attribution_text") != LOYAL_ATTRIBUTION:
                raise ValueError(
                    "Loyalsoldier source attribution_text must be "
                    f"{LOYAL_ATTRIBUTION!r} (CC-BY-SA/GPL + MaxMind "
                    "obligation)")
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
    if kind == "geosite-canonical" and source_id not in GEOSITE_SOURCE_IDS:
        raise ValueError(
            "geosite-canonical data_file must come from the v2fly or "
            "felixonmars dnsmasq-china-list source")
    if kind in {"geoip-records", "geoip-source-files"} \
            and not (str(source_id).startswith("geoip.ipverse.")
                     or source_id in (DBIP_SOURCE_ID, LOYAL_SOURCE_ID)):
        raise ValueError(
            f"{kind} data_file must come from an ipverse, DB-IP or "
            "Loyalsoldier source")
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
        if source_id is not None and source_id not in GEOSITE_SOURCE_IDS:
            raise ValueError(
                "geosite canonical records must come from the v2fly or "
                "felixonmars dnsmasq-china-list source")
        # felixonmars labels are reserved for WTFPL data, and that
        # source may produce only those labels with their pinned
        # matchers (fail-closed both ways: WTFPL data must never leak
        # into v2fly categories, and china-list/google-cn/apple-cn
        # must never be filled from another source or widened).
        is_china_list = source_id == CHINA_LIST_SOURCE_ID or (
            source_id is None
            and record.get("target_label") in FELIXONMARS_LABEL_MATCHERS)
        if is_china_list:
            label = record.get("target_label")
            if label not in FELIXONMARS_LABEL_MATCHERS:
                raise ValueError(
                    "felixonmars dnsmasq-china-list records must have "
                    f"target_label in {sorted(FELIXONMARS_LABEL_MATCHERS)}, "
                    f"got {label!r}")
            expected_matcher = FELIXONMARS_LABEL_MATCHERS[label]
            if record.get("matcher_type") != expected_matcher:
                raise ValueError(
                    f"{label} records must be {expected_matcher}, got "
                    f"{record.get('matcher_type')!r} (google-cn/apple-cn "
                    "are exact/full, china-list is suffix)")
            if record.get("rule_attributes"):
                raise ValueError(
                    f"{label} records must not carry rule_attributes")
            expected_family = ALLOWED_CHINA_LIST_SOURCE_FAMILIES
            family_token = ("felixonmars", "dnsmasq-china-list")
            expected_license = "WTFPL"
            source_name = "felixonmars dnsmasq-china-list"
        else:
            if record.get("target_label") in FELIXONMARS_LABEL_MATCHERS:
                raise ValueError(
                    f"target_label {record.get('target_label')} is "
                    "reserved for the felixonmars dnsmasq-china-list source")
            expected_family = ALLOWED_GEOSITE_SOURCE_FAMILIES
            family_token = ("v2fly",)
            expected_license = "MIT"
            source_name = "v2fly"
        family = record.get("source_family")
        if not isinstance(family, str) or "sing" in family.lower() or (
                family not in expected_family
                and not any(token in family.lower()
                            for token in family_token)):
            raise ValueError(f"geosite source_family is not in the internal allowlist: {family!r}")
        snapshots = record.get("source_snapshots")
        if not isinstance(snapshots, list) or not snapshots:
            raise ValueError("geosite canonical record is missing source_snapshots provenance")
        for snapshot in snapshots:
            if not isinstance(snapshot, dict) \
                    or snapshot.get("license_status") != "approved":
                raise ValueError("geosite source_snapshot license status is not approved")
            if snapshot.get("license") not in (None, expected_license):
                raise ValueError(
                    f"geosite source_snapshot license must be "
                    f"{expected_license}")
            snapshot_source = snapshot.get("source_id")
            if snapshot_source is not None and (
                    not isinstance(snapshot_source, str)
                    or "sing" in snapshot_source.lower()
                    or not any(token in snapshot_source.lower()
                               for token in family_token)):
                raise ValueError(
                    f"geosite source_snapshot is not from the "
                    f"{source_name} source")
    elif kind in {"ip-prefix", "asn-metadata", "country-metadata"}:
        semantics = record.get("semantics")
        if semantics not in INTERNAL_GEOIP_SEMANTICS:
            raise ValueError(f"geoip semantics is not in the internal allowlist: {semantics!r}")
        # Both directions fail closed: ip-geolocation-country
        # (geoip-country) comes from DB-IP only, and DB-IP produces
        # nothing else; registration semantics stay ipverse-only and
        # must never be relabelled as geolocation.
        if semantics == "ip-geolocation-country":
            if source_id is not None and source_id != DBIP_SOURCE_ID:
                raise ValueError(
                    "ip-geolocation-country records must come from the "
                    "DB-IP source only")
            if kind != "ip-prefix":
                raise ValueError(
                    "ip-geolocation-country records must be ip-prefix")
        elif source_id == DBIP_SOURCE_ID:
            raise ValueError(
                "DB-IP records must be ip-geolocation-country "
                "(geoip-country) only")
        # service-prefix (geoip-service) comes from Loyalsoldier
        # only, and Loyalsoldier produces nothing else; the four
        # service categories are pinned, country_code must be null
        # (never geolocation/registration country semantics).
        if semantics == "service-prefix":
            if source_id is not None and source_id != LOYAL_SOURCE_ID:
                raise ValueError(
                    "service-prefix records must come from the "
                    "Loyalsoldier source only")
            if kind != "ip-prefix" \
                    or record.get("category") not in LOYAL_CATEGORIES \
                    or record.get("country_code") is not None:
                raise ValueError(
                    "service-prefix records must be ip-prefix with "
                    "category in cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter "
                    "and no country_code")
        elif source_id == LOYAL_SOURCE_ID:
            raise ValueError(
                "Loyalsoldier records must be service-prefix "
                "(geoip-service) only")
        elif source_id is not None \
                and not source_id.startswith("geoip.ipverse.") \
                and source_id != DBIP_SOURCE_ID:
            raise ValueError("geoip records must come from an ipverse source")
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



# ---------------------------------------------------------------------------
# Neutral grouped IR + capability matrix + unsupported accounting (stage 3.0)
# ---------------------------------------------------------------------------

IR_MATCHERS = ("domain", "domain_suffix", "domain_keyword", "domain_regex",
               "ip_cidr4", "ip_cidr6", "asn")

# Capability matrix (official-docs review 2027-01-01; see
# docs/STAGE3_INTERNAL_ADAPTERS.md). Status: native / derived-lossy /
# unsupported-report / unsupported-reject. Egern stays research-* until
# real-device verification: the *_set rule-set file format is not
# documented in Egern's official docs.
CAPABILITY_MATRIX: dict[str, dict[str, str]] = {
    "mihomo-classical": {
        "domain": "native", "domain_suffix": "native",
        "domain_keyword": "native", "domain_regex": "native",
        "ip_cidr4": "native", "ip_cidr6": "native", "asn": "native",
        "asn-origin-prefix": "unsupported-report",
        "country-metadata": "unsupported-report",
        "label_attribute/logical/invert": "unsupported-reject",
        "registered-country-as-geoip": "unsupported-reject",
        "ip-geolocation-country": "native",
        "service-prefix": "native",
    },
    "mihomo-derived-mrs": {
        "domain": "native", "domain_suffix": "native",
        "domain_keyword": "derived-lossy", "domain_regex": "derived-lossy",
        "ip_cidr4": "derived-lossy", "ip_cidr6": "derived-lossy",
        "asn": "unsupported-report",
        "asn-origin-prefix": "unsupported-report",
        "country-metadata": "unsupported-report",
        "label_attribute/logical/invert": "unsupported-reject",
        "registered-country-as-geoip": "unsupported-reject",
        "ip-geolocation-country": "derived-lossy",
        "service-prefix": "derived-lossy",
    },
    "mihomo-geosite-dat": {
        "domain": "native", "domain_suffix": "native",
        "domain_keyword": "native", "domain_regex": "native",
        "ip_cidr4": "unsupported-report", "ip_cidr6": "unsupported-report",
        "asn": "unsupported-report",
        "asn-origin-prefix": "unsupported-report",
        "country-metadata": "unsupported-report",
        "label_attribute/logical/invert": "unsupported-reject",
        "registered-country-as-geoip": "unsupported-reject",
        "ip-geolocation-country": "derived-lossy",
        "service-prefix": "derived-lossy",
    },
    "sing-box": {
        "domain": "native", "domain_suffix": "native",
        "domain_keyword": "native", "domain_regex": "native",
        "ip_cidr4": "native", "ip_cidr6": "native",
        "asn": "unsupported-report",
        "asn-origin-prefix": "unsupported-report",
        "country-metadata": "unsupported-report",
        "label_attribute/logical/invert": "unsupported-reject",
        "registered-country-as-geoip": "unsupported-reject",
        "ip-geolocation-country": "native",
        "service-prefix": "native",
    },
    "egern": {
        "domain": "research-native", "domain_suffix": "research-native",
        "domain_keyword": "research-native",
        "domain_regex": "research-native",
        "ip_cidr4": "research-native", "ip_cidr6": "research-native",
        "asn": "research-native",
        "asn-origin-prefix": "unsupported-report",
        "country-metadata": "unsupported-report",
        "label_attribute/logical/invert": "unsupported-reject",
        "registered-country-as-geoip": "unsupported-reject",
        "ip-geolocation-country": "research-native",
        "service-prefix": "research-native",
    },
    # Stage 4 (official-docs review 2027-01-01; see
    # docs/STAGE4_INTERNAL_ADAPTERS.md). iOS clients have no desktop
    # kernel available here, so every rendered matcher stays
    # research-native until real-device verification; none of
    # Surge/Shadowrocket/Quantumult X/Loon documents a domain-regex
    # rule type, so domain_regex is unsupported-report (counted,
    # never silently dropped). Shadowrocket has no official public
    # rule-syntax documentation (App Store listing only); its line
    # forms follow the user's real-device format sample
    # (2027-01-02: DOMAIN/DOMAIN-SUFFIX/DOMAIN-KEYWORD and
    # IP-CIDR/IP-ASN with no-resolve, no policy field), with
    # IP-CIDR6,<cidr>,no-resolve as the consistent public
    # community rule-set convention (no official docs; see
    # docs/SHADOWROCKET_QUANTUMULTX_EVIDENCE_20270102.md).
    "surge": {
        "domain": "research-native", "domain_suffix": "research-native",
        "domain_keyword": "research-native",
        "domain_regex": "unsupported-report",
        "ip_cidr4": "research-native", "ip_cidr6": "research-native",
        "asn": "research-native",
        "asn-origin-prefix": "unsupported-report",
        "country-metadata": "unsupported-report",
        "label_attribute/logical/invert": "unsupported-reject",
        "registered-country-as-geoip": "unsupported-reject",
        "ip-geolocation-country": "research-native",
        "service-prefix": "research-native",
    },
    # Surge DOMAIN-SET derived product (official-docs review
    # 2027-01-02; docs/IOS_ADAPTER_DEEPENING.md): plain hostname list,
    # bare line = exact (DOMAIN), leading-dot line = itself +
    # subdomains (DOMAIN-SUFFIX); comments only # or //. It cannot
    # express keyword/regex/IP/ASN, so those are derived-lossy: the
    # RULE-SET main product carries them losslessly and the derived
    # set never changes main-product accounting. Research until
    # real-device verification, like the main product.
    "surge-domain-set": {
        "domain": "research-native", "domain_suffix": "research-native",
        "domain_keyword": "derived-lossy",
        "domain_regex": "derived-lossy",
        "ip_cidr4": "derived-lossy", "ip_cidr6": "derived-lossy",
        "asn": "derived-lossy",
        "asn-origin-prefix": "unsupported-report",
        "country-metadata": "unsupported-report",
        "label_attribute/logical/invert": "unsupported-reject",
        "registered-country-as-geoip": "unsupported-reject",
        "ip-geolocation-country": "derived-lossy",
        "service-prefix": "derived-lossy",
    },
    "shadowrocket": {
        "domain": "research-native", "domain_suffix": "research-native",
        "domain_keyword": "research-native",
        "domain_regex": "unsupported-report",
        "ip_cidr4": "research-native", "ip_cidr6": "research-native",
        "asn": "research-native",
        "asn-origin-prefix": "unsupported-report",
        "country-metadata": "unsupported-report",
        "label_attribute/logical/invert": "unsupported-reject",
        "registered-country-as-geoip": "unsupported-reject",
        "ip-geolocation-country": "research-native",
        "service-prefix": "research-native",
    },
    "quantumult-x": {
        "domain": "research-native", "domain_suffix": "research-native",
        "domain_keyword": "research-native",
        "domain_regex": "unsupported-report",
        "ip_cidr4": "research-native", "ip_cidr6": "research-native",
        "asn": "research-native",
        "asn-origin-prefix": "unsupported-report",
        "country-metadata": "unsupported-report",
        "label_attribute/logical/invert": "unsupported-reject",
        "registered-country-as-geoip": "unsupported-reject",
        "ip-geolocation-country": "research-native",
        "service-prefix": "research-native",
    },
    "loon": {
        "domain": "research-native", "domain_suffix": "research-native",
        "domain_keyword": "research-native",
        "domain_regex": "unsupported-report",
        "ip_cidr4": "research-native", "ip_cidr6": "research-native",
        "asn": "research-native",
        "asn-origin-prefix": "unsupported-report",
        "country-metadata": "unsupported-report",
        "label_attribute/logical/invert": "unsupported-reject",
        "registered-country-as-geoip": "unsupported-reject",
        "ip-geolocation-country": "research-native",
        "service-prefix": "research-native",
    },
    # V2Ray/Xray routing JSON + geosite.dat; real-parse verified
    # against pinned cores (docs/STAGE4_INTERNAL_ADAPTERS.md).
    # Neither core has an ASN routing matcher.
    "v2ray": {
        "domain": "native", "domain_suffix": "native",
        "domain_keyword": "native", "domain_regex": "native",
        "ip_cidr4": "native", "ip_cidr6": "native",
        "asn": "unsupported-report",
        "asn-origin-prefix": "unsupported-report",
        "country-metadata": "unsupported-report",
        "label_attribute/logical/invert": "unsupported-reject",
        "registered-country-as-geoip": "unsupported-reject",
        "ip-geolocation-country": "native",
        "service-prefix": "native",
    },
    "xray": {
        "domain": "native", "domain_suffix": "native",
        "domain_keyword": "native", "domain_regex": "native",
        "ip_cidr4": "native", "ip_cidr6": "native",
        "asn": "unsupported-report",
        "asn-origin-prefix": "unsupported-report",
        "country-metadata": "unsupported-report",
        "label_attribute/logical/invert": "unsupported-reject",
        "registered-country-as-geoip": "unsupported-reject",
        "ip-geolocation-country": "native",
        "service-prefix": "native",
    },
}

# Per-client unsupported reasons overriding UNSUPPORTED_REASONS.
UNSUPPORTED_REASONS_BY_CLIENT = {
    client: {
        "domain_regex": "client documents no domain-regex rule type "
                        "(official-docs review 2027-01-01); counted in "
                        "unsupported-report, never silently dropped",
    }
    for client in ("surge", "shadowrocket", "quantumult-x", "loon")
}
UNSUPPORTED_REASONS_BY_CLIENT["shadowrocket"]["domain_regex"] = (
    "no domain-regex form in the user's real-device Shadowrocket "
    "format sample (2027-01-02) and no official public rule-syntax "
    "documentation; counted in unsupported-report with actual "
    "values, never silently dropped")
UNSUPPORTED_REASONS_BY_CLIENT["surge-domain-set"] = {
    matcher: "Surge DOMAIN-SET is a plain hostname list (bare line = "
             "exact, leading-dot line = suffix; official manual, "
             "2027-01-02) and cannot express this matcher; kept "
             "losslessly in the Surge RULE-SET main product"
    for matcher in ("domain_keyword", "domain_regex",
                    "ip_cidr4", "ip_cidr6", "asn")
}
for _client in ("v2ray", "xray"):
    UNSUPPORTED_REASONS_BY_CLIENT[_client] = {
        "asn": "core routing has no ASN matcher field "
               "(official routing docs, 2027-01-01)",
    }

UNSUPPORTED_REASONS = {
    "asn": "client has no ASN matcher field in the rule-set format",
    "asn-origin-prefix": EXCLUDED_REASONS["asn-origin-prefix"],
    "country-metadata": EXCLUDED_REASONS["country-metadata"],
    "domain_keyword": "derived domain/ipcidr (.mrs) format cannot express keyword; kept in classical main product",
    "domain_regex": "derived domain/ipcidr (.mrs) format cannot express regex; kept in classical main product",
    "ip_cidr4": "derived ipcidr/.mrs no-resolve equivalence is not officially documented; classical main product carries explicit no-resolve",
    "ip_cidr6": "derived ipcidr/.mrs no-resolve equivalence is not officially documented; classical main product carries explicit no-resolve",
}


def classify_ir(record: dict[str, Any]) -> tuple[str, str, str] | None:
    """Neutral (namespace, matcher, value) placement; None = excluded.

    Mirrors the Egern namespace semantics exactly (attribute variants
    also join the base label) so every client means the same thing by
    the same namespace. ASN value is the bare number as a string.
    """
    kind = record.get("dataset_kind")
    if internal_excluded_key(record) is not None:
        return None
    if kind == "geosite":
        matcher = record.get("matcher_type")
        if matcher not in ("domain", "domain_suffix", "domain_keyword",
                           "domain_regex"):
            raise ValueError(f"unsupported geosite matcher: {matcher}")
        if record.get("label_attribute") or record.get("logical_context") \
                or record.get("invert"):
            raise ValueError(
                "geosite label_attribute/logical_context/invert semantics "
                "are unsupported-reject")
        label = record.get("target_label") or "geosite"
        if not isinstance(label, str) or not LABEL_RE.match(label):
            raise ValueError(f"invalid geosite target_label: {label!r}")
        attrs = record.get("rule_attributes") or []
        if not isinstance(attrs, list) or any(
                not isinstance(a, str) or not ATTR_RE.match(a) for a in attrs):
            raise ValueError(f"invalid geosite rule_attributes: {attrs!r}")
        value = record.get("matcher_value")
        if not isinstance(value, str) or not value:
            raise ValueError("geosite matcher_value must be a non-empty string")
        namespace = f"geosite/{label}"
        if attrs:
            namespace += "@" + "+".join(sorted(set(attrs)))
        return namespace, matcher, value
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
        if family not in {4, 6}:
            raise ValueError("IP prefix has unsupported address_family")
        if semantics in {"rir-delegated-country",
                         "network-registration-country",
                         "ip-geolocation-country"}:
            country = record.get("country_code")
            if not isinstance(country, str) or not COUNTRY_RE.match(country):
                raise ValueError(
                    "country CIDR record requires ISO alpha-2 country_code")
            base = {"rir-delegated-country": "rir-country",
                    "network-registration-country":
                        "network-registration-country",
                    "ip-geolocation-country": "geoip-country"}[semantics]
            return f"{base}/{country}", f"ip_cidr{family}", prefix
        if semantics == "service-prefix":
            category = record.get("category")
            if category not in LOYAL_CATEGORIES:
                raise ValueError(
                    "service-prefix record requires category in "
                    "cloudflare/cloudfront/facebook/fastly/google/netflix/private/telegram/tor/twitter")
            return f"geoip-service/{category}", f"ip_cidr{family}", prefix
        raise ValueError(f"unsupported IP prefix semantics: {semantics}")
    if kind == "asn-metadata":
        asn = record.get("asn")
        if not isinstance(asn, int) or isinstance(asn, bool) or asn < 0:
            raise ValueError("ASN metadata record has invalid ASN")
        namespace = {"asn-registration-metadata": "asn-registration",
                     "asn-origin-metadata": "asn-origin-metadata"}.get(
                         record.get("semantics"))
        if namespace is None:
            raise ValueError(
                f"unsupported internal asn-metadata semantics: {record.get('semantics')}")
        return namespace, "asn", str(asn)
    raise ValueError(f"unsupported internal record dataset_kind: {kind}")


def collect_ir(items: Iterable[tuple[dict[str, Any], str]]) -> dict[str, Any]:
    """Group (record, manifest source_id) pairs into neutral IR.

    Returns grouped {(namespace, matcher): set(values)}, excluded
    Counter, total record count, and per-(namespace, matcher) record
    counts (pre-dedup, variant records counted once under their variant
    namespace) for unsupported accounting.

    Attribute-variant derivation (sing A+C decision, 2027-01-02; sing
    data stays review-isolated, nothing here reads it): a geosite
    record with rule_attributes A is placed in the base label, in the
    exact-set variant label@a+b (legacy, retained), and in every
    single-attribute derived variant label@a for a in A.  Hence
    label@a == {rules of label whose attributes contain a} exactly --
    the same semantics as geosite.dat attribute filtering
    (GEOSITE,label@a).  Before this, label@a held only rules whose
    attribute set was exactly {a}, so labels whose a-rules all carry
    a second attribute (e.g. ads+telemetry) had no label@a category
    at all.  Derived placements are grouped-only: record_counts keeps
    one primary placement per record so unsupported accounting
    (input = rendered + unsupported + excluded) is unchanged; the
    dist gate re-derives per-file unsupported values from the grouped
    canonical sets, derived namespaces included.
    """
    grouped: dict[tuple[str, str], set[str]] = {}
    geosite_entries: dict[str, set[tuple[str, str, tuple[str, ...]]]] = {}
    record_counts: Counter = Counter()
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
        placed = classify_ir(record)
        assert placed is not None
        namespace, matcher, value = placed
        if record.get("dataset_kind") == "geosite":
            label = record.get("target_label") or "geosite"
            attrs = tuple(sorted(set(record.get("rule_attributes") or [])))
            geosite_entries.setdefault(label, set()).add((matcher, value, attrs))
        record_counts[(namespace, matcher)] += 1
        grouped.setdefault((namespace, matcher), set()).add(value)
        if namespace.startswith("geosite/") and "@" in namespace:
            base = namespace.split("@", 1)[0]
            grouped.setdefault((base, matcher), set()).add(value)
            # Single-attribute derived variants label@a (see docstring).
            for attr in sorted(set(record.get("rule_attributes") or [])):
                grouped.setdefault((f"{base}@{attr}", matcher),
                                   set()).add(value)
    return {"grouped": grouped, "excluded": excluded, "total_records": total,
            "record_counts": record_counts,
            "geosite_entries": geosite_entries}


def unsupported_entries(client_matrix: str, ir: dict[str, Any],
                        ) -> tuple[list[dict[str, Any]], int, int]:
    """Build unsupported-report entries from the capability matrix.

    Returns (entries, unsupported_record_count, rendered_record_count).
    derived-lossy entries are reported but their records still count as
    rendered (the main product carries them losslessly).
    """
    matrix = CAPABILITY_MATRIX[client_matrix]
    entries: list[dict[str, Any]] = []
    unsupported_records = 0
    rendered_records = 0
    for (namespace, matcher), count in sorted(ir["record_counts"].items()):
        status = matrix[matcher]
        if status == "unsupported-reject":
            raise ValueError(
                f"matcher {matcher} in {namespace} is unsupported-reject "
                f"for {client_matrix}")
        if status == "unsupported-report":
            unsupported_records += count
            entries.append({
                "namespace": namespace, "matcher": matcher,
                "record_count": int(count),
                "capability_status": status,
                "reason": UNSUPPORTED_REASONS_BY_CLIENT.get(
                    client_matrix, {}).get(
                    matcher, UNSUPPORTED_REASONS.get(matcher, "unsupported")),
            })
        else:
            rendered_records += count
            if status == "derived-lossy":
                entries.append({
                    "namespace": namespace, "matcher": matcher,
                    "record_count": int(count),
                    "capability_status": status,
                    "reason": UNSUPPORTED_REASONS_BY_CLIENT.get(
                        client_matrix, {}).get(
                        matcher,
                        UNSUPPORTED_REASONS.get(matcher, "derived-lossy")),
                })
    for semantics, count in sorted(ir["excluded"].items()):
        if count:
            entries.append({
                "namespace": None, "matcher": semantics,
                "record_count": int(count),
                "capability_status": "unsupported-report",
                "reason": UNSUPPORTED_REASONS.get(semantics, "excluded"),
            })
    entries.sort(key=lambda e: (e["namespace"] or "", e["matcher"]))
    return entries, unsupported_records, rendered_records


def verify_accounting(ir: dict[str, Any], unsupported_records: int,
                      rendered_records: int) -> None:
    """input = rendered + excluded + unsupported, or the build fails."""
    excluded_total = sum(int(v) for v in ir["excluded"].values())
    accounted = rendered_records + unsupported_records + excluded_total
    if accounted != ir["total_records"]:
        raise ValueError(
            f"unsupported accounting mismatch: input {ir['total_records']} != "
            f"rendered {rendered_records} + unsupported {unsupported_records} "
            f"+ excluded {excluded_total}")


# ---------------------------------------------------------------------------
# Snapshot loading (data_file verification + provenance + record stream)
# ---------------------------------------------------------------------------

def _iter_jsonl(path: Path) -> Iterator[dict[str, Any]]:
    with path.open(encoding="utf-8") as fh:
        for line_number, line in enumerate(fh, start=1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number} is not valid JSON") from exc
            if not isinstance(record, dict):
                raise ValueError(f"{path}:{line_number} is not a JSON object")
            yield record


def _count_jsonl(path: Path) -> int:
    count = 0
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                count += 1
    return count


def verify_data_files(manifest: dict[str, Any], snapshot_root: Path,
                      ) -> list[tuple[dict[str, Any], str, Path]]:
    verified = []
    root = snapshot_root.resolve()
    for entry in manifest["data_files"]:
        kind = classify_data_file(entry)
        path = (root / entry["path"]).resolve()
        if root not in path.parents and path != root:
            raise ValueError(f"data_file escapes the snapshot root: {entry['path']}")
        if not path.is_file():
            raise ValueError(f"data_file is missing from the snapshot: {entry['path']}")
        actual_sha = sha256_file(path)
        if actual_sha != entry["sha256"]:
            raise ValueError(
                f"data_file sha256 mismatch for {entry['path']}: "
                f"manifest {entry['sha256']}, actual {actual_sha}")
        if "size_bytes" in entry and entry["size_bytes"] != path.stat().st_size:
            raise ValueError(
                f"data_file size_bytes mismatch for {entry['path']}: "
                f"manifest {entry['size_bytes']}, actual {path.stat().st_size}")
        if "record_count" in entry and entry["path"].endswith(".jsonl"):
            actual_count = _count_jsonl(path)
            if entry["record_count"] != actual_count:
                raise ValueError(
                    f"data_file record_count mismatch for {entry['path']}: "
                    f"manifest {entry['record_count']}, actual {actual_count}")
        verified.append((entry, kind, path))
    return verified


def load_snapshot_ir(manifest_path: Path,
                     snapshot_root: Path | None = None) -> dict[str, Any]:
    """Full gate chain: manifest -> data_files -> provenance -> IR."""
    manifest, _sources, manifest_raw = load_internal_manifest(manifest_path)
    root = snapshot_root if snapshot_root is not None else manifest_path.parent
    verified = verify_data_files(manifest, root)
    source_file_ids: dict[str, set[str]] = {}
    for entry, kind, path in verified:
        if kind != "geoip-source-files":
            continue
        ids = source_file_ids.setdefault(entry["source_id"], set())
        for record in _iter_jsonl(path):
            file_id = record.get("source_file_id")
            if not isinstance(file_id, str) or not file_id:
                raise ValueError(
                    f"source-files record without source_file_id in {entry['path']}")
            ids.add(file_id)

    def record_items() -> Iterable[tuple[dict[str, Any], str]]:
        for entry, kind, path in verified:
            if kind not in {"geosite-canonical", "geoip-records"}:
                continue
            source_id = entry["source_id"]
            known_ids = None
            if kind == "geoip-records":
                if source_id not in source_file_ids:
                    raise ValueError(
                        f"geoip records for {source_id} have no source-files "
                        "data_file in the snapshot manifest")
                known_ids = source_file_ids[source_id]
            for record in _iter_jsonl(path):
                if known_ids is not None \
                        and record.get("source_file_id") not in known_ids:
                    raise ValueError(
                        f"geoip record references unknown source_file_id "
                        f"{record.get('source_file_id')!r} for {source_id}")
                yield record, source_id

    ir = collect_ir(record_items())
    for declared in manifest.get("excluded_from_client") or []:
        if not isinstance(declared, dict):
            continue
        semantics = declared.get("semantics")
        if semantics in {"asn-origin-prefix", "country-metadata"} \
                and "record_count" in declared \
                and declared["record_count"] != int(ir["excluded"].get(semantics, 0)):
            raise ValueError(
                f"excluded count mismatch for {semantics}: manifest "
                f"{declared['record_count']}, actual "
                f"{int(ir['excluded'].get(semantics, 0))}")
    ir.update({"manifest": manifest, "manifest_raw": manifest_raw,
               "snapshot_root": root})
    return ir


# ---------------------------------------------------------------------------
# Attribution sidecars + atomic internal output writing
# ---------------------------------------------------------------------------

def attribution_documents(manifest: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """ATTRIBUTION.md text + attribution.json object from manifest sources.

    Only allowlisted approved sources may appear; a review source (e.g.
    sing) here means isolation was breached and fails the build.
    """
    sources = sorted(manifest["sources"], key=lambda s: s["source_id"])
    for source in sources:
        if source["source_id"] not in ALLOWED_INTERNAL_SOURCES \
                or source.get("license_status") != "approved" \
                or "sing" in source["source_id"].lower():
            raise ValueError(
                f"attribution source is not approved/allowlisted: {source['source_id']!r}")
    lines = [
        "# Attribution (INTERNAL ONLY - not for public distribution)",
        "",
        f"build_id: {manifest['build_id']}",
        "public_export: false",
        "",
    ]
    entries = []
    for source in sources:
        text = source.get("attribution_text") or source["source_id"]
        pin = source.get("upstream_commit") \
            or source.get("upstream_release", "")
        lines.append(f"- {text} -- license {source['license']}, "
                     f"upstream {source.get('upstream_repository', '')} "
                     f"@ {pin}")
        entries.append({
            "source_id": source["source_id"],
            "license": source["license"],
            "license_status": source["license_status"],
            "upstream_repository": source.get("upstream_repository"),
            "upstream_commit": source.get("upstream_commit"),
            "upstream_release": source.get("upstream_release"),
            "attribution_text": text,
        })
    lines += ["",
              "Registered-country CIDR sets (rir-country/, "
              "network-registration-country/) are registration semantics, "
              "not IP geolocation.",
              "geoip-country/ sets and geoip.dat (mihomo/v2ray/xray, "
              "DB-IP categories only) are DB-IP IP geolocation "
              "country (CC BY 4.0): " + DBIP_ATTRIBUTION + ".",
              "geoip-service/ sets are Loyalsoldier/geoip service "
              "prefix sets (CC-BY-SA-4.0 / GPL-3.0): "
              + LOYAL_ATTRIBUTION, 
              ""]
    document = {
        "schema_version": "1.0.0",
        "kind": "internal-attribution",
        "public_export": False,
        "build_id": manifest["build_id"],
        "sources": entries,
    }
    return "\n".join(lines), document


def attribution_header(manifest: dict[str, Any]) -> str:
    """YAML comment header (Mihomo/Egern); JSON/binary use sidecars."""
    sources = sorted(manifest["sources"], key=lambda s: s["source_id"])
    lines = ["# INTERNAL ONLY - NOT FOR PUBLIC DISTRIBUTION",
             f"# build_id={manifest['build_id']} public_export=false"]
    for source in sources:
        if "sing" in source["source_id"].lower():
            raise ValueError("review source must not appear in attribution")
        lines.append(f"# source {source['source_id']} "
                     f"license={source['license']}")
        if source["source_id"] == DBIP_SOURCE_ID:
            lines.append(f"# attribution: {DBIP_ATTRIBUTION} "
                         "(CC BY 4.0)")
        if source["source_id"] == LOYAL_SOURCE_ID:
            lines.append(f"# attribution: {LOYAL_ATTRIBUTION}")
    return "\n".join(lines) + "\n"


def resolve_client_output_dir(output_dir: Path, client: str) -> Path:
    validate_safe_component(client, "client name")
    parts = [part.lower() for part in output_dir.parts]
    forbidden = [part for part in parts if part in FORBIDDEN_OUTPUT_COMPONENTS]
    if forbidden:
        raise ValueError(
            f"internal output must not be written under a {forbidden[0]}/ "
            f"path: {output_dir}")
    if len(parts) >= 2 and parts[-2:] == ["internal", client]:
        target = output_dir
    else:
        target = output_dir / "internal" / client
    # The last two components decide what the atomic replace / cleanup
    # may delete; a pre-planted symlink there must not redirect it into
    # an unrelated tree, and ".." must not escape the internal/<client>
    # shape.
    if target.is_symlink() or target.parent.is_symlink():
        raise ValueError(
            f"internal output path must not be a symlink: {target}")
    resolved_parts = [p.lower() for p in target.resolve().parts]
    if len(resolved_parts) < 2 \
            or resolved_parts[-2:] != ["internal", client]:
        raise ValueError(
            f"internal output must resolve under internal/{client}/: "
            f"{output_dir}")
    return target


def write_client_outputs(
    output_dir: Path,
    client: str,
    files: dict[str, bytes],
    file_meta: dict[str, dict[str, Any]],
    manifest: dict[str, Any],
    manifest_raw: bytes,
    unsupported: list[dict[str, Any]],
    accounting: dict[str, int],
    tool_info: dict[str, Any] | None = None,
    license_files: dict[str, bytes] | None = None,
    extra_files: dict[str, bytes] | None = None,
    derived_capability_matrices: dict[str, Any] | None = None,
) -> Path:
    """Atomically write one client's internal product tree.

    Always emits INTERNAL_ONLY.txt, snapshot-manifest.json (copy),
    product-manifest.json, unsupported-report.json (even when empty),
    ATTRIBUTION.md and attribution.json. Failure leaves the previous
    tree untouched. Registered-country products must never carry
    geoip naming.
    """
    target = resolve_client_output_dir(output_dir, client)
    source_ids = {src.get("source_id")
                  for src in manifest.get("sources", [])}
    for name in files:
        lowered = name.lower()
        # geoip-country/ is the DB-IP geolocation category;
        # geoip.dat (task 5, docs/GEOIP_DAT.md) is permitted only
        # as the exact top-level file (+ sidecar) for the three
        # dat clients, only when the DB-IP source is declared, and
        # only with geoip-country/geoip-dat metadata -- so
        # registration or service data can never ride the geoip
        # name.  geoip_set / bare geoip labels stay forbidden.
        if lowered in ("geoip.dat", "geoip.dat.sha256sum"):
            meta = file_meta.get(name, {})
            if client not in ("mihomo", "v2ray", "xray") \
                    or DBIP_SOURCE_ID not in source_ids \
                    or meta.get("namespace") != "geoip-country" \
                    or meta.get("format") not in ("geoip-dat",
                                                  "sha256sum"):
                raise ValueError(
                    "geoip.dat requires a dat client, the declared "
                    f"DB-IP source and geoip-country metadata: {name}")
            continue
        if "geoip" in lowered and not lowered.startswith(
                ("geoip-country/", "geoip-service/")):
            raise ValueError(
                "geoip naming outside geoip-country/, geoip-service/ "
                f"and the gated geoip.dat is forbidden: {name}")
    attribution_md, attribution_json = attribution_documents(manifest)
    build_id = manifest["build_id"]
    sources = sorted(manifest["sources"], key=lambda s: s["source_id"])
    internal_only = "\n".join([
        "INTERNAL ONLY - NOT FOR PUBLIC DISTRIBUTION",
        "public_export=false",
        "publication_target=internal",
        f"client={client}",
        f"build_id={build_id}",
        f"snapshot_generated_at={manifest['generated_at']}",
        "sources:",
        *[f"  - {s['source_id']} license={s['license']} "
          f"license_status={s['license_status']} "
          f"upstream_pin={s.get('upstream_commit') or s.get('upstream_release')}"
          for s in sources],
        "Registered-country CIDR sets (rir-country/, "
        "network-registration-country/) are registration semantics, "
        "not IP geolocation.",
        "geoip-country/ sets and geoip.dat (DB-IP categories only) "
        "are DB-IP IP geolocation country (CC BY 4.0): "
        + DBIP_ATTRIBUTION + ".",
        "geoip-service/ sets are Loyalsoldier/geoip service prefix "
        "sets (CC-BY-SA-4.0 / GPL-3.0): " + LOYAL_ATTRIBUTION,
        "",
    ])
    file_entries = []
    for name in sorted(files):
        content = files[name]
        entry = {
            "path": name,
            "size_bytes": len(content),
            "sha256": hashlib.sha256(content).hexdigest(),
        }
        entry.update(file_meta.get(name, {}))
        file_entries.append(entry)
    product_manifest = {
        "schema_version": "1.0.0",
        "kind": f"internal-{client}-output",
        "client": client,
        "public_export": False,
        "publication_target": "internal",
        "build_id": build_id,
        "snapshot_generated_at": manifest["generated_at"],
        "snapshot_manifest_sha256": hashlib.sha256(manifest_raw).hexdigest(),
        "capability_matrix": CAPABILITY_MATRIX.get(
            "mihomo-classical" if client == "mihomo" else client, {}),
        "derived_capability_matrices": derived_capability_matrices or {},
        "accounting": accounting,
        "unsupported_summary": {
            "entry_count": len(unsupported),
            "unsupported_records": sum(
                e["record_count"] for e in unsupported
                if e["capability_status"] == "unsupported-report"
                and e["namespace"] is not None
                and not e.get("derived_scope")),
            "derived_lossy_records": sum(
                e["record_count"] for e in unsupported
                if e["capability_status"] == "derived-lossy"),
        },
        "tool": tool_info or {},
        "file_count": len(file_entries),
        "total_values": sum(int(e.get("value_count", 0)) for e in file_entries),
        "files": file_entries,
    }
    unsupported_doc = {
        "schema_version": "1.0.0",
        "kind": "unsupported-report",
        "client": client,
        "build_id": build_id,
        "public_export": False,
        "accounting": accounting,
        "entries": unsupported,
    }
    all_files: dict[str, bytes] = dict(files)
    all_files.update(extra_files or {})
    all_files["INTERNAL_ONLY.txt"] = internal_only.encode("utf-8")
    all_files["snapshot-manifest.json"] = manifest_raw
    all_files["product-manifest.json"] = (
        json.dumps(product_manifest, ensure_ascii=False, indent=2,
                   sort_keys=True) + "\n").encode("utf-8")
    all_files["unsupported-report.json"] = (
        json.dumps(unsupported_doc, ensure_ascii=False, indent=2,
                   sort_keys=True) + "\n").encode("utf-8")
    all_files["ATTRIBUTION.md"] = attribution_md.encode("utf-8")
    all_files["attribution.json"] = (
        json.dumps(attribution_json, ensure_ascii=False, indent=2,
                   sort_keys=True) + "\n").encode("utf-8")
    for name, content in sorted((license_files or {}).items()):
        all_files[f"licenses/{name}"] = content

    for name in all_files:
        validate_relative_file_name(name)
    if target.is_symlink() or target.parent.is_symlink():
        raise ValueError(
            f"internal output path must not be a symlink: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    staging = target.parent / f".{client}-staging-{os.getpid()}"
    backup = target.parent / f".{client}-previous-{os.getpid()}"
    pattern = rf"\.{re.escape(client)}-(?:staging|previous)-\d+"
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
