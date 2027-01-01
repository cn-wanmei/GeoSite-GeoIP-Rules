import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
from build_internal_clients import build_clients  # noqa: E402
from internal_snapshot import (  # noqa: E402
    CAPABILITY_MATRIX, load_internal_manifest, verify_accounting)
from stage_raw import publish, rollback, stage  # noqa: E402
from test_build_egern_from_snapshot import (  # noqa: E402
    build_snapshot, default_files, geosite_record)


def stage3_files():
    files = default_files()
    role, source_id, records = files["geosite/v2fly-canonical.jsonl"]
    records = records + [
        geosite_record("google", "www.google.com", matcher_type="domain"),
        geosite_record("google", "tube", matcher_type="domain_keyword"),
        geosite_record("google", r"^a{1,3}\.google\.com$",
                       matcher_type="domain_regex"),
    ]
    files["geosite/v2fly-canonical.jsonl"] = (role, source_id, records)
    return files


class Stage3ClientsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.manifest = build_snapshot(self.root / "snapshot", stage3_files())
        self.out = self.root / "out"
        build_clients(self.manifest, self.out,
                      ["mihomo", "sing-box", "egern"])
        self.internal = self.out / "internal"

    def product(self, client):
        return json.loads(
            (self.internal / client / "product-manifest.json").read_text())

    def unsupported(self, client):
        return json.loads(
            (self.internal / client / "unsupported-report.json").read_text())

    def test_mihomo_classical_and_derived(self):
        classical = (self.internal / "mihomo/geosite/google.yaml").read_text()
        self.assertIn("# INTERNAL ONLY", classical)
        self.assertIn("  - DOMAIN,www.google.com", classical)
        self.assertIn("  - DOMAIN-SUFFIX,google.com", classical)
        self.assertIn("  - DOMAIN-KEYWORD,tube", classical)
        self.assertIn(r'"DOMAIN-REGEX,^a{1,3}\\.google\\.com$"', classical)
        domain = (self.internal / "mihomo/geosite/google.domain.yaml").read_text()
        self.assertIn('"www.google.com"', domain)
        self.assertIn('"+.google.com"', domain)
        self.assertNotIn("tube", domain)
        country = (self.internal / "mihomo/rir-country/US.yaml").read_text()
        self.assertIn("IP-CIDR,192.0.2.0/24,no-resolve", country)
        asn = (self.internal / "mihomo/asn-registration.yaml").read_text()
        self.assertIn("IP-ASN,13335", asn)
        meta = {f["path"]: f for f in self.product("mihomo")["files"]}
        self.assertTrue(meta["geosite/google.domain.yaml"]["lossy_derived"])
        self.assertEqual(
            meta["geosite/google.domain.yaml"]["lossy_missing_values"], 2)
        for path in meta:
            self.assertNotIn("geoip", path.lower())
        report = self.unsupported("mihomo")
        statuses = {(e["matcher"], e["capability_status"])
                    for e in report["entries"]}
        self.assertIn(("domain_regex", "derived-lossy"), statuses)
        self.assertIn(("asn-origin-prefix", "unsupported-report"), statuses)
        acc = report["accounting"]
        self.assertEqual(acc["input_records"],
                         acc["rendered_records"] + acc["unsupported_records"]
                         + acc["excluded_records"])

    def test_sing_box_json_v1_and_asn_unsupported(self):
        doc = json.loads(
            (self.internal / "sing-box/geosite/google.json").read_text())
        self.assertEqual(doc["version"], 1)
        rule = doc["rules"][0]
        self.assertEqual(rule["domain"], ["www.google.com"])
        # No leading dot: bare suffix matches itself + subdomains.
        self.assertEqual(rule["domain_suffix"], ["google.com"])
        self.assertEqual(rule["domain_keyword"], ["tube"])
        country = json.loads(
            (self.internal / "sing-box/rir-country/US.json").read_text())
        self.assertEqual(country["rules"], [{"ip_cidr": ["192.0.2.0/24"]}])
        self.assertFalse((self.internal / "sing-box/asn-registration.json")
                         .exists())
        report = self.unsupported("sing-box")
        asn_entries = [e for e in report["entries"] if e["matcher"] == "asn"]
        self.assertEqual(sum(e["record_count"] for e in asn_entries), 2)
        acc = report["accounting"]
        self.assertEqual(acc["unsupported_records"], 2)
        self.assertEqual(acc["input_records"],
                         acc["rendered_records"] + acc["unsupported_records"]
                         + acc["excluded_records"])
        attribution = (self.internal / "sing-box/attribution.json").read_text()
        self.assertNotIn("sing", attribution.lower().replace("sing-box", ""))

    def test_egern_research_sidecars(self):
        self.assertEqual(CAPABILITY_MATRIX["egern"]["domain"],
                         "research-native")
        for name in ("INTERNAL_ONLY.txt", "product-manifest.json",
                     "unsupported-report.json", "ATTRIBUTION.md",
                     "attribution.json", "internal-egern-manifest.json"):
            self.assertTrue((self.internal / "egern" / name).is_file(), name)
        asn = (self.internal / "egern/asn-registration.asn_set.yaml").read_text()
        self.assertIn('"AS13335"', asn)

    def test_merged_snapshot_rejected(self):
        manifest = json.loads(self.manifest.read_text())
        manifest["snapshot_kind"] = "geosite-merged-internal"
        merged = self.root / "merged-manifest.json"
        merged.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, "snapshot_kind"):
            load_internal_manifest(merged)
        with self.assertRaisesRegex(ValueError, "snapshot_kind"):
            build_clients(merged, self.root / "out2", ["mihomo"])

    def test_review_source_rejected(self):
        manifest = json.loads(self.manifest.read_text())
        manifest["sources"][0]["source_id"] = "geosite.sing.domain-list"
        manifest["sources"][0]["license_status"] = "review"
        bad = self.root / "bad-manifest.json"
        bad.write_text(json.dumps(manifest))
        with self.assertRaises(ValueError):
            load_internal_manifest(bad)

    def test_accounting_mismatch_fails(self):
        ir = {"total_records": 10, "excluded": {"asn-origin-prefix": 1}}
        with self.assertRaisesRegex(ValueError, "accounting mismatch"):
            verify_accounting(ir, unsupported_records=1, rendered_records=1)

    def test_raw_staging_and_publish_refusal(self):
        staging = self.internal / "raw-staging"
        result = stage(self.internal, staging)
        self.assertTrue((staging / "CURRENT").is_file())
        self.assertTrue((staging / "checksums.txt").is_file())
        self.assertTrue((staging / "mihomo/geosite/google.yaml").is_file())
        rolled = rollback(staging, result["build_id"])
        self.assertEqual(rolled["build_id"], result["build_id"])
        with self.assertRaisesRegex(ValueError, "publishing refused"):
            publish(staging)

    def test_tool_version_mismatch_refused(self):
        fake = self.root / "mihomo"
        fake.write_text("#!/bin/sh\necho 'Mihomo Meta v0.0.0'\n")
        fake.chmod(0o755)
        with self.assertRaisesRegex(ValueError, "version mismatch"):
            build_clients(self.manifest, self.root / "out3", ["mihomo"],
                          mihomo_bin=fake)


if __name__ == "__main__":
    unittest.main()


class GeositeDatTest(unittest.TestCase):
    def test_dat_roundtrip_and_mirror(self):
        from geosite_dat import decode_geosite_dat
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = build_snapshot(root / "snapshot", stage3_files())
            build_clients(manifest, root / "out", ["mihomo"])
            dat = (root / "out/internal/mihomo/geosite.dat").read_bytes()
            entries = decode_geosite_dat(dat)
            self.assertIn(("domain_suffix", "google.com", ()),
                          entries["google"])
            self.assertIn(("domain_keyword", "tube", ()), entries["google"])
            mirror = (root / "out/internal/mihomo/mirror/"
                      "geosite-plain.txt").read_text()
            self.assertIn("transparent mirror", mirror)
            self.assertIn("domain:google.com", mirror)
            checksum = (root / "out/internal/mihomo/"
                        "geosite.dat.sha256sum").read_text()
            self.assertIn("geosite.dat", checksum)
