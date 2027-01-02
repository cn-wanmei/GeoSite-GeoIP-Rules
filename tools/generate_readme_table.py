#!/usr/bin/env python3
"""Generate the README subscription table from dist catalog JSON.

Usage: generate_readme_table.py --catalog-dir <dist>/catalog
Prints the Markdown table between the README markers
<!-- BEGIN catalog-subscription-table --> ... <!-- END ... --> so the
homepage table can never drift from the published catalog counts.
"""
from __future__ import annotations

import argparse
import json
import pathlib

RAW = "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist"
COMMON = ["google", "china-list", "github", "geolocation-cn"]
CLIENT_LABELS = [("mihomo", "Mihomo"), ("sing-box", "sing-box"),
                 ("egern", "Egern"), ("surge", "Surge"), ("loon", "Loon"),
                 ("quantumult-x", "Quantumult X"),
                 ("shadowrocket", "Shadowrocket")]


def table(catalog_dir: pathlib.Path) -> str:
    geosite = json.loads((catalog_dir / "geosite.json").read_text())
    by_label = {e["label"]: e for e in geosite["entries"]}
    lines = ["| 客户端 | " + " | ".join(COMMON) + " |",
             "|---|" + "---|" * len(COMMON)]
    for client, label in CLIENT_LABELS:
        cells = []
        for name in COMMON:
            entry = by_label[name]
            paths = [p for p in entry["clients"][client]
                     if not p.endswith("geosite.dat")]
            if client == "mihomo":
                paths = [p for p in paths if "/classical/" in p]
            elif client == "sing-box":
                paths = [p for p in paths if p.endswith(".srs")]
            count = entry["client_rule_counts"][client]
            links = "<br>".join(
                f"[{pathlib.PurePosixPath(p).name}]({RAW}/{p})"
                for p in paths)
            cells.append(f"{links}（{count:,} 条）")
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    categories = len({e["base_label"] for e in geosite["entries"]})
    lines.append(
        f"| V2Ray / Xray | [geosite.dat]({RAW}/v2ray/geosite.dat) / "
        f"[geosite.dat]({RAW}/xray/geosite.dat)（全部 "
        f"{categories:,} 类别，以 `geosite:<label>` 引用） "
        "| 同左 | 同左 | 同左 |")
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog-dir", type=pathlib.Path, required=True)
    args = parser.parse_args(argv)
    print(table(args.catalog_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
