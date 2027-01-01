#!/usr/bin/env python3
"""Generate ASN-origin prefix sets on demand (internal only).

Implements docs/ASN_ORIGIN_ON_DEMAND_AND_GEOIP_FEASIBILITY.md section 2
as approved for internal use. The caller must explicitly name the ASNs
and the clients; there is no default ASN list and no default client.
Hard ceilings (ASN <= 256, prefixes <= 100,000 per run) prevent this
tool from becoming a bulk/full export path: --max-asns/--max-prefixes
may only lower them, never raise them.

Input is exclusively the approved internal-production snapshot through
the shared gate layer in internal_snapshot.py: the manifest must carry
public_export=false and publication_target=internal, snapshot_kind must
be internal-production (merged/review snapshots containing sing review
data are rejected), every data_file sha256/size/record_count is
verified, and every record passes the internal record gate. The
excluded_from_client registration of asn-origin-prefix in the main
client products is unchanged; this tool only derives an on-demand
view for the explicitly requested ASNs.

Output lands in <output>/internal/asn-origin-on-demand/<client>/ --
deliberately outside the internal/<client>/ trees that Raw staging
consumes -- with asn-origin/as<ASN>.* files (never geoip or country
naming), INTERNAL_ONLY.txt, asn-origin-manifest.json (sidecar
provenance), unsupported-report.json (accounting), attribution
sidecars and a copy of the snapshot manifest. ASN-origin prefixes are
origin semantics: not IP geolocation and not registration country.
Public export stays closed; there is no force/skip flag and no
CIDR aggregation.
"""
from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

sys.path.insert(0, str(Path(__file__).resolve().parent))
from internal_snapshot import (  # noqa: E402
    FORBIDDEN_OUTPUT_COMPONENTS,
    attribution_documents,
    load_internal_manifest,
    require_internal_record,
    safe_rmtree,
    validate_relative_file_name,
    validate_safe_component,
    verify_data_files,
)

TOOL_NAME = "generate_asn_origin_on_demand"
TOOL_VERSION = "1.0.0"
CLIENTS = ("mihomo", "sing-box", "v2ray", "xray")
ASN_SOURCE_ID = "geoip.ipverse.as-ip-blocks"
ASN_SEMANTICS = "asn-origin-prefix"
MAX_ASN_VALUE = 4294967295
# Hard ceilings adopted from the design's suggested initial values.
# They are product parameters: raising them requires a reviewed change
# to this file, not a command-line flag.
HARD_MAX_ASNS = 256
HARD_MAX_PREFIXES = 100_000
SEMANTIC_DECLARATION = (
    "ASN-origin prefix set: prefixes originated by the named ASN(s) "
    "in the snapshot. Not IP geolocation and not registration country."
)
_EXTRA_FORBIDDEN_COMPONENTS = {"raw-staging", "staging"}
_ASN_TOKEN_RE = re.compile(r"^[0-9]+$")


def classify_asn(asn: int) -> str:
    """Label private/reserved/documentation ASNs instead of silently
    filtering them (design section 2.2)."""
    if asn == 0 or asn == 65535 or asn == MAX_ASN_VALUE:
        return "reserved"
    if 64496 <= asn <= 64511:
        return "documentation"
    if 64512 <= asn <= 65534 or 4200000000 <= asn <= 4294967294:
        return "private"
    return "public"


def parse_asn_token(token: str) -> int:
    if not isinstance(token, str) or not _ASN_TOKEN_RE.fullmatch(token):
        raise ValueError(
            f"invalid ASN (decimal digits only, no AS prefix/sign): {token!r}")
    if len(token) > 1 and token.startswith("0"):
        raise ValueError(f"invalid ASN (leading zero): {token!r}")
    asn = int(token)
    if asn > MAX_ASN_VALUE:
        raise ValueError(f"ASN out of range 0-{MAX_ASN_VALUE}: {token!r}")
    return asn


