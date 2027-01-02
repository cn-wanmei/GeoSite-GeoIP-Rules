"""Guard: publish-dist pins + ipverse Release-assets step.

Regression: 2027-01-02 first china-list dispatch failed because
ipverse data lives in Source Release r2 assets (storage policy),
not Git; publish-dist must mirror Database snapshot CI.
"""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
WF = (ROOT / ".github/workflows/publish-dist.yml").read_text(
    encoding="utf-8")


class PublishDistWorkflowTest(unittest.TestCase):
    def test_pins(self):
        self.assertIn(
            'SOURCE_COMMIT: "4fb47f3f393bc2fccea5e230401e6191475eb4a8"',
            WF)
        self.assertIn(
            'DATABASE_COMMIT: "686be673e11269c39a18840f36fda5664deb2436"',
            WF)

    def test_ipverse_release_assets_step(self):
        self.assertIn("Download pinned ipverse Release assets (r2)", WF)
        for spec in (
                "as-ip-blocks 40ffa5748c259b53601693136b2c0c2edeab875e",
                "as-metadata 9559136c58f952ffdb49409b60df0b61d646746a",
                "country-ip-blocks fb7e0ec0b31775074eb1c5c6e663561a657ce99c",
                "geo-ip-blocks 30183ebfa7696511c2cb0f0516def6d171176695"):
            self.assertIn(spec, WF)
        self.assertIn("geoip-ipverse-$1-$2-r2", WF)
        # ipverse Git tree is not sparse-checked-out (Release only)
        self.assertNotIn("            sources/geoip/ipverse\n", WF)

    def test_quantumultx_rendered_shadowrocket_not(self):
        # 2027-01-02: QX official-sample verified, dist dir
        # quantumultx/; Shadowrocket research, never rendered
        # for dist.
        self.assertIn("--client quantumult-x", WF)
        self.assertIn("Render 8 clients", WF)
        self.assertNotIn("--client shadowrocket", WF)

    def test_china_list_hard_asserts(self):
        self.assertIn('manifest["schema_version"] == "1.3.0"', WF)
        self.assertIn('china["canonical_records"] == 107645', WF)
        self.assertIn('google_cn["canonical_records"] == 112', WF)
        self.assertIn('apple_cn["canonical_records"] == 165', WF)
        self.assertIn(
            "sources/geosite/felixonmars/dnsmasq-china-list", WF)

    def test_dbip_geoip_country_hard_asserts(self):
        # Task 4: DB-IP geoip-country can never silently drop out
        # of a publish, and its CC BY 4.0 attribution is asserted.
        self.assertIn('dbip["canonical_records"] == 1318583', WF)
        self.assertIn('dbip["cn_cidrs"] == 15353', WF)
        self.assertIn(
            "sources/geoip/dbip/country-lite/2027-01", WF)
        self.assertIn('"geoip.dbip.lite": "CC-BY-4.0"', WF)
        self.assertIn(
            "IP Geolocation by DB-IP — https://db-ip.com", WF)


if __name__ == "__main__":
    unittest.main()
