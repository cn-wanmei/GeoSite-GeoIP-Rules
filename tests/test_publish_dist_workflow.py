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
            'SOURCE_COMMIT: "5d3643bc28021cb61406f6f9ba4d239c7c8c44db"',
            WF)
        self.assertIn(
            'DATABASE_COMMIT: "fc09f6a1405b58b720d38de17da6ac917dcc11dc"',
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

    def test_quantumultx_and_shadowrocket_rendered(self):
        # 2027-01-02: QX official-sample verified + user
        # real-device check passed (quantumultx/); Shadowrocket
        # user real-device format sample (shadowrocket/). Both
        # render for the next unified dist publish.
        self.assertIn("--client quantumult-x", WF)
        self.assertIn("--client shadowrocket", WF)
        self.assertIn("Render 9 clients", WF)

    def test_china_list_hard_asserts(self):
        # Relative thresholds, not hard-coded counts (Claude review
        # 2027-01-02): upstream growth must not break weekly publish.
        self.assertIn(">= (1, 4, 0)", WF)
        self.assertIn('50000 <= china["canonical_records"]', WF)
        self.assertIn('10 <= google_cn["canonical_records"]', WF)
        self.assertIn('10 <= apple_cn["canonical_records"]', WF)
        self.assertNotIn('== 107645', WF)
        self.assertIn(
            "sources/geosite/felixonmars/dnsmasq-china-list", WF)

    def test_dbip_geoip_country_hard_asserts(self):
        # Task 4: DB-IP geoip-country can never silently drop out
        # of a publish, and its CC BY 4.0 attribution is asserted.
        self.assertIn('500000 <= dbip["canonical_records"]', WF)
        self.assertIn('5000 <= dbip["cn_cidrs"]', WF)
        self.assertNotIn('== 1318583', WF)
        self.assertIn(
            "sources/geoip/dbip/country-lite/2027-01", WF)
        self.assertIn('"geoip.dbip.lite": "CC-BY-4.0"', WF)
        self.assertIn(
            "IP Geolocation by DB-IP — https://db-ip.com", WF)

    def test_loyalsoldier_geoip_service_hard_asserts(self):
        # GEOIP service sets can never silently drop out of a
        # publish, and CC-BY-SA/GPL + MaxMind attribution is
        # asserted with relative thresholds only.
        self.assertIn('1000 <= loyal["canonical_records"]', WF)
        self.assertIn('1000 <= loyal["google_records"]', WF)
        self.assertNotIn('== 6887', WF)
        self.assertIn(
            "sources/geoip/loyalsoldier/service/202612310016", WF)
        self.assertIn('"geoip.loyalsoldier.geoip":', WF)
        self.assertIn("CC-BY-SA-4.0 AND GPL-3.0-only", WF)
        self.assertIn("GeoLite2 data created by MaxMind", WF)


if __name__ == "__main__":
    unittest.main()


class PublishHardeningTest(unittest.TestCase):
    """Claude review 2027-01-02 P1/P2 workflow hardening."""

    def test_permission_split(self):
        self.assertIn("permissions:\n  contents: read", WF)
        build = WF.split("\n  build:\n", 1)[1].split("\n  publish:\n", 1)[0]
        self.assertIn("contents: read", build)
        self.assertNotIn("contents: write", build)
        publish = WF.split("\n  publish:\n", 1)[1]
        self.assertIn("contents: write", publish)

    def test_atomic_push_and_release_only(self):
        self.assertIn("git push --atomic", WF)
        self.assertIn("--force-with-lease", WF)
        self.assertNotIn("git push --force origin HEAD:refs/heads/dist", WF)
        self.assertIn("release-only", WF)
        self.assertIn("geosite.dat.sha256sum", WF)

    def test_freeze_and_previous_compare(self):
        self.assertIn("dist-freeze.json", WF)
        self.assertIn("compare_dist.py", WF)
        self.assertIn("allow_path_deletions", WF)
        freeze = (ROOT / ".github/dist-freeze.json").read_text()
        self.assertIn('"frozen": false', freeze)

    def test_ipverse_sha256_and_tracked_unchanged(self):
        for digest in (
                "8fdf7843ce13d00a1ca7a860496e2efd299f6f925e578ef5665a2941c930e9ad",
                "ec2af0f2b53e542ca73727b40e4ed488d90adac50e863506230be61715f18b70",
                "acd0f52ad98f4aa2c5e1e8e8a4457953c3c241dae2b8a6050035899c5c01ada6",
                "ee3182c0aa374e75fb16fafe946cd7831738ac5fbcd92df92192bae645e9c39e"):
            self.assertIn(digest, WF)
        self.assertIn("sha256sum -c -", WF)
        self.assertIn("status --porcelain --untracked-files=no", WF)

    def test_geoip_dat_real_parse_and_release_assets(self):
        # Task 5: full-size dat real-parse before publish, pinned
        # V2Ray/Xray cores, geoip.dat Release assets x3.
        self.assertIn("check_dat_real_parse.py", WF)
        self.assertIn('V2RAY_VERSION: "v5.57.2"', WF)
        self.assertIn('XRAY_VERSION: "v26.12.31"', WF)
        self.assertIn(
            "b53cf6eb5d8f8876a66e5ffd3d42f156ff75ccd896dcf9d8040194e425dccbe6",
            WF)
        self.assertIn(
            "0bbcb82064445b3bac014f36769a5edb0450572648663980b37348c4ecd2b6dd",
            WF)
        for asset in ("mihomo-geoip.dat", "v2ray-geoip.dat",
                      "xray-geoip.dat", "geoip.dat.sha256sum"):
            self.assertIn(asset, WF)
        self.assertNotIn("no geoip.dat", WF)

    def test_rollback_and_upstream_workflows(self):
        rollback = (ROOT / ".github/workflows/rollback-dist.yml").read_text()
        self.assertIn("force-with-lease", rollback)
        self.assertIn("dist-freeze.json", rollback)
        self.assertIn("group: publish-dist", rollback)
        upstream = (ROOT / ".github/workflows/check-upstream.yml").read_text()
        self.assertIn("automation/upstream-pin-upgrade", upstream)
        self.assertIn("gh pr create", upstream)
        self.assertIn("schedule:", upstream)
