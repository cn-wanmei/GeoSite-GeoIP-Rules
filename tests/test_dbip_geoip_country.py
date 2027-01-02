"""Task 4 DB-IP Country Lite tests (CC BY 4.0, geoip-country).

Synthetic fixture only: geoip-country is standalone DB-IP IP
geolocation data, strictly separate from rir-country registration,
optional in snapshots predating it, fail-closed in both directions
(ip-geolocation-country only from DB-IP; DB-IP only produces it),
and the CC BY 4.0 attribution must ride every distributed surface.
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
    DBIP_ATTRIBUTION, DBIP_SOURCE_ID, load_snapshot_ir,
    require_internal_record)
from reconcile_internal_products import reconcile  # noqa: E402
from test_build_egern_from_snapshot import build_snapshot, geoip_record
from test_china_list import add_china_source, add_licenses

CLIENTS = ["mihomo", "sing-box", "egern", "surge", "loon",
           "quantumult-x", "shadowrocket", "v2ray", "xray"]
DBIP_RECORDS = [
    geoip_record("ip-prefix", "ip-geolocation-country", "dbip-file-1",
                 prefix="203.0.113.0/24", address_family=4,
                 country_code="CN"),
    geoip_record("ip-prefix", "ip-geolocation-country", "dbip-file-1",
                 prefix="2001:db8:1::/48", address_family=6,
                 country_code="CN"),
    geoip_record("ip-prefix", "ip-geolocation-country", "dbip-file-1",
                 prefix="198.51.100.0/24", address_family=4,
                 country_code="US"),
    geoip_record("ip-prefix", "ip-geolocation-country", "dbip-file-1",
                 prefix="192.0.2.0/24", address_family=4,
                 country_code="ZZ"),
]


def add_dbip_source(snapshot_root: Path, manifest_path: Path,
                    records=None, attribution=DBIP_ATTRIBUTION,
                    license_name="CC-BY-4.0") -> Path:
    records = records if records is not None else DBIP_RECORDS
    files = {
        "geoip/dbip-country-lite.records.jsonl": (
            "geoip-dbip-country-lite-records", records),
        "geoip/dbip-country-lite.source-files.jsonl": (
            "geoip-dbip-country-lite-source-files", [{
                "source_file_id": "dbip-file-1",
                "source_id": DBIP_SOURCE_ID,
                "license": "CC-BY-4.0",
                "attribution_text": DBIP_ATTRIBUTION,
            }]),
        "geoip/dbip-country-lite-summary.json": (
            "geoip-summary", [{"category": "geoip-country"}]),
    }
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["sources"].append({
        "source_id": DBIP_SOURCE_ID,
        "upstream_repository": "https://db-ip.com/db/download/"
                               "ip-to-country-lite",
        "upstream_release": "2027-01",
        "license": license_name,
        "license_scope": "dataset",
        "license_status": "approved",
        "attribution_text": attribution,
        "attribution_url": "https://db-ip.com",
    })
    for rel, (role, rows) in files.items():
        path = snapshot_root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        content = "".join(json.dumps(r, sort_keys=True) + "\n"
                          for r in rows)
        path.write_text(content, encoding="utf-8")
        manifest["data_files"].append({
            "path": rel, "role": role, "source_id": DBIP_SOURCE_ID,
            "record_count": len(rows),
            "size_bytes": len(content.encode("utf-8")),
            "sha256": hashlib.sha256(
                content.encode("utf-8")).hexdigest(),
        })
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n",
                             encoding="utf-8")
    licenses = snapshot_root / "licenses"
    licenses.mkdir(parents=True, exist_ok=True)
    (licenses / "dbip-CC-BY-4.0-LICENSE").write_text(
        "CC BY 4.0 fixture\n")
    return manifest_path


class DbipGeoipCountryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.snapshot = self.root / "snapshot"
        self.manifest = build_snapshot(self.snapshot)
        add_china_source(self.snapshot, self.manifest)
        add_dbip_source(self.snapshot, self.manifest)
        add_licenses(self.snapshot)

    def test_internal_render_and_reconcile(self):
        ir = load_snapshot_ir(self.manifest)
        self.assertEqual(
            ir["grouped"][("geoip-country/CN", "ip_cidr4")],
            {"203.0.113.0/24"})
        self.assertEqual(
            ir["grouped"][("geoip-country/CN", "ip_cidr6")],
            {"2001:db8:1::/48"})
        # rir-country stays registration-only and unmixed.
        self.assertEqual(
            ir["grouped"][("rir-country/US", "ip_cidr4")],
            {"192.0.2.0/24"})
        out = self.root / "out"
        build_clients(self.manifest, out,
                      CLIENTS)
        internal = out / "internal"
        result = reconcile(self.manifest, internal)
        self.assertEqual(result["geoip_country"]["values"],
                         len(DBIP_RECORDS))
        self.assertEqual(result["geoip_country"]["license"],
                         "CC-BY-4.0")
        classical = (internal / "mihomo/geoip-country/CN.yaml"
                     ).read_text()
        self.assertIn("IP-CIDR,203.0.113.0/24,no-resolve", classical)
        self.assertIn(DBIP_ATTRIBUTION, classical)
        fragment = json.loads(
            (internal / "v2ray/geoip-country/CN.json").read_text())
        self.assertEqual(sorted(fragment["ip"]),
                         ["2001:db8:1::/48", "203.0.113.0/24"])
        # geoip.dat (task 5): exactly the three dat clients,
        # DB-IP geoip-country categories only.
        self.assertEqual(
            sorted(p.relative_to(internal).as_posix()
                   for p in internal.rglob("geoip.dat")),
            ["mihomo/geoip.dat", "v2ray/geoip.dat",
             "xray/geoip.dat"])

    def test_dist_build_and_dbip_gate(self):
        out = self.root / "out"
        build_clients(self.manifest, out, CLIENTS)
        dist = self.root / "dist-tree"
        summary = build_dist.build(
            out / "internal", self.manifest, self.snapshot, dist,
            rules_commit="d" * 40, updated="2027-01-02", tag=None)
        self.assertEqual(summary["geoip_country"]["rule_count"],
                         len(DBIP_RECORDS))
        self.assertEqual(summary["geoip_country"]["cn_rule_count"], 2)
        self.assertEqual(summary["geoip_country"]["attribution"],
                         DBIP_ATTRIBUTION)
        for rel in ("mihomo/geoip-country/classical/cn.yaml",
                    "mihomo/geoip-country/ipcidr/cn.yaml",
                    "sing-box/geoip-country/source/cn.json",
                    "egern/geoip-country/ip-cidr-set/cn.yaml",
                    "egern/geoip-country/ip-cidr6-set/cn.yaml",
                    "surge/geoip-country/rule-set/cn.list",
                    "loon/geoip-country/cn.list",
                    "quantumultx/geoip-country/cn.list",
                    "shadowrocket/geoip-country/cn.list",
                    "v2ray/geoip-country/cn.json",
                    "xray/geoip-country/cn.json",
                    "catalog/geoip-country.json",
                    "licenses/dbip-CC-BY-4.0-LICENSE",
                    "attribution.json"):
            self.assertTrue((dist / rel).is_file(), rel)
        catalog = json.loads(
            (dist / "catalog/geoip-country.json").read_text())
        by_label = {e["label"]: e for e in catalog["entries"]}
        self.assertEqual(by_label["cn"]["rule_count"], 2)
        self.assertEqual(by_label["cn"]["license"], "CC-BY-4.0")
        self.assertEqual(by_label["cn"]["attribution"],
                         DBIP_ATTRIBUTION)
        self.assertIn("zz", by_label)
        header = (dist / "mihomo/geoip-country/classical/cn.yaml"
                  ).read_text().splitlines()[:8]
        self.assertTrue(any(DBIP_ATTRIBUTION in line
                            for line in header))
        self.assertTrue(any("CC BY 4.0" in line for line in header))
        manifest = json.loads((dist / "manifest.json").read_text())
        upstream = manifest["upstream"][DBIP_SOURCE_ID]
        self.assertEqual(upstream["license"], "CC-BY-4.0")
        self.assertEqual(upstream["release"], "2027-01")
        self.assertEqual(upstream["attribution_text"],
                         DBIP_ATTRIBUTION)
        self.assertIn("CC-BY-4.0", manifest["public_export_scope"])
        for rel in ("ATTRIBUTION.md", "README.md",
                    "mihomo/README.md", "v2ray/README.md"):
            self.assertIn(DBIP_ATTRIBUTION,
                          (dist / rel).read_text(), rel)
        # DB-IP专项 gate checks pass (full gate needs the real
        # geolocation-!cn alias set, absent from this fixture).
        records, _ = build_dist.plan_records(
            build_dist.load_product_manifests(
                out / "internal",
                json.loads(self.manifest.read_text())["build_id"]))
        files = sorted(p.relative_to(dist).as_posix()
                       for p in dist.rglob("*") if p.is_file())
        checks = build_dist.dbip_gate_checks(
            records, files, manifest, dist, True)
        self.assertTrue(all(ok for ok, _ in checks), checks)

    def test_dist_without_dbip_source_still_builds(self):
        snapshot = self.root / "snapshot-old"
        manifest = build_snapshot(snapshot)
        add_licenses(snapshot, china=False)
        out = self.root / "out-old"
        build_clients(manifest, out, CLIENTS)
        dist = self.root / "dist-old"
        summary = build_dist.build(
            out / "internal", manifest, snapshot, dist,
            rules_commit="d" * 40, updated="2027-01-02", tag=None)
        self.assertIsNone(summary["geoip_country"])
        self.assertFalse(any(
            "geoip-country" in p.relative_to(dist).as_posix()
            and p.name != "geoip-country.json"
            for p in dist.rglob("*") if p.is_file()))
        checks = build_dist.dbip_gate_checks(
            [], sorted(p.relative_to(dist).as_posix()
                       for p in dist.rglob("*") if p.is_file()),
            {}, dist, False)
        self.assertTrue(all(ok for ok, _ in checks), checks)
        orphan = build_dist.dbip_gate_checks(
            [], ["mihomo/geoip-country/classical/cn.yaml"],
            {}, dist, False)
        self.assertFalse(all(ok for ok, _ in orphan), orphan)


class DbipNegativeTest(unittest.TestCase):
    def test_record_gate_both_directions(self):
        record = DBIP_RECORDS[0]
        require_internal_record(record, source_id=DBIP_SOURCE_ID)
        with self.assertRaises(ValueError):  # ipverse claiming geo
            require_internal_record(
                record, source_id="geoip.ipverse.country-ip-blocks")
        with self.assertRaises(ValueError):  # DB-IP claiming rir
            require_internal_record(
                geoip_record("ip-prefix", "rir-delegated-country",
                             "dbip-file-1", prefix="203.0.113.0/24",
                             address_family=4, country_code="CN"),
                source_id=DBIP_SOURCE_ID)

    def test_missing_attribution_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            snapshot = root / "snapshot"
            manifest = build_snapshot(snapshot)
            add_dbip_source(snapshot, manifest, attribution="DB-IP")
            with self.assertRaises(ValueError):
                load_snapshot_ir(manifest)


if __name__ == "__main__":
    unittest.main()
