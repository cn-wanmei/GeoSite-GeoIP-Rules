"""Loyalsoldier GEOIP service tests (geoip-service).

Synthetic fixture only: geoip-service/google|netflix|telegram|
twitter are standalone Loyalsoldier/geoip service prefix sets
(CC-BY-SA-4.0 AND GPL-3.0-only + MaxMind attribution), strictly
separate from geoip-country geolocation and rir-country
registration, optional in snapshots predating them, fail-closed in
both directions (service-prefix only from Loyalsoldier;
Loyalsoldier only produces it), and the attribution must ride
every distributed surface.
"""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
import build_dist  # noqa: E402
from build_internal_clients import build_clients  # noqa: E402
from internal_snapshot import (  # noqa: E402
    LOYAL_ATTRIBUTION, LOYAL_SOURCE_ID, load_snapshot_ir,
    require_internal_record)
from reconcile_internal_products import reconcile  # noqa: E402
from test_build_egern_from_snapshot import build_snapshot, geoip_record
from test_china_list import add_china_source, add_licenses
from test_dbip_geoip_country import add_dbip_source

CLIENTS = ["mihomo", "sing-box", "egern", "surge", "loon",
           "quantumult-x", "shadowrocket", "v2ray", "xray"]
LOYAL_RECORDS = [
    geoip_record("ip-prefix", "service-prefix", "loyal-google",
                 prefix="192.0.2.0/24", address_family=4,
                 category="google"),
    geoip_record("ip-prefix", "service-prefix", "loyal-google",
                 prefix="2001:db8::/32", address_family=6,
                 category="google"),
    geoip_record("ip-prefix", "service-prefix", "loyal-netflix",
                 prefix="198.51.100.0/24", address_family=4,
                 category="netflix"),
    geoip_record("ip-prefix", "service-prefix", "loyal-telegram",
                 prefix="203.0.113.0/24", address_family=4,
                 category="telegram"),
    geoip_record("ip-prefix", "service-prefix", "loyal-twitter",
                 prefix="2001:db8:1::/48", address_family=6,
                 category="twitter"),
    geoip_record("ip-prefix", "service-prefix", "loyal-cloudflare",
                 prefix="192.0.3.0/24", address_family=4,
                 category="cloudflare"),
    geoip_record("ip-prefix", "service-prefix", "loyal-cloudfront",
                 prefix="192.0.4.0/24", address_family=4,
                 category="cloudfront"),
    geoip_record("ip-prefix", "service-prefix", "loyal-facebook",
                 prefix="192.0.5.0/24", address_family=4,
                 category="facebook"),
    geoip_record("ip-prefix", "service-prefix", "loyal-fastly",
                 prefix="192.0.6.0/24", address_family=4,
                 category="fastly"),
    geoip_record("ip-prefix", "service-prefix", "loyal-private",
                 prefix="192.0.7.0/24", address_family=4,
                 category="private"),
    geoip_record("ip-prefix", "service-prefix", "loyal-tor",
                 prefix="192.0.8.0/24", address_family=4,
                 category="tor"),
]


def add_loyal_source(snapshot_root: Path, manifest_path: Path,
                     records=None, attribution=LOYAL_ATTRIBUTION,
                     license_name="CC-BY-SA-4.0 AND GPL-3.0-only"
                     ) -> Path:
    records = records if records is not None else LOYAL_RECORDS
    files = {
        "geoip/loyalsoldier-geoip-service.records.jsonl": (
            "geoip-loyalsoldier-service-records", records),
        "geoip/loyalsoldier-geoip-service.source-files.jsonl": (
            "geoip-loyalsoldier-service-source-files", [{
                "source_file_id": f"loyal-{svc}",
                "source_id": LOYAL_SOURCE_ID,
                "category": svc,
                "license": "CC-BY-SA-4.0 AND GPL-3.0-only",
                "attribution": LOYAL_ATTRIBUTION,
            } for svc in ("cloudflare", "cloudfront", "facebook",
                          "fastly", "google", "netflix", "private",
                          "telegram", "tor", "twitter")]),
        "geoip/loyalsoldier-geoip-service-summary.json": (
            "geoip-summary", [{"category": "geoip-service"}]),
    }
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["sources"].append({
        "source_id": LOYAL_SOURCE_ID,
        "upstream_repository": "Loyalsoldier/geoip",
        "upstream_commit": "5" * 40,
        "upstream_release": "202612310016",
        "license": license_name,
        "license_scope": "repository",
        "license_status": "approved",
        "attribution_text": attribution,
        "attribution_url": "https://www.maxmind.com",
    })
    for rel, (role, rows) in files.items():
        path = snapshot_root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        content = "".join(json.dumps(r, sort_keys=True) + "\n"
                          for r in rows)
        path.write_text(content, encoding="utf-8")
        manifest["data_files"].append({
            "path": rel, "role": role, "source_id": LOYAL_SOURCE_ID,
            "record_count": len(rows),
            "size_bytes": len(content.encode("utf-8")),
            "sha256": hashlib.sha256(
                content.encode("utf-8")).hexdigest(),
        })
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n",
                             encoding="utf-8")
    licenses = snapshot_root / "licenses"
    licenses.mkdir(parents=True, exist_ok=True)
    (licenses / "loyalsoldier-CC-BY-SA-4.0-LICENSE").write_text(
        "CC BY-SA 4.0 fixture\n")
    (licenses / "loyalsoldier-GPL-3.0-LICENSE").write_text(
        "GPL 3.0 fixture\n")
    return manifest_path


class LoyalsoldierGeoipServiceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.snapshot = self.root / "snapshot"
        self.manifest = build_snapshot(self.snapshot)
        add_china_source(self.snapshot, self.manifest)
        add_dbip_source(self.snapshot, self.manifest)
        add_loyal_source(self.snapshot, self.manifest)
        add_licenses(self.snapshot)

    def test_internal_render_and_reconcile(self):
        ir = load_snapshot_ir(self.manifest)
        self.assertEqual(
            ir["grouped"][("geoip-service/google", "ip_cidr4")],
            {"192.0.2.0/24"})
        self.assertEqual(
            ir["grouped"][("geoip-service/google", "ip_cidr6")],
            {"2001:db8::/32"})
        self.assertEqual(
            ir["grouped"][("geoip-service/twitter", "ip_cidr6")],
            {"2001:db8:1::/48"})
        out = self.root / "out"
        build_clients(self.manifest, out,
                      CLIENTS)
        internal = out / "internal"
        result = reconcile(self.manifest, internal)
        self.assertEqual(result["geoip_service"]["values"],
                         len(LOYAL_RECORDS))
        self.assertEqual(result["geoip_service"]["license"],
                         "CC-BY-SA-4.0 AND GPL-3.0-only")
        classical = (internal / "mihomo/geoip-service/google.yaml"
                     ).read_text()
        self.assertIn("IP-CIDR,192.0.2.0/24,no-resolve", classical)
        self.assertIn("MaxMind", classical)
        fragment = json.loads(
            (internal / "v2ray/geoip-service/google.json").read_text())
        self.assertEqual(sorted(fragment["ip"]),
                         ["192.0.2.0/24", "2001:db8::/32"])
        # geoip.dat (task 5): exactly the three dat clients,
        # DB-IP geoip-country categories only.
        self.assertEqual(
            sorted(p.relative_to(internal).as_posix()
                   for p in internal.rglob("geoip.dat")),
            ["mihomo/geoip.dat", "v2ray/geoip.dat",
             "xray/geoip.dat"])

    def test_dist_build_and_loyal_gate(self):
        out = self.root / "out"
        build_clients(self.manifest, out, CLIENTS)
        dist = self.root / "dist-tree"
        summary = build_dist.build(
            out / "internal", self.manifest, self.snapshot, dist,
            rules_commit="d" * 40, updated="2027-01-02", tag=None)
        self.assertEqual(summary["geoip_service"]["rule_count"],
                         len(LOYAL_RECORDS))
        self.assertEqual(
            summary["geoip_service"]["by_category"],
            {"cloudflare": 1, "cloudfront": 1, "facebook": 1,
             "fastly": 1, "google": 2, "netflix": 1, "private": 1,
             "telegram": 1, "tor": 1,
             "twitter": 1})
        self.assertEqual(summary["geoip_service"]["attribution"],
                         LOYAL_ATTRIBUTION)
        for svc in ("cloudflare", "cloudfront", "facebook", "fastly",
                    "google", "netflix", "private", "telegram",
                    "tor", "twitter"):
            for rel in (
                    f"mihomo/geoip-service/classical/{svc}.yaml",
                    f"mihomo/geoip-service/ipcidr/{svc}.yaml",
                    f"sing-box/geoip-service/source/{svc}.json",
                    f"surge/geoip-service/rule-set/{svc}.list",
                    f"loon/geoip-service/{svc}.list",
                    f"quantumultx/geoip-service/{svc}.list",
                    f"shadowrocket/geoip-service/{svc}.list",
                    f"v2ray/geoip-service/{svc}.json",
                    f"xray/geoip-service/{svc}.json"):
                self.assertTrue((dist / rel).is_file(), rel)
        for rel in ("egern/geoip-service/ip-cidr-set/google.yaml",
                    "egern/geoip-service/ip-cidr6-set/google.yaml",
                    "catalog/geoip-service.json",
                    "licenses/loyalsoldier-CC-BY-SA-4.0-LICENSE",
                    "licenses/loyalsoldier-GPL-3.0-LICENSE",
                    "attribution.json"):
            self.assertTrue((dist / rel).is_file(), rel)
        catalog = json.loads(
            (dist / "catalog/geoip-service.json").read_text())
        by_label = {e["label"]: e for e in catalog["entries"]}
        self.assertEqual(sorted(by_label),
                         ["cloudflare", "cloudfront", "facebook", "fastly",
                          "google", "netflix", "private", "telegram",
                          "tor", "twitter"])
        self.assertEqual(by_label["google"]["rule_count"], 2)
        self.assertEqual(by_label["google"]["license"],
                         "CC-BY-SA-4.0 AND GPL-3.0-only")
        self.assertEqual(by_label["google"]["attribution"],
                         LOYAL_ATTRIBUTION)
        header = (dist / "mihomo/geoip-service/classical/google.yaml"
                  ).read_text().splitlines()[:8]
        self.assertTrue(any("Loyalsoldier/geoip" in line
                            and "CC-BY-SA-4.0" in line
                            for line in header))
        self.assertTrue(any("MaxMind" in line for line in header))
        manifest = json.loads((dist / "manifest.json").read_text())
        upstream = manifest["upstream"][LOYAL_SOURCE_ID]
        self.assertEqual(upstream["license"],
                         "CC-BY-SA-4.0 AND GPL-3.0-only")
        self.assertEqual(upstream["release"], "202612310016")
        self.assertEqual(upstream["attribution_text"],
                         LOYAL_ATTRIBUTION)
        self.assertIn("CC-BY-SA-4.0", manifest["public_export_scope"])
        for rel in ("ATTRIBUTION.md", "README.md",
                    "mihomo/README.md", "sing-box/README.md",
                    "egern/README.md", "surge/README.md",
                    "loon/README.md", "quantumultx/README.md",
                    "shadowrocket/README.md",
                    "v2ray/README.md", "xray/README.md",
                    "mihomo/RULESETS.md", "v2ray/RULESETS.md"):
            text = (dist / rel).read_text()
            self.assertIn("geoip-service", text, rel)
            self.assertIn("Loyalsoldier", text, rel)
            self.assertIn("MaxMind", text, rel)
        self.assertIn("30 days",
                      (dist / "ATTRIBUTION.md").read_text())
        records, _ = build_dist.plan_records(
            build_dist.load_product_manifests(
                out / "internal",
                json.loads(self.manifest.read_text())["build_id"]))
        files = sorted(p.relative_to(dist).as_posix()
                       for p in dist.rglob("*") if p.is_file())
        checks = build_dist.loyalsoldier_gate_checks(
            records, files, manifest, dist, True)
        self.assertTrue(all(ok for ok, _ in checks), checks)
        # Canonical per-value reconciliation covers geoip-service.
        from dist_canonical_gate import canonical_gate_checks
        canonical = canonical_gate_checks(
            self.manifest, dist, records, files, build_dist.stem)
        self.assertTrue(all(ok for ok, _ in canonical), canonical)

    def test_dist_without_loyal_source_still_builds(self):
        snapshot = self.root / "snapshot-old"
        manifest = build_snapshot(snapshot)
        add_licenses(snapshot, china=False)
        out = self.root / "out-old"
        build_clients(manifest, out, CLIENTS)
        dist = self.root / "dist-old"
        summary = build_dist.build(
            out / "internal", manifest, snapshot, dist,
            rules_commit="d" * 40, updated="2027-01-02", tag=None)
        self.assertIsNone(summary["geoip_service"])
        self.assertFalse(any(
            "geoip-service" in p.relative_to(dist).as_posix()
            and p.name != "geoip-service.json"
            for p in dist.rglob("*") if p.is_file()))
        checks = build_dist.loyalsoldier_gate_checks(
            [], sorted(p.relative_to(dist).as_posix()
                       for p in dist.rglob("*") if p.is_file()),
            {}, dist, False)
        self.assertTrue(all(ok for ok, _ in checks), checks)
        orphan = build_dist.loyalsoldier_gate_checks(
            [], ["mihomo/geoip-service/classical/google.yaml"],
            {}, dist, False)
        self.assertFalse(all(ok for ok, _ in orphan), orphan)


