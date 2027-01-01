#!/usr/bin/env python3
"""Build internal-only Egern rule sets from a Database internal snapshot.

Stage 3.3: delegates to the shared gate layer (internal_snapshot.py)
and the unified client builder (build_internal_clients.py). Egern YAML
bytes are unchanged from stage 1; attribution/unsupported reporting are
sidecars. The *_set file format is not documented in Egern's official
docs (review 2027-01-01), so Egern stays research until real-device
verification. Merged/review snapshots are rejected fail-closed.
"""
from __future__ import annotations
import argparse
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_internal_clients import build_egern  # noqa: E402
from internal_snapshot import (  # noqa: E402,F401
    load_snapshot_ir,
    resolve_client_output_dir,
    verify_data_files,
)


def build_from_snapshot(
    manifest_path: Path,
    output_dir: Path,
    snapshot_root: Path | None = None,
) -> dict[str, Any]:
    resolve_client_output_dir(output_dir, "egern")  # refuse dist/public/raw
    ir = load_snapshot_ir(manifest_path, snapshot_root=snapshot_root)
    result = build_egern(ir, output_dir)
    return {
        "build_id": ir["manifest"]["build_id"],
        "output_dir": result["output_dir"],
        "file_count": result["file_count"],
        "total_records": ir["total_records"],
        "excluded": {key: int(ir["excluded"].get(key, 0))
                     for key in ("asn-origin-prefix", "country-metadata")},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot-manifest", type=Path, required=True,
                        help="Database internal snapshot manifest.json")
    parser.add_argument("--snapshot-root", type=Path, default=None)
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
