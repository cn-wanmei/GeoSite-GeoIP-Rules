#!/usr/bin/env python3
"""Generate ATTRIBUTION.md and attribution.json from verified obligation evidence."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SCHEMA = ROOT / "schemas" / "attribution-manifest.schema.json"


def build_attribution(manifest: dict[str, Any], schema: dict[str, Any]) -> tuple[dict[str, Any], str]:
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(manifest), key=lambda item: list(map(str, item.path)))
    if errors:
        details = "; ".join(
            f"{'.'.join(str(part) for part in error.absolute_path) or '$'}: {error.message}"
            for error in errors
        )
        raise ValueError(f"invalid attribution manifest: {details}")

    declared_targets = set(manifest["target_artifacts"])
    output_sources: list[dict[str, Any]] = []
    markdown_lines = [
        "# Attribution and License Notices",
        "",
        f"Generated: {manifest['generated_at']}",
        "",
        "This notice is generated from source-specific license obligations and their verification evidence.",
        ""
    ]

    for source in sorted(manifest["sources"], key=lambda item: item["source_id"]):
        obligations = []
        markdown_lines.extend([
            f"## {source['source_id']}",
            "",
            f"- Snapshot: {source['snapshot_id']}",
            f"- License: {source['license']}",
            f"- License URL: {source['license_url']}",
            f"- Attribution: {source['attribution_text']}",
            ""
        ])

        for obligation in sorted(source["obligations"], key=lambda item: item["obligation_id"]):
            if obligation["verification_status"] != "verified":
                raise ValueError(
                    f"publication blocked: {source['source_id']} / "
                    f"{obligation['obligation_id']} is {obligation['verification_status']}"
                )
            if not obligation["evidence_ref"]:
                raise ValueError(
                    f"publication blocked: missing evidence_ref for "
                    f"{source['source_id']} / {obligation['obligation_id']}"
                )
            targets = set(obligation["target_artifacts"])
            unknown_targets = targets - declared_targets
            if unknown_targets:
                raise ValueError(
                    f"unknown target artifacts for {source['source_id']} / "
                    f"{obligation['obligation_id']}: {', '.join(sorted(unknown_targets))}"
                )

            obligations.append({
                "obligation_id": obligation["obligation_id"],
                "description": obligation["description"],
                "required_for": sorted(obligation["required_for"]),
                "target_artifacts": sorted(targets),
                "verification_status": "verified",
                "evidence_ref": obligation["evidence_ref"]
            })
            markdown_lines.extend([
                f"### {obligation['obligation_id']}",
                "",
                obligation["description"],
                "",
                f"- Applies to: {', '.join(sorted(obligation['required_for']))}",
                f"- Target artifacts: {', '.join(sorted(targets))}",
                f"- Verification evidence: {obligation['evidence_ref']}",
                "- Verification status: verified",
                ""
            ])

        output_sources.append({
            "source_id": source["source_id"],
            "snapshot_id": source["snapshot_id"],
            "license": source["license"],
            "license_url": source["license_url"],
            "attribution_text": source["attribution_text"],
            "obligations": obligations
        })

    payload = {
        "schema_version": "1.0.0",
        "generated_at": manifest["generated_at"],
        "target_artifacts": sorted(declared_targets),
        "sources": output_sources
    }
    return payload, "\n".join(markdown_lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        schema = json.loads(args.schema.read_text(encoding="utf-8"))
        payload, markdown = build_attribution(manifest, schema)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "attribution.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8"
    )
    (args.output_dir / "ATTRIBUTION.md").write_text(markdown, encoding="utf-8")
    print(
        f"OK: generated attribution sidecars for "
        f"{len(payload['sources'])} sources and {len(payload['target_artifacts'])} target artifacts"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