class LoyalsoldierNegativeTest(unittest.TestCase):
    def test_record_gate_both_directions(self):
        record = LOYAL_RECORDS[0]
        require_internal_record(record, source_id=LOYAL_SOURCE_ID)
        with self.assertRaises(ValueError):  # ipverse claiming service
            require_internal_record(
                record, source_id="geoip.ipverse.country-ip-blocks")
        with self.assertRaises(ValueError):  # loyal claiming rir
            require_internal_record(
                geoip_record("ip-prefix", "rir-delegated-country",
                             "loyal-google", prefix="192.0.2.0/24",
                             address_family=4, country_code="CN"),
                source_id=LOYAL_SOURCE_ID)
        with self.assertRaises(ValueError):  # unknown category
            require_internal_record(
                geoip_record("ip-prefix", "service-prefix",
                             "loyal-x", prefix="192.0.2.0/24",
                             address_family=4, category="youtube"),
                source_id=LOYAL_SOURCE_ID)
        with self.assertRaises(ValueError):  # country_code present
            require_internal_record(
                geoip_record("ip-prefix", "service-prefix",
                             "loyal-google", prefix="192.0.2.0/24",
                             address_family=4, category="google",
                             country_code="US"),
                source_id=LOYAL_SOURCE_ID)

    def test_missing_attribution_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            snapshot = root / "snapshot"
            manifest = build_snapshot(snapshot)
            add_loyal_source(snapshot, manifest,
                             attribution="Loyalsoldier")
            with self.assertRaises(ValueError):
                load_snapshot_ir(manifest)


if __name__ == "__main__":
    unittest.main()
