import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from generate_attribution import DEFAULT_SCHEMA, build_attribution  # noqa: E402

SCHEMA = json.loads(DEFAULT_SCHEMA.read_text(encoding="utf-8"))
FIXTURE = ROOT / "tests" / "fixtures" / "attribution_manifest_dbip.json"


def load_manifest():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


class AttributionGeneratorTests(unittest.TestCase):
    def test_generates_machine_readable_and_markdown_notices(self):
        payload, markdown = build_attribution(load_manifest(), SCHEMA)
        self.assertEqual(payload["sources"][0]["source_id"], "geoip.dbip.lite")
        self.assertEqual(len(payload["sources"][0]["obligations"]), 2)
        self.assertIn("IP Geolocation by DB-IP", markdown)
        self.assertIn("dbip-web-link", markdown)

    def test_pending_obligation_blocks_generation(self):
        manifest = load_manifest()
        manifest["sources"][0]["obligations"][0]["verification_status"] = "pending"
        with self.assertRaisesRegex(ValueError, "publication blocked"):
            build_attribution(manifest, SCHEMA)

    def test_blocked_obligation_blocks_generation(self):
        manifest = load_manifest()
        manifest["sources"][0]["obligations"][0]["verification_status"] = "blocked"
        with self.assertRaisesRegex(ValueError, "publication blocked"):
            build_attribution(manifest, SCHEMA)

    def test_missing_evidence_blocks_generation(self):
        manifest = load_manifest()
        manifest["sources"][0]["obligations"][0]["evidence_ref"] = None
        with self.assertRaisesRegex(ValueError, "missing evidence_ref"):
            build_attribution(manifest, SCHEMA)

    def test_unknown_target_artifact_blocks_generation(self):
        manifest = load_manifest()
        manifest["sources"][0]["obligations"][0]["target_artifacts"].append("unlisted/output.txt")
        with self.assertRaisesRegex(ValueError, "unknown target artifacts"):
            build_attribution(manifest, SCHEMA)

    def test_unapproved_license_status_fails_schema(self):
        manifest = load_manifest()
        manifest["sources"][0]["license_status"] = "review"
        with self.assertRaisesRegex(ValueError, "invalid attribution manifest"):
            build_attribution(manifest, SCHEMA)

    def test_missing_web_target_from_manifest_is_rejected(self):
        manifest = load_manifest()
        manifest["target_artifacts"].remove("web/geoip-lookup-page")
        with self.assertRaisesRegex(ValueError, "unknown target artifacts"):
            build_attribution(manifest, SCHEMA)


if __name__ == "__main__":
    unittest.main()
