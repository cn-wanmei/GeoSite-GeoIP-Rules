#!/usr/bin/env python3
"""Raw distribution staging design exercise (stage 3.4) -- design only.

Builds a local internal/raw-staging/ tree mirroring the future Raw
layout (stable paths, manifest.json, checksums.txt, versions/<build_id>/
retaining 3, CURRENT pointer) from internal client products, and
exercises rollback locally. Publishing is NOT implemented: the publish
entry point refuses whenever INTERNAL_ONLY markers or
public_export=false are present (which is always, until the user
separately approves public export). Nothing is written to any public
branch/repository, and review data can never enter staging because the
only inputs are approved internal client products.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from internal_snapshot import (  # noqa: E402
    safe_rmtree, sha256_file, validate_safe_component)

CLIENTS = ("mihomo", "sing-box", "egern")
KEEP_VERSIONS = 3
_SKIP = {"INTERNAL_ONLY.txt", "snapshot-manifest.json",
         "product-manifest.json", "unsupported-report.json",
         "internal-egern-manifest.json"}


def _product_files(client_dir: Path) -> list[Path]:
    return sorted(p for p in client_dir.rglob("*")
                  if p.is_file() and p.name not in _SKIP
                  and "licenses" not in p.relative_to(client_dir).parts)


def _validate_staging_root(staging_root: Path) -> Path:
    """Staging must be exactly <output>/internal/raw-staging, real
    directories (no symlink at the last two components, so cleanup can
    never be redirected into an unrelated tree)."""
    staging_root = Path(staging_root)
    if staging_root.name != "raw-staging" or \
            staging_root.parent.name != "internal":
        raise ValueError(
            "staging must live at <output>/internal/raw-staging/ "
            f"(design exercise only): {staging_root}")
    if staging_root.is_symlink() or staging_root.parent.is_symlink():
        raise ValueError(
            f"staging path must not be a symlink: {staging_root}")
    resolved_parts = [p.lower() for p in staging_root.resolve().parts]
    if len(resolved_parts) < 2 \
            or resolved_parts[-2:] != ["internal", "raw-staging"]:
        raise ValueError(
            "staging must resolve to <output>/internal/raw-staging/: "
            f"{staging_root}")
    versions = staging_root / "versions"
    if versions.is_symlink():
        raise ValueError(f"staging versions must not be a symlink: {versions}")
    return staging_root


def stage(internal_root: Path, staging_root: Path) -> dict[str, Any]:
    """Copy internal products into raw-staging layout (still internal)."""
    staging_root = _validate_staging_root(staging_root)
    build_ids = set()
    staged: list[dict[str, Any]] = []
    for client in CLIENTS:
        client_dir = internal_root / client
        manifest_path = client_dir / "product-manifest.json"
        if not manifest_path.is_file():
            raise ValueError(f"missing internal product manifest: {manifest_path}")
        product = json.loads(manifest_path.read_text(encoding="utf-8"))
        if product.get("public_export") is not False:
            raise ValueError("staging input must be internal (public_export=false)")
        build_ids.add(product["build_id"])
    if len(build_ids) != 1:
        raise ValueError(f"client products disagree on build_id: {build_ids}")
    # build_id comes from the product manifests (untrusted input): it
    # must be one safe component, never "../.." or an absolute path,
    # or the cleanup below would delete an arbitrary directory.
    build_id = validate_safe_component(build_ids.pop(), "build_id")
    # Pre-planted symlinks at the stable paths would redirect the
    # copies below outside staging; refuse them.
    for name in CLIENTS + ("licenses", "manifest.json", "checksums.txt",
                           "INTERNAL_ONLY.txt", "CURRENT"):
        if (staging_root / name).is_symlink():
            raise ValueError(
                f"staging entry must not be a symlink: {staging_root / name}")
    version_dir = staging_root / "versions" / build_id
    safe_rmtree(version_dir, expected_parent=staging_root / "versions",
                allowed_names={build_id})
    for client in CLIENTS:
        client_dir = internal_root / client
        for source in _product_files(client_dir):
            relative = source.relative_to(client_dir)
            for base in (staging_root, version_dir):
                destination = base / client / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, destination)
            staged.append({
                "path": f"{client}/{relative.as_posix()}",
                "sha256": sha256_file(source),
                "size_bytes": source.stat().st_size,
            })
        for name in ("ATTRIBUTION.md", "attribution.json"):
            source = client_dir / name
            if source.is_file():
                for base in (staging_root, version_dir):
                    destination = base / client / name
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source, destination)
        licenses = client_dir / "licenses"
        if licenses.is_dir():
            for source in sorted(licenses.iterdir()):
                if source.is_file():
                    for base in (staging_root, version_dir):
                        destination = base / "licenses" / source.name
                        destination.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(source, destination)
    manifest = {
        "schema_version": "1.0.0",
        "kind": "raw-staging-design-exercise",
        "public_export": False,
        "build_id": build_id,
        "file_count": len(staged),
        "files": sorted(staged, key=lambda e: e["path"]),
    }
    for base in (staging_root, version_dir):
        (base / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True)
            + "\n", encoding="utf-8")
        (base / "checksums.txt").write_text(
            "".join(f"{e['sha256']}  {e['path']}\n" for e in manifest["files"]),
            encoding="utf-8")
        (base / "INTERNAL_ONLY.txt").write_text(
            "INTERNAL ONLY - raw staging design exercise, "
            "NOT FOR PUBLIC DISTRIBUTION\npublic_export=false\n"
            f"build_id={build_id}\n", encoding="utf-8")
    (staging_root / "CURRENT").write_text(build_id + "\n", encoding="utf-8")
    versions = sorted(p.name for p in (staging_root / "versions").iterdir()
                      if p.is_dir() and not p.is_symlink())
    for stale in versions[:-KEEP_VERSIONS]:
        safe_rmtree(staging_root / "versions" / stale,
                    expected_parent=staging_root / "versions",
                    allowed_names={stale})
    return {"build_id": build_id, "file_count": len(staged),
            "staging_root": str(staging_root)}


def rollback(staging_root: Path, build_id: str) -> dict[str, Any]:
    """Restore stable paths from versions/<build_id> (local exercise)."""
    staging_root = _validate_staging_root(staging_root)
    build_id = validate_safe_component(build_id, "build_id")
    version_dir = staging_root / "versions" / build_id
    if version_dir.is_symlink() or not version_dir.is_dir():
        raise ValueError(f"no staged version to roll back to: {build_id}")
    for client in CLIENTS + ("licenses",):
        current = staging_root / client
        safe_rmtree(current, expected_parent=staging_root,
                    allowed_names=set(CLIENTS + ("licenses",)))
        source = version_dir / client
        if source.is_symlink():
            raise ValueError(
                f"staged version entry must not be a symlink: {source}")
        if source.is_dir():
            shutil.copytree(source, current)
    for name in ("manifest.json", "checksums.txt", "INTERNAL_ONLY.txt",
                 "CURRENT"):
        if (staging_root / name).is_symlink() \
                or (version_dir / name).is_symlink():
            raise ValueError(f"staging entry must not be a symlink: {name}")
    for name in ("manifest.json", "checksums.txt", "INTERNAL_ONLY.txt"):
        shutil.copyfile(version_dir / name, staging_root / name)
    (staging_root / "CURRENT").write_text(build_id + "\n", encoding="utf-8")
    return {"build_id": build_id, "staging_root": str(staging_root)}


def publish(staging_root: Path) -> None:
    """Refuse by design until public export is separately approved."""
    staging_root = _validate_staging_root(staging_root)
    markers = list(staging_root.rglob("INTERNAL_ONLY.txt"))
    manifest_path = staging_root / "manifest.json"
    public_export = None
    if manifest_path.is_file():
        public_export = json.loads(
            manifest_path.read_text(encoding="utf-8")).get("public_export")
    raise ValueError(
        "publishing refused: public export is closed "
        f"(INTERNAL_ONLY markers: {len(markers)}, "
        f"manifest public_export={public_export!r}); a separate user "
        "approval and a public-export build are required")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p_stage = sub.add_parser("stage")
    p_stage.add_argument("--internal-root", type=Path, required=True,
                         help="<output>/internal containing client products")
    p_stage.add_argument("--staging-root", type=Path, required=True,
                         help="must be <output>/internal/raw-staging")
    p_roll = sub.add_parser("rollback")
    p_roll.add_argument("--staging-root", type=Path, required=True)
    p_roll.add_argument("--build-id", required=True)
    p_pub = sub.add_parser("publish")
    p_pub.add_argument("--staging-root", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "stage":
        print(json.dumps(stage(args.internal_root, args.staging_root)))
    elif args.command == "rollback":
        print(json.dumps(rollback(args.staging_root, args.build_id)))
    else:
        publish(args.staging_root)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
