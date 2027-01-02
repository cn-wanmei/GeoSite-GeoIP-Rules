"""Claude review 2027-01-02 mutation regression tests (B line P0).

Each mutation is applied to the *final* dist tree (as a renderer-level
bug would produce it, with manifest/sha256sums still self-consistent
in spirit); the canonical gate must intercept every one.  Before this
gate, all eight passed publish checks.
"""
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
from dist_canonical_gate import canonical_gate_checks  # noqa: E402
from test_build_egern_from_snapshot import (  # noqa: E402
    build_snapshot, default_files, geosite_record)
from test_china_list import add_licenses  # noqa: E402

CLIENTS = ["mihomo", "sing-box", "egern", "surge", "loon",
           "quantumult-x", "shadowrocket", "v2ray", "xray"]


class CanonicalGateMutationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        cls.snapshot = root / "snapshot"
        files = default_files()
        files["geosite/v2fly-canonical.jsonl"][2].extend([
            geosite_record("google", "exact.example.com",
                           matcher_type="domain"),
            geosite_record("google", "google.*\\.example",
                           matcher_type="domain_regex"),
            geosite_record("google", "googlekw",
                           matcher_type="domain_keyword"),
        ])
        cls.manifest = build_snapshot(cls.snapshot, files)
        add_licenses(cls.snapshot, china=False)
        out = root / "out"
        build_clients(cls.manifest, out, CLIENTS)
        cls.internal = out / "internal"
        cls.dist = root / "dist-tree"
        build_dist.build(cls.internal, cls.manifest, cls.snapshot,
                         cls.dist, rules_commit="d" * 40,
                         updated="2027-01-02", tag=None)
        build_id = json.loads(cls.manifest.read_text())["build_id"]
        cls.records, _ = build_dist.plan_records(
            build_dist.load_product_manifests(cls.internal, build_id))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def checks(self, dist):
        files = sorted(p.relative_to(dist).as_posix()
                       for p in dist.rglob("*") if p.is_file())
        return canonical_gate_checks(self.manifest, dist, self.records,
                                     files, build_dist.stem)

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

    def test_clean_tree_passes(self):
        results = self.checks(self.dist)
        self.assertTrue(all(ok for ok, _ in results), results)

    def test_build_id_only_in_manifest_and_dat_sidecar(self):
        build_id = json.loads(self.manifest.read_text())["build_id"]
        for path in self.dist.rglob("*"):
            if path.is_file() and path.name != "manifest.json":
                self.assertNotIn(build_id.encode(), path.read_bytes(),
                                 str(path))
        for client in ("mihomo", "v2ray", "xray"):
            sidecar = self.dist / client / "geosite.dat.sha256sum"
            self.assertTrue(sidecar.is_file(), sidecar)
            self.assertIn("  geosite.dat", sidecar.read_text())

    def test_unsupported_report_carries_actual_regex_values(self):
        for client in ("surge", "loon", "quantumultx",
                       "shadowrocket"):
            report = json.loads((self.dist / client
                                 / "meta/unsupported-report.json")
                                .read_text())
            entries = [e for e in report["entries"]
                       if e["matcher"] == "domain_regex"]
            self.assertEqual(len(entries), 1, (client, entries))
            self.assertEqual(entries[0]["namespace"], "geosite/google")
            self.assertEqual(entries[0]["values"],
                             ["google.*\\.example"])
            self.assertEqual(entries[0]["record_count"], 1)

    def test_mutation_loon_drops_rule(self):
        def mutate(dist):
            path = dist / "loon/geosite/google.list"
            path.write_text(path.read_text().replace(
                "DOMAIN-SUFFIX,google.com\n", ""))
        fails = self.mutated(mutate)
        self.assertTrue(any("loon" in f for f in fails), fails)

    def test_mutation_loon_whole_category_missing(self):
        def mutate(dist):
            (dist / "loon/geosite/github.list").unlink()
        fails = self.mutated(mutate)
        self.assertTrue(any("loon" in f for f in fails), fails)

    def test_mutation_sing_box_fake_domain(self):
        def mutate(dist):
            path = dist / "sing-box/geosite/source/google.json"
            doc = json.loads(path.read_text())
            doc["rules"][0]["domain_suffix"].append("evil.example")
            path.write_text(json.dumps(doc, indent=2) + "\n")
        fails = self.mutated(mutate)
        self.assertTrue(any("sing-box" in f for f in fails), fails)

    def test_mutation_surge_foreign_domain(self):
        def mutate(dist):
            path = dist / "surge/geosite/rule-set/google.list"
            path.write_text(path.read_text()
                            + "DOMAIN-SUFFIX,foreign.example\n")
        fails = self.mutated(mutate)
        self.assertTrue(any("surge" in f for f in fails), fails)

    def test_mutation_qx_widening(self):
        def mutate(dist):
            path = dist / "quantumultx/geosite/google.list"
            text = path.read_text()
            self.assertIn("host, exact.example.com, proxy", text)
            path.write_text(text.replace(
                "host, exact.example.com, proxy",
                "host-suffix, exact.example.com, proxy"))
        fails = self.mutated(mutate)
        self.assertTrue(any("quantumult-x" in f for f in fails), fails)

    def test_mutation_loon_ip_widened_to_default_route(self):
        def mutate(dist):
            path = dist / "loon/rir-country/us.list"
            text = path.read_text()
            self.assertIn("192.0.2.0/24", text)
            path.write_text(text.replace("192.0.2.0/24", "0.0.0.0/0"))
        fails = self.mutated(mutate)
        self.assertTrue(any("loon" in f for f in fails), fails)

    def test_mutation_three_clients_missing_github(self):
        def mutate(dist):
            (dist / "mihomo/geosite/classical/github.yaml").unlink()
            (dist / "sing-box/geosite/source/github.json").unlink()
            (dist / "surge/geosite/rule-set/github.list").unlink()
        fails = self.mutated(mutate)
        for client in ("mihomo", "sing-box", "surge"):
            self.assertTrue(any(client in f for f in fails),
                            (client, fails))

    def test_shadowrocket_dist_forms_and_catalog(self):
        # shadowrocket/<namespace>/<category>.list, no policy
        # field, IP-ASN/IP-CIDR/IP-CIDR6 exact no-resolve.
        google = (self.dist / "shadowrocket/geosite/google.list"
                  ).read_text()
        self.assertIn("DOMAIN-SUFFIX,google.com", google)
        self.assertIn("DOMAIN,exact.example.com", google)
        self.assertIn("DOMAIN-KEYWORD,googlekw", google)
        self.assertNotIn("regex", google.lower())
        asn = (self.dist / "shadowrocket/asn/asn-registration.list"
               ).read_text()
        self.assertIn("IP-ASN,13335,no-resolve", asn)
        readme = (self.dist / "shadowrocket/README.md").read_text()
        self.assertIn("RULE-SET,", readme)
        self.assertIn("shadowrocket/geosite/google.list", readme)
        self.assertIn("真机格式样本", readme)
        self.assertIn("IP-CIDR6", readme)
        rulesets = (self.dist / "shadowrocket/RULESETS.md"
                    ).read_text()
        self.assertIn("shadowrocket/geosite/google.list", rulesets)
        catalog = json.loads(
            (self.dist / "catalog/geosite.json").read_text())
        entry = next(e for e in catalog["entries"]
                     if e["label"] == "google")
        self.assertEqual(entry["clients"]["shadowrocket"],
                         ["shadowrocket/geosite/google.list"])
        self.assertEqual(
            entry["client_rule_counts"]["shadowrocket"],
            entry["client_rule_counts"]["loon"])
        manifest = json.loads(
            (self.dist / "manifest.json").read_text())
        self.assertIn("shadowrocket", manifest["clients"])
        self.assertGreater(
            manifest["clients"]["shadowrocket"]["rule_files"], 0)

    def test_mutation_shadowrocket_drops_rule(self):
        def mutate(dist):
            path = dist / "shadowrocket/geosite/google.list"
            path.write_text(path.read_text().replace(
                "DOMAIN-SUFFIX,google.com\n", ""))
        fails = self.mutated(mutate)
        self.assertTrue(any("shadowrocket" in f for f in fails),
                        fails)

    def test_mutation_shadowrocket_whole_category_missing(self):
        def mutate(dist):
            (dist / "shadowrocket/geosite/github.list").unlink()
        fails = self.mutated(mutate)
        self.assertTrue(any("shadowrocket" in f for f in fails),
                        fails)

    def test_mutation_shadowrocket_widening(self):
        def mutate(dist):
            path = dist / "shadowrocket/geosite/google.list"
            text = path.read_text()
            self.assertIn("DOMAIN,exact.example.com", text)
            path.write_text(text.replace(
                "DOMAIN,exact.example.com",
                "DOMAIN-SUFFIX,exact.example.com"))
        fails = self.mutated(mutate)
        self.assertTrue(any("shadowrocket" in f for f in fails),
                        fails)

    def test_mutation_shadowrocket_policy_suffix(self):
        def mutate(dist):
            path = dist / "shadowrocket/geosite/google.list"
            path.write_text(path.read_text().replace(
                "DOMAIN-SUFFIX,google.com",
                "DOMAIN-SUFFIX,google.com,PROXY"))
        fails = self.mutated(mutate)
        self.assertTrue(any("shadowrocket" in f for f in fails),
                        fails)

    def test_mutation_shadowrocket_asn_no_resolve_dropped(self):
        def mutate(dist):
            path = (dist
                    / "shadowrocket/asn/asn-registration.list")
            text = path.read_text()
            self.assertIn("IP-ASN,13335,no-resolve", text)
            path.write_text(text.replace(
                "IP-ASN,13335,no-resolve", "IP-ASN,13335"))
        fails = self.mutated(mutate)
        self.assertTrue(any("shadowrocket" in f for f in fails),
                        fails)

    def test_mutation_shadowrocket_ip_widened(self):
        def mutate(dist):
            path = dist / "shadowrocket/rir-country/us.list"
            text = path.read_text()
            self.assertIn("IP-CIDR,192.0.2.0/24,no-resolve", text)
            path.write_text(text.replace(
                "192.0.2.0/24", "0.0.0.0/0"))
        fails = self.mutated(mutate)
        self.assertTrue(any("shadowrocket" in f for f in fails),
                        fails)

    def test_mutation_dat_domain_changed(self):
        def mutate(dist):
            path = dist / "v2ray/geosite.dat"
            data = path.read_bytes()
            self.assertIn(b"google.com", data)
            path.write_bytes(data.replace(b"google.com", b"google.org"))
        fails = self.mutated(mutate)
        self.assertTrue(any("geosite.dat" in f for f in fails), fails)


if __name__ == "__main__":
    unittest.main()
