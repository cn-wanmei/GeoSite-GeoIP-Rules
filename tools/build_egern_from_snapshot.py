#!/usr/bin/env python3
"""Build internal-only Egern rule sets from a Database internal snapshot.

The snapshot manifest is the gate: ``public_export=false``,
``publication_target=internal``, allowlisted sources only (v2fly MIT +
ipverse CC0-1.0, all license_status=approved), and every data file's
sha256/size/record_count must match the manifest registration. Record
license status is derived from the manifest, never trusted from records.
Output is forced under ``<output-dir>/internal/egern/`` with
``INTERNAL_ONLY.txt``, a manifest copy, and a product manifest; writing
under dist/, public/ or raw/ is refused. asn-origin-prefix and
country-metadata records are counted as excluded and produce no files;
no geoip_set is ever generated. A failed build leaves the previous
internal output untouched.
"""
from __future__ import annotations
import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable, Iterator

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_egern_rules import (  # noqa: E402
    classify_data_file,
    collect_internal_rule_sets,
    load_internal_manifest,
    render_grouped,
    resolve_internal_output_dir,
    sha256_file,
    write_internal_outputs,
)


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


def verify_data_files(
    manifest: dict[str, Any], snapshot_root: Path
) -> list[tuple[dict[str, Any], str, Path]]:
    """Verify every manifest data_file exists under the snapshot root and
    matches its registered sha256 (and size/record_count when present)."""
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


def build_from_snapshot(
    manifest_path: Path,
    output_dir: Path,
    snapshot_root: Path | None = None,
) -> dict[str, Any]:
    resolve_internal_output_dir(output_dir)  # refuse dist/public/raw up front
    manifest, _sources, manifest_raw = load_internal_manifest(manifest_path)
    root = snapshot_root if snapshot_root is not None else manifest_path.parent
    verified = verify_data_files(manifest, root)

    # Referential provenance: geoip records must reference a source file
    # registered for the same source in this snapshot.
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

    grouped, excluded, total_records = collect_internal_rule_sets(record_items())

    # Reconcile excluded counts against the manifest registration when the
    # Database side declares them (stage 1: asn-origin-prefix, country-metadata).
    for declared in manifest.get("excluded_from_client") or []:
        if not isinstance(declared, dict):
            continue
        semantics = declared.get("semantics")
        if semantics in {"asn-origin-prefix", "country-metadata"} \
                and "record_count" in declared \
                and declared["record_count"] != int(excluded.get(semantics, 0)):
            raise ValueError(
                f"excluded count mismatch for {semantics}: manifest "
                f"{declared['record_count']}, actual {int(excluded.get(semantics, 0))}")

    outputs = render_grouped(grouped)  # raises if any geoip_set appears
    target = write_internal_outputs(
        output_dir, outputs, manifest, manifest_raw, excluded)
    return {
        "build_id": manifest["build_id"],
        "output_dir": str(target),
        "file_count": len(outputs),
        "total_records": total_records,
        "excluded": {key: int(excluded.get(key, 0))
                     for key in ("asn-origin-prefix", "country-metadata")},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot-manifest", type=Path, required=True,
                        help="Database internal snapshot manifest.json")
    parser.add_argument("--snapshot-root", type=Path, default=None,
                        help="Snapshot root for data_files paths "
                             "(default: manifest directory)")
    parser.add_argument("--output-dir", type=Path, required=True,
                        help="Output root; products land in <output-dir>/internal/egern/")
    args = parser.parse_args(argv)
    summary = build_from_snapshot(
        args.snapshot_manifest, args.output_dir, snapshot_root=args.snapshot_root)
    print(f"Generated {summary['file_count']} internal Egern YAML rule sets in "
          f"{summary['output_dir']} (build_id={summary['build_id']}, "
          f"records={summary['total_records']}, excluded={summary['excluded']})")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