def parse_asn_list(tokens: Iterable[str],
                   max_asns: int = HARD_MAX_ASNS) -> list[int]:
    """Deduplicate + sort an explicit ASN list; empty/over-limit fails."""
    if max_asns < 1 or max_asns > HARD_MAX_ASNS:
        raise ValueError(
            f"max_asns must be 1-{HARD_MAX_ASNS} (hard ceiling), "
            f"got {max_asns}")
    asns = sorted({parse_asn_token(t) for t in tokens})
    if not asns:
        raise ValueError(
            "empty ASN list: explicitly name at least one ASN "
            "(--asn or --asn-file); there is no default/full export")
    if len(asns) > max_asns:
        raise ValueError(
            f"ASN list has {len(asns)} ASNs, over the limit of "
            f"{max_asns} (hard ceiling {HARD_MAX_ASNS}); split the "
            "request into batches instead of exporting in bulk")
    return asns


def read_asn_file(path: Path) -> list[str]:
    tokens: list[str] = []
    for line_number, line in enumerate(
            path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        parts = stripped.split()
        if len(parts) != 1:
            raise ValueError(
                f"{path}:{line_number}: expected one decimal ASN per "
                f"line, got {line!r}")
        tokens.append(parts[0])
    return tokens


def _validate_limits(max_asns: int, max_prefixes: int) -> None:
    if max_asns < 1 or max_asns > HARD_MAX_ASNS:
        raise ValueError(
            f"--max-asns must be 1-{HARD_MAX_ASNS} (hard ceiling, "
            f"may only be lowered), got {max_asns}")
    if max_prefixes < 1 or max_prefixes > HARD_MAX_PREFIXES:
        raise ValueError(
            f"--max-prefixes must be 1-{HARD_MAX_PREFIXES} (hard "
            f"ceiling, may only be lowered), got {max_prefixes}")


def _validate_clients(clients: Iterable[str]) -> list[str]:
    clients = list(clients)
    if not clients:
        raise ValueError(
            "no client selected: explicitly pass --client (one of "
            + "/".join(CLIENTS) + "); there is no default all-clients run")
    unknown = [c for c in clients if c not in CLIENTS]
    if unknown:
        raise ValueError(f"unknown client(s): {unknown}; choose from {CLIENTS}")
    if len(set(clients)) != len(clients):
        raise ValueError(f"duplicate client selection: {clients}")
    return clients


def resolve_on_demand_output_dir(output_dir: Path, client: str,
                                 snapshot_root: Path) -> Path:
    """<output>/internal/asn-origin-on-demand/<client>, fail-closed.

    Refuses public/Raw staging path components, a git working tree
    (public repository checkout), the snapshot tree itself, and
    symlinked path components that could redirect the atomic replace.
    """
    validate_safe_component(client, "client name")
    output_dir = Path(output_dir)
    parts = [part.lower() for part in output_dir.parts]
    forbidden = [p for p in parts
                 if p in FORBIDDEN_OUTPUT_COMPONENTS
                 or p in _EXTRA_FORBIDDEN_COMPONENTS]
    if forbidden:
        raise ValueError(
            f"internal on-demand output must not be written under a "
            f"{forbidden[0]}/ path: {output_dir}")
    resolved = output_dir.resolve()
    snapshot_resolved = Path(snapshot_root).resolve()
    if resolved == snapshot_resolved \
            or snapshot_resolved in resolved.parents:
        raise ValueError(
            "output directory must not overlap the snapshot tree: "
            f"{output_dir}")
    for ancestor in (resolved, *resolved.parents):
        if (ancestor / ".git").exists():
            raise ValueError(
                "refusing to write internal on-demand output inside a "
                f"git working tree: {ancestor}")
    if resolved.parts[-3:] == ("internal", "asn-origin-on-demand", client):
        target = output_dir
    elif resolved.parts[-2:] == ("internal", "asn-origin-on-demand"):
        target = output_dir / client
    else:
        target = output_dir / "internal" / "asn-origin-on-demand" / client
    for component in (target, target.parent, target.parent.parent):
        if component.is_symlink():
            raise ValueError(
                f"internal output path must not be a symlink: {component}")
    resolved_parts = [p.lower() for p in target.resolve().parts]
    if resolved_parts[-3:] != ["internal", "asn-origin-on-demand", client]:
        raise ValueError(
            "internal output must resolve under "
            f"internal/asn-origin-on-demand/{client}/: {output_dir}")
    return target


def _iter_jsonl(path: Path) -> Iterable[dict[str, Any]]:
    with path.open(encoding="utf-8") as fh:
        for line_number, line in enumerate(fh, start=1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"{path}:{line_number} is not valid JSON") from exc
            if not isinstance(record, dict):
                raise ValueError(
                    f"{path}:{line_number} is not a JSON object")
            yield record


def load_asn_origin_prefixes(
        manifest_path: Path,
        snapshot_root: Path | None,
        requested: set[int],
) -> dict[str, Any]:
    """Full gate chain, then collect only the requested ASNs' prefixes.

    Every record in the snapshot passes require_internal_record (sing
    review isolation) and geoip source_file_id referential integrity,
    exactly as in load_snapshot_ir; non-requested records are counted
    for accounting, never rendered.
    """
    manifest, sources_by_id, manifest_raw = load_internal_manifest(
        manifest_path)
    if ASN_SOURCE_ID not in sources_by_id:
        raise ValueError(
            f"snapshot manifest does not declare the required source "
            f"{ASN_SOURCE_ID}; refusing to generate ASN-origin sets")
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
                    "source-files record without source_file_id in "
                    f"{entry['path']}")
            ids.add(file_id)

    prefixes: dict[int, list[ipaddress.IPv4Network | ipaddress.IPv6Network]] = {
        asn: [] for asn in requested}
    seen: dict[int, set[str]] = {asn: set() for asn in requested}
    total_records = 0
    asn_origin_records = 0
    unselected_asn_origin = 0
    other_counts: Counter = Counter()
    selected_asn_metadata = 0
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
                    "geoip record references unknown source_file_id "
                    f"{record.get('source_file_id')!r} for {source_id}")
            require_internal_record(record, source_id=source_id)
            total_records += 1
            if record.get("semantics") != ASN_SEMANTICS:
                key = record.get("semantics") or record.get("dataset_kind") \
                    or "unknown"
                other_counts[str(key)] += 1
                if record.get("dataset_kind") == "asn-metadata" \
                        and record.get("asn") in requested:
                    selected_asn_metadata += 1
                continue
            asn_origin_records += 1
            if source_id != ASN_SOURCE_ID:
                raise ValueError(
                    f"{ASN_SEMANTICS} record from unexpected source "
                    f"{source_id!r}; only {ASN_SOURCE_ID} is accepted")
            if record.get("dataset_kind") != "ip-prefix":
                raise ValueError(
                    f"{ASN_SEMANTICS} record must be dataset_kind="
                    f"ip-prefix, got {record.get('dataset_kind')!r}")
            asn = record.get("asn")
            if not isinstance(asn, int) or isinstance(asn, bool) \
                    or not 0 <= asn <= MAX_ASN_VALUE:
                raise ValueError(
                    f"{ASN_SEMANTICS} record has invalid ASN: {asn!r}")
            prefix = record.get("prefix")
            if not isinstance(prefix, str) or "/" not in prefix:
                raise ValueError(
                    f"{ASN_SEMANTICS} record for AS{asn} has no valid CIDR")
            try:
                network = ipaddress.ip_network(prefix, strict=True)
            except ValueError as exc:
                raise ValueError(
                    f"{ASN_SEMANTICS} prefix is not a canonical CIDR: "
                    f"{prefix}") from exc
            family = record.get("address_family")
            if family not in {4, 6} or network.version != family:
                raise ValueError(
                    f"{ASN_SEMANTICS} prefix {prefix} address_family "
                    f"{family!r} does not match CIDR version")
            if asn not in requested:
                unselected_asn_origin += 1
                continue
            canonical = str(network)
            if canonical in seen[asn]:
                raise ValueError(
                    f"duplicate {ASN_SEMANTICS} prefix {canonical} for "
                    f"AS{asn} in snapshot; refusing to silently "
                    "deduplicate (generated count must equal the "
                    "snapshot record count)")
            seen[asn].add(canonical)
            prefixes[asn].append(network)

    for declared in manifest.get("excluded_from_client") or []:
        if isinstance(declared, dict) \
                and declared.get("semantics") == ASN_SEMANTICS \
                and "record_count" in declared \
                and declared["record_count"] != asn_origin_records:
            raise ValueError(
                f"excluded count mismatch for {ASN_SEMANTICS}: manifest "
                f"{declared['record_count']}, actual {asn_origin_records}")

    for asn in prefixes:
        prefixes[asn].sort(
            key=lambda n: (n.version, int(n.network_address), n.prefixlen))
    return {
        "manifest": manifest,
        "manifest_raw": manifest_raw,
        "snapshot_root": root,
        "sources_by_id": sources_by_id,
        "prefixes": prefixes,
        "total_records": total_records,
        "asn_origin_records": asn_origin_records,
        "unselected_asn_origin_records": unselected_asn_origin,
        "other_counts": other_counts,
        "selected_asn_metadata_records": selected_asn_metadata,
    }


