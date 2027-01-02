import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
from build_internal_clients import (  # noqa: E402
    build_clients, render_list_client, validate_list_value)
from geosite_dat import decode_geosite_dat  # noqa: E402
from internal_snapshot import CAPABILITY_MATRIX  # noqa: E402
from reconcile_internal_products import reconcile  # noqa: E402
from test_build_egern_from_snapshot import (  # noqa: E402
    build_snapshot, default_files, geosite_record)
from test_stage3_internal_clients import stage3_files  # noqa: E402

STAGE4_CLIENTS = ["surge", "shadowrocket", "quantumult-x", "loon",
                  "v2ray", "xray"]


class Stage4ClientsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.manifest = build_snapshot(self.root / "snapshot", stage3_files())
        self.out = self.root / "out"
        build_clients(self.manifest, self.out, STAGE4_CLIENTS)
        self.internal = self.out / "internal"

    def unsupported(self, client):
        return json.loads(
            (self.internal / client / "unsupported-report.json").read_text())

    def assert_accounting(self, client):
        acc = self.unsupported(client)["accounting"]
        self.assertEqual(
            acc["input_records"],
            acc["rendered_records"] + acc["unsupported_records"]
            + acc["excluded_records"], client)
        return acc

    def test_list_clients_research_and_regex_unsupported(self):
        for client in ("surge", "loon"):
            text = (self.internal / client
                    / "geosite/google.list").read_text()
            self.assertIn("# INTERNAL ONLY", text)
            self.assertIn("DOMAIN,www.google.com", text)
            self.assertIn("DOMAIN-SUFFIX,google.com", text)
            self.assertIn("DOMAIN-KEYWORD,tube", text)
            self.assertNotIn("DOMAIN-REGEX", text)
            country = (self.internal / client
                       / "rir-country/US.list").read_text()
            self.assertIn("IP-CIDR,192.0.2.0/24,no-resolve", country)
            asn = (self.internal / client
                   / "asn-registration.list").read_text()
            self.assertIn("IP-ASN,13335", asn)
            self.assertEqual(CAPABILITY_MATRIX[client]["domain"],
                             "research-native")
            self.assertEqual(CAPABILITY_MATRIX[client]["domain_regex"],
                             "unsupported-report")
            report = self.unsupported(client)
            regex = [e for e in report["entries"]
                     if e["matcher"] == "domain_regex"
                     and not e.get("derived_scope")]
            self.assertEqual(sum(e["record_count"] for e in regex), 1)
            self.assertIn("no domain-regex", regex[0]["reason"])
            self.assert_accounting(client)

    def test_shadowrocket_real_device_sample_forms(self):
        # User real-device format sample 2027-01-02: DOMAIN /
        # DOMAIN-SUFFIX / DOMAIN-KEYWORD / IP-ASN,20473,no-resolve
        # / IP-CIDR,<cidr>,no-resolve, no policy field. IP-CIDR6
        # same shape (community convention, no official docs).
        google = (self.internal / "shadowrocket"
                  / "geosite/google.list").read_text()
        self.assertIn("DOMAIN,www.google.com", google)
        self.assertIn("DOMAIN-SUFFIX,google.com", google)
        self.assertIn("DOMAIN-KEYWORD,tube", google)
        self.assertNotIn("DOMAIN-REGEX", google)
        asn = (self.internal / "shadowrocket"
               / "asn-registration.list").read_text()
        self.assertIn("IP-ASN,13335,no-resolve", asn)
        country = (self.internal / "shadowrocket"
                   / "rir-country/US.list").read_text()
        self.assertIn("IP-CIDR,192.0.2.0/24,no-resolve", country)
        text = (self.internal / "shadowrocket"
                / "network-registration-country/US.list").read_text()
        self.assertIn("IP-CIDR6,2001:db8::/32,no-resolve", text)
        # No policy suffix anywhere in SR rule lines.
        for path in (self.internal / "shadowrocket").rglob("*.list"):
            for line in path.read_text().splitlines():
                if not line or line.startswith("#"):
                    continue
                parts = line.split(",")
                if parts[0] in ("IP-CIDR", "IP-CIDR6", "IP-ASN"):
                    self.assertEqual(parts[2:], ["no-resolve"],
                                     (path, line))
                else:
                    self.assertEqual(len(parts), 2, (path, line))
        self.assertEqual(
            CAPABILITY_MATRIX["shadowrocket"]["asn"],
            "research-native")
        self.assertEqual(
            CAPABILITY_MATRIX["shadowrocket"]["domain_regex"],
            "unsupported-report")
        report = self.unsupported("shadowrocket")
        self.assertFalse([e for e in report["entries"]
                          if e["matcher"] == "asn"])
        regex = [e for e in report["entries"]
                 if e["matcher"] == "domain_regex"]
        self.assertEqual(sum(e["record_count"] for e in regex), 1)
        self.assertIn("real-device", regex[0]["reason"])
        self.assert_accounting("shadowrocket")

    def test_quantumult_x_official_sample_forms(self):
        text = (self.internal / "quantumult-x"
                / "geosite/google.list").read_text()
        self.assertIn("host, www.google.com, proxy", text)
        self.assertIn("host-suffix, google.com, proxy", text)
        self.assertIn("host-keyword, tube, proxy", text)
        self.assertNotIn("regex", text.lower())
        country = (self.internal / "quantumult-x"
                   / "network-registration-country/US.list").read_text()
        self.assertIn("ip6-cidr, 2001:db8::/32, proxy", country)
        self.assertNotIn("no-resolve", country)
        asn = (self.internal / "quantumult-x"
               / "asn-registration.list").read_text()
        self.assertIn("ip-asn, 13335, proxy", asn)
        self.assert_accounting("quantumult-x")

    def test_v2ray_xray_fragments_and_dat(self):
        for client in ("v2ray", "xray"):
            fragment = json.loads((self.internal / client
                                   / "geosite/google.json").read_text())
            self.assertEqual(set(fragment), {"domain"})
            self.assertIn("full:www.google.com", fragment["domain"])
            self.assertIn("domain:google.com", fragment["domain"])
            self.assertIn("keyword:tube", fragment["domain"])
            self.assertIn(r"regexp:^a{1,3}\.google\.com$",
                          fragment["domain"])
            country = json.loads((self.internal / client
                                  / "rir-country/US.json").read_text())
            self.assertEqual(country, {"ip": ["192.0.2.0/24"]})
            self.assertFalse((self.internal / client
                              / "asn-registration.json").exists())
            entries = decode_geosite_dat(
                (self.internal / client / "geosite.dat").read_bytes())
            self.assertIn(("domain_suffix", "google.com", ()),
                          entries["google"])
            self.assertIn(("domain_suffix", "github.cn", ("cn",)),
                          entries["github"])
            for path in (self.internal / client).rglob("*"):
                self.assertNotIn("geoip", path.name.lower())
            report = self.unsupported(client)
            asn = [e for e in report["entries"] if e["matcher"] == "asn"]
            self.assertEqual(sum(e["record_count"] for e in asn), 2)
            self.assert_accounting(client)
        # Deterministic dat is byte-identical across both cores.
        self.assertEqual(
            (self.internal / "v2ray/geosite.dat").read_bytes(),
            (self.internal / "xray/geosite.dat").read_bytes())

    def test_reconcile_all_stage4_clients(self):
        result = reconcile(self.manifest, self.internal,
                           snapshot_root=self.root / "snapshot")
        for client in STAGE4_CLIENTS:
            self.assertIn(client, result)
            self.assertGreater(result[client]["values_checked"], 0)

    def test_surge_domain_set_derived(self):
        # Bare line = exact domain, leading-dot = suffix (official
        # manual 2027-01-02); keyword/regex/IP/ASN never enter the
        # derived set and are counted, not silently dropped.
        path = (self.internal / "surge"
                / "surge-domain-set/geosite/google.txt")
        lines = [line for line in path.read_text().splitlines()
                 if line and not line.startswith("#")]
        self.assertIn("www.google.com", lines)
        self.assertIn(".google.com", lines)
        self.assertNotIn("tube", lines)
        self.assertFalse(any("," in line for line in lines))
        # Path strictly separate from the RULE-SET main product.
        self.assertTrue((self.internal / "surge"
                         / "geosite/google.list").is_file())
        product = json.loads((self.internal / "surge"
                              / "product-manifest.json").read_text())
        meta = {f["path"]: f for f in product["files"]}
        derived = meta["surge-domain-set/geosite/google.txt"]
        self.assertEqual(derived["format"], "surge-domain-set-research")
        self.assertTrue(derived["lossy_derived"])
        self.assertEqual(derived["matcher_composition"]["domain_keyword"],
                         1)
        self.assertEqual(derived["matcher_composition"]["domain_regex"],
                         1)
        self.assertGreaterEqual(derived["lossy_missing_values"], 2)
        self.assertEqual(
            product["derived_capability_matrices"]["surge-domain-set"]
            ["domain"], "research-native")
        self.assertEqual(
            CAPABILITY_MATRIX["surge-domain-set"]["domain_keyword"],
            "derived-lossy")
        self.assertEqual(
            CAPABILITY_MATRIX["surge-domain-set"]["asn"], "derived-lossy")
        # Derived-lossy entries registered with derived_scope; main
        # accounting unchanged (regex still unsupported-report once).
        report = self.unsupported("surge")
        lossy = [e for e in report["entries"]
                 if e.get("derived_scope") == "surge-domain-set"]
        self.assertTrue(lossy)
        self.assertTrue(all(e["capability_status"] == "derived-lossy"
                            for e in lossy))
        self.assertTrue(any("DOMAIN-SET" in e["reason"] for e in lossy))
        acc = self.assert_accounting("surge")
        self.assertEqual(acc["unsupported_records"], 1)  # domain_regex
        # extended-matching / FINAL / pre-matching never generated.
        for entry in product["files"]:
            if entry["path"].endswith((".list", ".txt")):
                text = (self.internal / "surge"
                        / entry["path"]).read_text()
                self.assertNotIn("extended-matching", text)
                self.assertNotIn("pre-matching", text)
                self.assertNotIn("\nFINAL", text)

    def test_list_value_validation_fail_closed(self):
        # Surge skips invalid lines with a warning; the renderer must
        # fail the build instead of relying on that.
        for matcher, value in (
                ("domain", ".google.com"), ("domain", "google.com."),
                ("domain_suffix", ".google.com"),
                ("domain", "www google.com"),
                ("domain_keyword", "a,b"), ("domain_keyword", "a b"),
                ("domain", ""), ("ip_cidr4", "192.0.2.1/24"),
                ("ip_cidr4", "2001:db8::/32"),
                ("ip_cidr6", "192.0.2.0/24"), ("asn", "AS13335"),
                ("asn", "013335"), ("asn", "-1")):
            with self.assertRaises(ValueError, msg=f"{matcher} {value}"):
                validate_list_value(matcher, value)
        for matcher, value in (
                ("domain", "www.google.com"),
                ("domain_suffix", "google.com"),
                ("domain_keyword", "tube"),
                ("ip_cidr4", "192.0.2.0/24"),
                ("ip_cidr6", "2001:db8::/32"), ("asn", "13335")):
            validate_list_value(matcher, value)  # must not raise
        # A poisoned IR fails rendering, not silently skipped.
        ir = {"manifest": {"build_id": "x", "sources": []},
              "grouped": {("geosite/bad", "domain"): {".evil.example"}}}
        with self.assertRaises(ValueError):
            render_list_client(ir, "surge")

    def test_reconcile_checks_surge_domain_set(self):
        result = reconcile(self.manifest, self.internal,
                           snapshot_root=self.root / "snapshot")
        self.assertGreater(result["surge"]["derived_values_checked"], 0)

    def test_no_geoip_naming_anywhere(self):
        for client in STAGE4_CLIENTS:
            product = json.loads((self.internal / client
                                  / "product-manifest.json").read_text())
            self.assertFalse(product["public_export"])
            for entry in product["files"]:
                self.assertNotIn("geoip", entry["path"].lower())
            attribution = (self.internal / client
                           / "attribution.json").read_text()
            self.assertNotIn("sing", attribution.lower())


if __name__ == "__main__":
    unittest.main()
