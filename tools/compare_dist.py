#!/usr/bin/env python3
"""Compare a candidate dist manifest against the previous release.

Publish gate (Claude review 2027-01-02): a new dist tree must not
silently lose paths or shrink rule counts versus the version users
currently subscribe to.  Deleted paths fail by default (explicit
--allow-path-deletions dispatch override only); per-client value
totals and file count may not drop more than --max-drop-pct percent.
Added paths are allowed and reported (geoip.dat task 5: the first
dist carrying mihomo/v2ray/xray geoip.dat + .sha256sum adds six
paths versus r7 -- that must pass, while a partial geoip.dat trio
or a later deletion of any of them must fail).
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

GEOIP_DAT_PATHS = tuple(
    f"{client}/geoip.dat{sidecar}"
    for client in ("mihomo", "v2ray", "xray")
    for sidecar in ("", ".sha256sum"))


def compare(previous: dict, candidate: dict, max_drop_pct: float = 5.0,
            allow_path_deletions: bool = False) -> list[str]:
    failures = []
    prev_paths = {f["path"] for f in previous.get("files", [])}
    new_paths = {f["path"] for f in candidate.get("files", [])}
    added_geoip = [p for p in GEOIP_DAT_PATHS if p in new_paths]
    if added_geoip and len(added_geoip) != len(GEOIP_DAT_PATHS):
        failures.append(
            f"geoip.dat trio incomplete in candidate "
            f"(present={added_geoip}); mihomo/v2ray/xray geoip.dat "
            "and .sha256sum must ship together or not at all")
    deleted = sorted(prev_paths - new_paths)
    if deleted and not allow_path_deletions:
        failures.append(
            f"{len(deleted)} paths deleted vs previous dist "
            f"(e.g. {deleted[:5]}); rerun with explicit "
            "allow_path_deletions only if intentional")
    for key in ("file_count",):
        prev, new = previous.get(key, 0), candidate.get(key, 0)
        if prev and new < prev * (1 - max_drop_pct / 100):
            failures.append(
                f"{key} dropped {prev} -> {new} "
                f"(> {max_drop_pct}% threshold)")
    prev_clients = previous.get("clients", {})
    new_clients = candidate.get("clients", {})
    for client in sorted(set(prev_clients) | set(new_clients)):
        if client not in new_clients:
            failures.append(f"client {client} missing in candidate")
            continue
        for key in ("rule_files", "values"):
            prev = prev_clients.get(client, {}).get(key, 0)
            new = new_clients[client].get(key, 0)
            if prev and new < prev * (1 - max_drop_pct / 100):
                failures.append(
                    f"{client} {key} dropped {prev} -> {new} "
                    f"(> {max_drop_pct}% threshold)")
    return failures


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous-manifest", type=pathlib.Path,
                        required=True)
    parser.add_argument("--candidate-manifest", type=pathlib.Path,
                        required=True)
    parser.add_argument("--max-drop-pct", type=float, default=5.0)
    parser.add_argument("--allow-path-deletions", action="store_true")
    args = parser.parse_args(argv)
    previous = json.loads(args.previous_manifest.read_text())
    candidate = json.loads(args.candidate_manifest.read_text())
    failures = compare(previous, candidate, args.max_drop_pct,
                       args.allow_path_deletions)
    if failures:
        for failure in failures:
            print(f"FAIL {failure}", file=sys.stderr)
        return 1
    prev_paths = {f["path"] for f in previous.get("files", [])}
    new_paths = {f["path"] for f in candidate.get("files", [])}
    added = sorted(new_paths - prev_paths)
    print(f"previous-dist comparison OK "
          f"(files {previous.get('file_count')} -> "
          f"{candidate.get('file_count')}, max drop "
          f"{args.max_drop_pct}%, added paths {len(added)}"
          + (f" e.g. {added[:6]}" if added else "") + ")")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