def _sorted_cidrs(networks: Iterable[Any]) -> list[str]:
    return [str(n) for n in sorted(
        networks,
        key=lambda n: (n.version, int(n.network_address), n.prefixlen))]


def _render(client: str, cidrs: list[str], asns: list[int],
            manifest: dict[str, Any]) -> bytes:
    if client == "mihomo":
        # ipcidr behavior payload, one CIDR per line (official
        # rule-providers content form; same shape as the stage-3
        # derived ipcidr products). Header carries the internal-only
        # and semantic declarations.
        lines = [
            "# INTERNAL ONLY - NOT FOR PUBLIC DISTRIBUTION",
            f"# build_id={manifest['build_id']} public_export=false",
            "# semantics: " + SEMANTIC_DECLARATION,
            "# asn: " + ",".join(str(a) for a in asns),
            f"# source {ASN_SOURCE_ID} license=CC0-1.0",
        ]
        if cidrs:
            lines.append("payload:")
            lines.extend(f"  - {json.dumps(c)}" for c in cidrs)
        else:
            lines.append("payload: []")
        return ("\n".join(lines) + "\n").encode("utf-8")
    if client == "sing-box":
        # Source rule-set version=1, ip_cidr headless rule (no ASN
        # matcher exists in sing-box; this is the IP-layer form).
        document = {"version": 1, "rules": [{"ip_cidr": cidrs}]}
    elif client in ("v2ray", "xray"):
        # Routing rule fragment: merge into routing.rules[].ip.
        document = {"ip": cidrs}
    else:  # pragma: no cover - guarded by _validate_clients
        raise ValueError(f"unknown client: {client}")
    return (json.dumps(document, ensure_ascii=False, indent=2,
                       sort_keys=True) + "\n").encode("utf-8")


