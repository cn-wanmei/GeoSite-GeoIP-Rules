"""Task 5 geoip.dat tests (DB-IP geoip-country only, CC BY 4.0).

geoip.dat ships beside geosite.dat for mihomo/v2ray/xray and must
contain exactly the canonical DB-IP geoip-country categories:
no rir-country registration, no geoip-service, no private/lan.
Decoded full-category equality is the reconciliation; mutations
of the final dist tree must be intercepted by the canonical gate,
and the previous-dist comparison must accept the six added paths
while rejecting a partial trio.
"""
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
import build_dist  # noqa: E402
from build_internal_clients import build_clients  # noqa: E402
from compare_dist import GEOIP_DAT_PATHS, compare  # noqa: E402
from dist_canonical_gate import canonical_gate_checks  # noqa: E402
from geoip_dat import (  # noqa: E402
    compile_geoip_dat, decode_geoip_dat, geoip_entries)
from internal_snapshot import DBIP_ATTRIBUTION  # noqa: E402
from test_build_egern_from_snapshot import build_snapshot  # noqa: E402
from test_china_list import add_china_source, add_licenses  # noqa: E402
from test_dbip_geoip_country import DBIP_RECORDS, add_dbip_source  # noqa: E402
from test_loyalsoldier_geoip_service import add_loyal_source  # noqa: E402

CLIENTS = ["mihomo", "sing-box", "egern", "surge", "loon",
           "quantumult-x", "v2ray", "xray"]
EXPECTED = {
    "cn": {("ip_cidr4", "203.0.113.0/24"),
           ("ip_cidr6", "2001:db8:1::/48")},
    "us": {("ip_cidr4", "198.51.100.0/24")},
    "zz": {("ip_cidr4", "192.0.2.0/24")},
}


def ir_of(grouped):
    return {"grouped": grouped}


class GeoipDatCodecTest(unittest.TestCase):
    def test_roundtrip_edges_and_determinism(self):
        grouped = {
            ("geoip-country/CN", "ip_cidr4"):
                {"203.0.113.0/24", "0.0.0.0/0", "192.0.2.1/32"},
            ("geoip-country/CN", "ip_cidr6"):
                {"2001:db8::/32", "::/0", "2001:db8::1/128"},
            ("geoip-country/ZZ", "ip_cidr4"): {"198.51.100.0/24"},
            # Registration/service data in the same IR is ignored
            # by construction, never written into the dat.
            ("rir-country/CN", "ip_cidr4"): {"10.0.0.0/8"},
            ("geoip-service/google", "ip_cidr4"): {"8.8.8.0/24"},
        }
        dat = compile_geoip_dat(ir_of(grouped))
        self.assertEqual(dat, compile_geoip_dat(ir_of(grouped)))
        decoded = decode_geoip_dat(dat)
        self.assertEqual(decoded["cn"], {
            ("ip_cidr4", "203.0.113.0/24"), ("ip_cidr4", "0.0.0.0/0"),
            ("ip_cidr4", "192.0.2.1/32"),
            ("ip_cidr6", "2001:db8::/32"), ("ip_cidr6", "::/0"),
            ("ip_cidr6", "2001:db8::1/128")})
        self.assertEqual(set(decoded), {"cn", "zz"})
        self.assertNotIn(b"PRIVATE", dat)
        self.assertNotIn(b"GOOGLE", dat)

    def test_empty_ir_empty_dat(self):
        self.assertEqual(compile_geoip_dat(ir_of({})), b"")
        self.assertEqual(geoip_entries(ir_of({})), {})
        self.assertEqual(decode_geoip_dat(b""), {})

    def test_encoder_fail_closed(self):
        for grouped in (
                {("geoip-country/cn", "ip_cidr4"): {"10.0.0.0/8"}},
                {("geoip-country/CN", "asn"): {"64500"}},
                {("geoip-country/CN", "ip_cidr4"): {"10.0.0.1/8"}},
                {("geoip-country/CN", "ip_cidr6"): {"10.0.0.0/8"}},
                {("geoip-country/CN", "ip_cidr4"):
                 {"010.0.0.0/8"}}):
            with self.assertRaises(ValueError, msg=str(grouped)):
                compile_geoip_dat(ir_of(grouped))

    def test_decoder_strict(self):
        dat = compile_geoip_dat(ir_of({
            ("geoip-country/CN", "ip_cidr4"): {"203.0.113.0/24"}}))
        with self.assertRaises(ValueError):  # duplicate category
            decode_geoip_dat(dat + dat)
        with self.assertRaises(ValueError):  # truncated
            decode_geoip_dat(dat[:-1])
        with self.assertRaises(ValueError):  # foreign field
            decode_geoip_dat(dat + b"\x10\x01")


class GeoipDatDistTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        cls.snapshot = root / "snapshot"
        cls.manifest = build_snapshot(cls.snapshot)
        add_china_source(cls.snapshot, cls.manifest)
        add_dbip_source(cls.snapshot, cls.manifest)
        add_loyal_source(cls.snapshot, cls.manifest)
        add_licenses(cls.snapshot)
        out = root / "out"
        build_clients(cls.manifest, out, CLIENTS + ["shadowrocket"])
        cls.internal = out / "internal"
        cls.dist = root / "dist-tree"
        cls.summary = build_dist.build(
            cls.internal, cls.manifest, cls.snapshot, cls.dist,
            rules_commit="d" * 40, updated="2027-01-02", tag=None)
        build_id = json.loads(cls.manifest.read_text())["build_id"]
        cls.records, _ = build_dist.plan_records(
            build_dist.load_product_manifests(cls.internal, build_id))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def checks(self, dist):
        files = sorted(p.relative_to(dist).as_posix()
                       for p in dist.rglob("*") if p.is_file())
        return canonical_gate_checks(self.manifest, dist,
                                     self.records, files,
                                     build_dist.stem)

    def test_internal_and_dist_trio(self):
        for base in (self.internal, self.dist):
            dats = {c: (base / c / "geoip.dat").read_bytes()
                    for c in ("mihomo", "v2ray", "xray")}
            self.assertEqual(len(set(dats.values())), 1)
            self.assertEqual(decode_geoip_dat(dats["mihomo"]),
                             EXPECTED)
            for client, raw in dats.items():
                sidecar = (base / client
                           / "geoip.dat.sha256sum").read_text()
                self.assertEqual(
                    sidecar,
                    f"{hashlib.sha256(raw).hexdigest()}  geoip.dat\n")
            others = [p for p in base.rglob("geoip.dat")
                      if p.parent.name not in
                      ("mihomo", "v2ray", "xray")]
            self.assertEqual(others, [])
        info = self.summary["geoip_country"]["geoip_dat"]
        self.assertEqual(info["categories"], 3)
        self.assertEqual(info["records"], len(DBIP_RECORDS))
        self.assertGreater(info["size_bytes"], 0)
        manifest = json.loads(
            (self.dist / "manifest.json").read_text())
        by_path = {f["path"]: f for f in manifest["files"]}
        for client in ("mihomo", "v2ray", "xray"):
            entry = by_path[f"{client}/geoip.dat"]
            self.assertEqual(entry["values"], len(DBIP_RECORDS))
            self.assertEqual(entry["sha256"], info["sha256"])
            self.assertIn(f"{client}/geoip.dat.sha256sum", by_path)
        catalog = json.loads(
            (self.dist / "catalog/geoip-country.json").read_text())
        self.assertIn("geoip.dat", catalog["note"])
        for entry in catalog["entries"]:
            paths = {p for ps in entry["clients"].values()
                     for p in ps}
            self.assertTrue(
                {f"{c}/geoip.dat"
                 for c in ("mihomo", "v2ray", "xray")} <= paths)
        for rel in ("ATTRIBUTION.md", "README.md",
                    "mihomo/README.md", "v2ray/README.md",
                    "xray/README.md", "mihomo/RULESETS.md",
                    "v2ray/RULESETS.md"):
            text = (self.dist / rel).read_text()
            self.assertIn("geoip.dat", text, rel)
            self.assertIn(DBIP_ATTRIBUTION, text, rel)
        attr = json.loads(
            (self.dist / "attribution.json").read_text())
        self.assertTrue(any(
            "geoip.dat" in str(o.get("applies_to", ""))
            for o in attr["obligations"]))
        results = self.checks(self.dist)
        self.assertTrue(all(ok for ok, _ in results), results)

    def mutated(self, mutate):
        dist = Path(self.tmp.name) / f"mut-{self._testMethodName}"
        if dist.exists():
            shutil.rmtree(dist)
        shutil.copytree(self.dist, dist)
        mutate(dist)
        results = self.checks(dist)
        self.assertFalse(all(ok for ok, _ in results),
                         f"mutation not intercepted: {results}")
        return [msg for ok, msg in results if not ok]

    def test_mutation_geoip_dat_cidr_changed(self):
        def mutate(dist):
            path = dist / "xray/geoip.dat"
            raw = bytearray(path.read_bytes())
            # Flip a byte inside the CN IPv4 network address.
            idx = raw.index(bytes([203, 0, 113, 0]))
            raw[idx] = 204
            path.write_bytes(bytes(raw))
        fails = self.mutated(mutate)
        self.assertTrue(any("geoip.dat" in f for f in fails), fails)

    def test_mutation_geoip_dat_category_missing(self):
        def mutate(dist):
            # Re-encode without ZZ (renderer-level category drop).
            dat = compile_geoip_dat(ir_of({
                ("geoip-country/CN", "ip_cidr4"):
                    {"203.0.113.0/24"},
                ("geoip-country/CN", "ip_cidr6"):
                    {"2001:db8:1::/48"},
                ("geoip-country/US", "ip_cidr4"):
                    {"198.51.100.0/24"}}))
            for client in ("mihomo", "v2ray", "xray"):
                (dist / client / "geoip.dat").write_bytes(dat)
        fails = self.mutated(mutate)
        self.assertTrue(any("geoip.dat" in f for f in fails), fails)

    def test_mutation_geoip_dat_foreign_category(self):
        def mutate(dist):
            dat = compile_geoip_dat(ir_of({
                ("geoip-country/CN", "ip_cidr4"):
                    {"203.0.113.0/24"},
                ("geoip-country/CN", "ip_cidr6"):
                    {"2001:db8:1::/48"},
                ("geoip-country/US", "ip_cidr4"):
                    {"198.51.100.0/24"},
                ("geoip-country/ZZ", "ip_cidr4"):
                    {"192.0.2.0/24"},
                # Registration CN smuggled in as a second country.
                ("geoip-country/AA", "ip_cidr4"): {"10.0.0.0/8"}}))
            (dist / "mihomo/geoip.dat").write_bytes(dat)
        fails = self.mutated(mutate)
        self.assertTrue(any("geoip.dat" in f for f in fails), fails)


class GeoipDatCompareTest(unittest.TestCase):
    def manifest(self, paths):
        return {"files": [{"path": p} for p in paths],
                "file_count": len(paths),
                "clients": {c: {"rule_files": 10, "values": 1000}
                            for c in ("mihomo", "v2ray", "xray")}}

    def test_added_trio_passes_partial_fails(self):
        previous = self.manifest(["mihomo/geosite.dat"])
        candidate = self.manifest(
            ["mihomo/geosite.dat", *GEOIP_DAT_PATHS])
        self.assertEqual(compare(previous, candidate), [])
        partial = self.manifest(
            ["mihomo/geosite.dat", "mihomo/geoip.dat"])
        failures = compare(previous, partial)
        self.assertTrue(any("geoip.dat trio" in f
                            for f in failures), failures)
        # Once shipped, deleting geoip.dat fails like any path.
        failures = compare(candidate, previous)
        self.assertTrue(any("deleted" in f for f in failures),
                        failures)


if __name__ == "__main__":
    unittest.main()
