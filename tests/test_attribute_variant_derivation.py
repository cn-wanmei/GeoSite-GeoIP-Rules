"""Sing A+C attribute-variant derivation tests (2027-01-02).

User decision A+C: sing-geosite data stays review-isolated (never
read here); the attribute-variant categories it exposed are instead
derived from v2fly MIT canonical rule_attributes:

    label@a   == {rules of label whose attributes contain a}
    label@a+b == {rules of label whose attribute set is exactly {a,b}}
                 (legacy exact-set variant, retained)

Before this, label@a held only exact-{a} rules, so a label whose
a-rules all carry a second attribute had no label@a category at all
(100 such categories / 734 rules on the 2027-01-02 pin) and existing
label@a files silently missed multi-attribute rules (101 categories
/ 2,444 values).  These tests pin the derivation in the IR, in every
client renderer, in the dist tree, and in the canonical gate
(including mutation interception on derived categories).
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
from geosite_dat import decode_geosite_dat  # noqa: E402
from internal_snapshot import collect_ir, verify_accounting, \
    unsupported_entries  # noqa: E402
from test_build_egern_from_snapshot import (  # noqa: E402
    build_snapshot, default_files, geosite_record)
from test_china_list import add_licenses  # noqa: E402

CLIENTS = ["mihomo", "sing-box", "egern", "surge", "loon",
           "quantumult-x", "shadowrocket", "v2ray", "xray"]
V2FLY = "geosite.v2fly.domain-list-community"


def variant_records():
    return [
        # multi-attribute only: no exact {ads}/{telemetry} rules, so
        # acfun@ads / acfun@telemetry exist only via derivation.
        geosite_record("acfun", "ads.example.com",
                       attrs=["ads", "telemetry"]),
        geosite_record("acfun", "track.example.com",
                       attrs=["ads", "telemetry"]),
        geosite_record("acfun", "acfun.example.com"),
        # exact single + multi: google@ads must grow to include the
        # ads+telemetry rule; google@telemetry is derivation-only.
        geosite_record("google", "ad.example.com", attrs=["ads"]),
        geosite_record("google", "both.example.com",
                       attrs=["ads", "telemetry"]),
        # regex with attributes: derived variant carries it, list
        # clients report it unsupported per derived category.
        geosite_record("google", "ads.*\\.example", attrs=["ads"],
                       matcher_type="domain_regex"),
        # !cn attribute naming.
        geosite_record("category-x", "x.example.com", attrs=["!cn"]),
    ]


class CollectIrDerivationTest(unittest.TestCase):
    def test_single_attribute_variants_are_attr_subsets(self):
        ir = collect_ir([(r, V2FLY) for r in variant_records()])
        grouped = ir["grouped"]

        def values(ns):
            return {(m, v) for (n, m), vs in grouped.items()
                    if n == ns for v in vs}

        self.assertEqual(values("geosite/acfun@ads"),
                         {("domain_suffix", "ads.example.com"),
                          ("domain_suffix", "track.example.com")})
        self.assertEqual(values("geosite/acfun@telemetry"),
                         values("geosite/acfun@ads"))
        self.assertEqual(values("geosite/acfun@ads+telemetry"),
                         values("geosite/acfun@ads"))
        self.assertEqual(values("geosite/google@ads"),
                         {("domain_suffix", "ad.example.com"),
                          ("domain_suffix", "both.example.com"),
                          ("domain_regex", "ads.*\\.example")})
        self.assertEqual(values("geosite/google@telemetry"),
                         {("domain_suffix", "both.example.com")})
        self.assertEqual(values("geosite/category-x@!cn"),
                         {("domain_suffix", "x.example.com")})
        # Base label still contains every rule exactly once as a set.
        self.assertEqual(len(values("geosite/acfun")), 3)
        # Accounting unchanged: one primary placement per record.
        entries, unsupported, rendered = unsupported_entries("loon", ir)
        verify_accounting(ir, unsupported, rendered)
        self.assertEqual(ir["total_records"], 7)


class DerivedVariantDistTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        cls.snapshot = root / "snapshot"
        files = default_files()
        files["geosite/v2fly-canonical.jsonl"][2].extend(
            variant_records())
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

    def test_clean_tree_passes_gate_including_derivation_proof(self):
        results = self.checks(self.dist)
        self.assertTrue(all(ok for ok, _ in results), results)
        self.assertTrue(any("derivation proof" in msg
                            for _, msg in results), results)

    def test_derived_categories_rendered_for_every_client(self):
        dist = self.dist
        # mihomo classical + derived domain, sing-box source json
        classical = (dist / "mihomo/geosite/classical/"
                     "acfun-at-ads.yaml").read_text()
        self.assertIn("ads.example.com", classical)
        self.assertIn("track.example.com", classical)
        self.assertTrue((dist / "mihomo/geosite/domain/"
                         "acfun-at-telemetry.yaml").is_file())
        sing = json.loads((dist / "sing-box/geosite/source/"
                           "acfun-at-ads.json").read_text())
        suffixes = sing["rules"][0]["domain_suffix"]
        self.assertEqual(sorted(suffixes),
                         ["ads.example.com", "track.example.com"])
        # egern split sets, surge/loon/qx/shadowrocket lists
        self.assertTrue((dist / "egern/geosite/domain-suffix-set/"
                         "acfun-at-ads.yaml").is_file())
        for rel in ("surge/geosite/rule-set/acfun-at-ads.list",
                    "loon/geosite/acfun-at-ads.list",
                    "quantumultx/geosite/acfun-at-ads.list",
                    "shadowrocket/geosite/acfun-at-ads.list"):
            text = (dist / rel).read_text()
            self.assertIn("ads.example.com", text, rel)
            self.assertIn("track.example.com", text, rel)
        # grown existing variant: google@ads includes multi-attr rule
        google_ads = (dist / "loon/geosite/google-at-ads.list").read_text()
        self.assertIn("both.example.com", google_ads)
        # !cn stem naming
        self.assertTrue((dist / "loon/geosite/"
                         "category-x-at-not-cn.list").is_file())
        # catalog carries derived labels
        catalog = json.loads(
            (dist / "catalog/geosite.json").read_text())
        labels = {e["label"] for e in catalog["entries"]}
        self.assertTrue({"acfun@ads", "acfun@telemetry",
                         "google@telemetry", "category-x@!cn"}
                        <= labels, labels)

    def test_geosite_dat_categories_unchanged_by_derivation(self):
        # dat encodes attributes per rule; derivation adds no dat
        # categories and loses no attribute.
        for client in ("mihomo", "v2ray", "xray"):
            entries = decode_geosite_dat(
                (self.dist / client / "geosite.dat").read_bytes())
            self.assertNotIn("acfun@ads", entries)
            self.assertIn(("domain_suffix", "ads.example.com",
                           ("ads", "telemetry")), entries["acfun"])

    def test_unsupported_regex_reported_per_derived_category(self):
        report = json.loads((self.dist / "loon/meta/"
                             "unsupported-report.json").read_text())
        by_ns = {e["namespace"]: e for e in report["entries"]
                 if e.get("matcher") == "domain_regex"}
        self.assertEqual(by_ns["geosite/google-at-ads"]["values"],
                         ["ads.*\\.example"])
        self.assertEqual(by_ns["geosite/google"]["values"],
                         ["ads.*\\.example"])

    def mutated(self, mutate):
        dist = Path(self.tmp.name) / f"mut-{self._testMethodName}"
        if dist.exists():
            shutil.rmtree(dist)
        shutil.copytree(self.dist, dist)
        mutate(dist)
        results = self.checks(dist)
        self.assertFalse(all(ok for ok, _ in results),
                         f"mutation not intercepted: {results}")

    def test_mutation_derived_category_drops_rule(self):
        def mutate(dist):
            path = dist / "loon/geosite/acfun-at-ads.list"
            path.write_text(path.read_text().replace(
                "DOMAIN-SUFFIX,track.example.com\n", ""))
        self.mutated(mutate)

    def test_mutation_derived_category_foreign_rule(self):
        def mutate(dist):
            path = dist / "surge/geosite/rule-set/acfun-at-telemetry.list"
            path.write_text(path.read_text()
                            + "DOMAIN-SUFFIX,foreign.example\n")
        self.mutated(mutate)

    def test_mutation_derived_category_missing_file(self):
        def mutate(dist):
            (dist / "sing-box/geosite/source/acfun-at-ads.json").unlink()
        self.mutated(mutate)


if __name__ == "__main__":
    unittest.main()