def _extension(client: str) -> str:
    return "yaml" if client == "mihomo" else "json"


def _file_name(client: str, asns: list[int], asn_list_sha256: str) -> str:
    ext = _extension(client)
    if len(asns) == 1:
        return f"asn-origin/as{asns[0]}.{ext}"
    joined = "-".join(f"as{a}" for a in asns)
    if len(joined) <= 100:
        return f"asn-origin/{joined}.{ext}"
    # Merged file must identify its ASN list: by hash when listing
    # every ASN would make an unwieldy name (design section 2.3).
    return f"asn-origin/merged-{asn_list_sha256[:16]}.{ext}"


def _reference_hint(client: str, asns: list[int], name: str) -> dict[str, Any]:
    stem = Path(name).stem
    provider = f"asn-origin-{stem}"
    if client == "mihomo":
        return {
            "rule_provider": provider,
            "behavior": "ipcidr",
            "rule": f"RULE-SET,{provider},<policy>",
            "note": "With an ASN mmdb configured, IP-ASN,<ASN> is "
                    "preferred; this file is for no-mmdb scenarios.",
        }
    if client == "sing-box":
        return {"rule_set": [provider],
                "note": "Reference as a local source rule-set; "
                        "sing-box has no ASN matcher."}
    return {"merge_into": "routing.rules[].ip",
            "note": "JSON fragment; add outboundTag in the routing "
                    "rule. No geoip:/ext: naming is generated."}


def _accounting(loaded: dict[str, Any], selected_records: int) -> dict[str, Any]:
    other_records = sum(loaded["other_counts"].values())
    accounting = {
        "input_records": loaded["total_records"],
        "asn_origin_prefix_records": loaded["asn_origin_records"],
        "rendered_records": selected_records,
        "unselected_asn_origin_prefix_records":
            loaded["unselected_asn_origin_records"],
        "non_asn_origin_records": other_records,
        "unsupported_records":
            loaded["unselected_asn_origin_records"] + other_records,
        "equation": "input_records = rendered_records + "
                    "unselected_asn_origin_prefix_records + "
                    "non_asn_origin_records",
    }
    accounted = (selected_records
                 + loaded["unselected_asn_origin_records"] + other_records)
    if accounted != loaded["total_records"] or \
            selected_records + loaded["unselected_asn_origin_records"] \
            != loaded["asn_origin_records"]:
        raise ValueError(
            f"unsupported accounting mismatch: input "
            f"{loaded['total_records']} != rendered {selected_records} + "
            f"unselected {loaded['unselected_asn_origin_records']} + "
            f"non-asn-origin {other_records}")
    return accounting


def _unsupported_entries(client: str, loaded: dict[str, Any],
                         ) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    if loaded["unselected_asn_origin_records"]:
        entries.append({
            "namespace": None,
            "matcher": ASN_SEMANTICS,
            "record_count": loaded["unselected_asn_origin_records"],
            "capability_status": "unsupported-report",
            "reason": "not in the explicitly requested ASN list; "
                      "remains excluded_from_client in the main "
                      "internal products (on-demand derivation only, "
                      "registration unchanged)",
        })
    for semantics, count in sorted(loaded["other_counts"].items()):
        entries.append({
            "namespace": None,
            "matcher": semantics,
            "record_count": int(count),
            "capability_status": "unsupported-report",
            "reason": "outside the asn-origin on-demand scope; handled "
                      "by the main internal adapters or its excluded "
                      "registration, never rendered by this tool",
        })
    if client in ("sing-box", "v2ray", "xray") \
            and loaded["selected_asn_metadata_records"]:
        # Informational only (derived_scope): the ASN matcher itself
        # is unsupported in these clients, which is why the prefix
        # form is generated. Not part of the accounting sum above.
        entries.append({
            "namespace": "asn-origin",
            "matcher": "asn",
            "record_count": loaded["selected_asn_metadata_records"],
            "capability_status": "unsupported-report",
            "derived_scope": "asn-matcher-note",
            "reason": f"{client} has no ASN matcher; selected ASNs are "
                      "rendered as explicit ip_cidr/ip prefix sets "
                      "instead (metadata records themselves are "
                      "counted under their semantics above)",
        })
    entries.sort(key=lambda e: (e["namespace"] or "", e["matcher"],
                                e.get("derived_scope", "")))
    return entries


def _write_tree(target: Path, client: str,
                all_files: dict[str, bytes]) -> Path:
    for name in all_files:
        validate_relative_file_name(name)
        if "geoip" in Path(name).name.lower():
            raise ValueError(
                f"geoip naming is forbidden for asn-origin products: {name}")
    for component in (target, target.parent, target.parent.parent):
        if component.is_symlink():
            raise ValueError(
                f"internal output path must not be a symlink: {component}")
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


def generate(manifest_path: Path, output_dir: Path, clients: list[str],
             asns: list[int], *, snapshot_root: Path | None = None,
             merge: bool = False, allow_empty: bool = False,
             max_asns: int = HARD_MAX_ASNS,
             max_prefixes: int = HARD_MAX_PREFIXES) -> list[dict[str, Any]]:
    """Generate on-demand ASN-origin sets; fail-closed, atomic per client.

    All validation and rendering happen before any client tree is
    replaced, so a failure leaves previous products untouched.
    """
    _validate_limits(max_asns, max_prefixes)
    clients = _validate_clients(clients)
    asns = parse_asn_list([str(a) for a in asns], max_asns=max_asns)
    root = snapshot_root if snapshot_root is not None else manifest_path.parent
    targets = {client: resolve_on_demand_output_dir(output_dir, client, root)
               for client in clients}
    loaded = load_asn_origin_prefixes(manifest_path, snapshot_root, set(asns))
    manifest = loaded["manifest"]
    prefixes: dict[int, list[Any]] = loaded["prefixes"]

    empty = [asn for asn in asns if not prefixes[asn]]
    if empty and not allow_empty:
        raise ValueError(
            f"ASN(s) {empty} have 0 {ASN_SEMANTICS} records in snapshot "
            f"{manifest['build_id']}; refusing to generate empty files "
            "that would masquerade as success (pass --allow-empty to "
            "generate explicitly empty sets)")
    selected_records = sum(len(prefixes[asn]) for asn in asns)
    if selected_records > max_prefixes:
        raise ValueError(
            f"selected ASNs have {selected_records} prefixes, over the "
            f"limit of {max_prefixes} (hard ceiling "
            f"{HARD_MAX_PREFIXES}); split the request into batches "
            "instead of exporting in bulk")
    accounting = _accounting(loaded, selected_records)

    asn_list_canonical = "".join(f"{asn}\n" for asn in asns)
    asn_list_sha256 = hashlib.sha256(
        asn_list_canonical.encode("utf-8")).hexdigest()
    manifest_sha256 = hashlib.sha256(loaded["manifest_raw"]).hexdigest()
    source = loaded["sources_by_id"][ASN_SOURCE_ID]
    per_asn = [{
        "asn": asn,
        "classification": classify_asn(asn),
        "snapshot_record_count": len(prefixes[asn]),
        "generated_prefix_count": len(prefixes[asn]),
        "ipv4_prefix_count":
            sum(1 for n in prefixes[asn] if n.version == 4),
        "ipv6_prefix_count":
            sum(1 for n in prefixes[asn] if n.version == 6),
    } for asn in asns]

    groups: list[list[int]] = [asns] if merge else [[asn] for asn in asns]
    results: list[dict[str, Any]] = []
    prepared: list[tuple[str, Path, dict[str, bytes]]] = []
    for client in clients:
        files: dict[str, bytes] = {}
        file_entries: list[dict[str, Any]] = []
        for group in groups:
            networks = [n for asn in group for n in prefixes[asn]]
            cidrs = _sorted_cidrs(set(networks))
            name = _file_name(client, group, asn_list_sha256)
            content = _render(client, cidrs, group, manifest)
            files[name] = content
            file_entries.append({
                "path": name,
                "asns": group,
                "prefix_count": len(cidrs),
                "snapshot_record_count": len(networks),
                "cross_asn_overlap_count": len(networks) - len(cidrs),
                "size_bytes": len(content),
                "sha256": hashlib.sha256(content).hexdigest(),
                "reference": _reference_hint(client, group, name),
            })
        sidecar = {
            "schema_version": "1.0.0",
            "kind": "internal-asn-origin-on-demand",
            "client": client,
            "public_export": False,
            "publication_target": "internal",
            "semantic_declaration": SEMANTIC_DECLARATION,
            "build_id": manifest["build_id"],
            "snapshot_generated_at": manifest["generated_at"],
            "snapshot_manifest_sha256": manifest_sha256,
            "asn_list": asns,
            "asn_list_sha256": asn_list_sha256,
            "merge": merge,
            "allow_empty": allow_empty,
            "limits": {
                "max_asns": max_asns,
                "max_prefixes": max_prefixes,
                "hard_max_asns": HARD_MAX_ASNS,
                "hard_max_prefixes": HARD_MAX_PREFIXES,
            },
            "per_asn": per_asn,
            "selected_prefix_records": selected_records,
            "source": {
                "source_id": ASN_SOURCE_ID,
                "license": source["license"],
                "license_status": source["license_status"],
                "upstream_repository": source.get("upstream_repository"),
                "upstream_commit": source.get("upstream_commit"),
            },
            "tool": {
                "name": TOOL_NAME,
                "version": TOOL_VERSION,
                "binary_products": "not-generated (optional .mrs/.srs "
                                  "derivation is out of scope; text/"
                                  "JSON forms only)",
                "cidr_aggregation": False,
            },
            "accounting": accounting,
            "file_count": len(file_entries),
            "files": file_entries,
        }
        unsupported_doc = {
            "schema_version": "1.0.0",
            "kind": "unsupported-report",
            "client": client,
            "scope": "asn-origin-on-demand",
            "build_id": manifest["build_id"],
            "public_export": False,
            "accounting": accounting,
            "entries": _unsupported_entries(client, loaded),
        }
        attribution_md, attribution_json = attribution_documents(manifest)
        internal_only = "\n".join([
            "INTERNAL ONLY - NOT FOR PUBLIC DISTRIBUTION",
            "public_export=false",
            "publication_target=internal",
            f"client={client}",
            "scope=asn-origin-on-demand",
            f"build_id={manifest['build_id']}",
            f"snapshot_generated_at={manifest['generated_at']}",
            "asn_list=" + ",".join(str(a) for a in asns),
            f"source {ASN_SOURCE_ID} license={source['license']} "
            f"license_status={source['license_status']} "
            f"upstream_commit={source.get('upstream_commit')}",
            SEMANTIC_DECLARATION,
            "",
        ])
        all_files: dict[str, bytes] = dict(files)
        all_files["INTERNAL_ONLY.txt"] = internal_only.encode("utf-8")
        all_files["snapshot-manifest.json"] = loaded["manifest_raw"]
        all_files["asn-origin-manifest.json"] = (
            json.dumps(sidecar, ensure_ascii=False, indent=2,
                       sort_keys=True) + "\n").encode("utf-8")
        all_files["unsupported-report.json"] = (
            json.dumps(unsupported_doc, ensure_ascii=False, indent=2,
                       sort_keys=True) + "\n").encode("utf-8")
        all_files["ATTRIBUTION.md"] = attribution_md.encode("utf-8")
        all_files["attribution.json"] = (
            json.dumps(attribution_json, ensure_ascii=False, indent=2,
                       sort_keys=True) + "\n").encode("utf-8")
        prepared.append((client, targets[client], all_files))
        results.append({
            "client": client,
            "output_dir": str(targets[client]),
            "file_count": len(files),
            "total_prefixes": sum(e["prefix_count"] for e in file_entries),
            "selected_prefix_records": selected_records,
            "build_id": manifest["build_id"],
        })
    for client, target, all_files in prepared:
        _write_tree(target, client, all_files)
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot-manifest", type=Path, required=True,
                        help="internal-production snapshot manifest "
                             "(public_export=false is enforced)")
    parser.add_argument("--snapshot-root", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, required=True,
                        help="internal storage root; products land in "
                             "<output>/internal/asn-origin-on-demand/"
                             "<client>/")
    parser.add_argument("--client", action="append", required=True,
                        choices=list(CLIENTS),
                        help="explicit client selection, repeatable; "
                             "no default")
    parser.add_argument("--asn", action="append", default=[],
                        help="explicit decimal ASN, repeatable")
    parser.add_argument("--asn-file", type=Path, default=None,
                        help="file with one decimal ASN per line "
                             "(blank lines and # comments allowed)")
    parser.add_argument("--merge", action="store_true",
                        help="merge all requested ASNs into one file "
                             "whose name lists every ASN or the list hash")
    parser.add_argument("--allow-empty", action="store_true",
                        help="generate explicitly empty sets for ASNs "
                             "absent from the snapshot (default: refuse)")
    parser.add_argument("--max-asns", type=int, default=HARD_MAX_ASNS,
                        help=f"lower the ASN limit (hard ceiling "
                             f"{HARD_MAX_ASNS})")
    parser.add_argument("--max-prefixes", type=int,
                        default=HARD_MAX_PREFIXES,
                        help=f"lower the prefix limit (hard ceiling "
                             f"{HARD_MAX_PREFIXES})")
    args = parser.parse_args(argv)
    try:
        tokens = list(args.asn)
        if args.asn_file is not None:
            tokens.extend(read_asn_file(args.asn_file))
        asns = parse_asn_list(tokens, max_asns=args.max_asns)
        results = generate(
            args.snapshot_manifest, args.output_dir, args.client, asns,
            snapshot_root=args.snapshot_root, merge=args.merge,
            allow_empty=args.allow_empty, max_asns=args.max_asns,
            max_prefixes=args.max_prefixes)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    for result in results:
        print(f"{result['client']}: {result['file_count']} files, "
              f"{result['total_prefixes']} prefixes in "
              f"{result['output_dir']} (build_id={result['build_id']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
