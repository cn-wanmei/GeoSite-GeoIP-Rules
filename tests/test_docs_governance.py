"""文档治理一致性守卫（2027-01-02）：README 当前状态与实测真值一致。

只断言公开摘要口径（计数/状态/底线），不含任何 mapping 明细。
真值变更时须同步更新 README 当前状态段与本测试。
"""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class DocsGovernanceTest(unittest.TestCase):
    def test_readme_current_status(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("当前状态（2027-01-02，单一事实源）", readme)
        for token in ("2,005", "pending **30**" if "pending **30**" in readme else "pending 30",
                      "185,655", "public_export=false", "review"):
            self.assertIn(token, readme)
        self.assertNotIn("GEBSITE", readme)

    def test_license_mit_scope(self):
        lic = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", lic)
        self.assertIn("cn-wanmei", lic)
        self.assertIn("does not relicense", lic)

    def test_readme_oneclick_faq_jsdelivr(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for token in ("一键配置示例", "jsDelivr 镜像", "## FAQ",
                      "cdn.jsdelivr.net/gh/cn-wanmei/GeoSite-GeoIP-Rules@dist/",
                      "缓存最长约 12 小时", "rules-20270102-r3",
                      "mihomo/geosite/classical/china-list.yaml",
                      "sing-box/geosite/binary/china-list.srs",
                      "egern/geosite/domain-suffix-set/china-list.yaml",
                      "surge/geosite/rule-set/china-list.list",
                      "loon/geosite/china-list.list",
                      "geosite:china-list", "下次分发"):
            self.assertIn(token, readme)

    def test_dist_readme_generator_examples(self):
        src = (ROOT / "tools" / "build_dist.py").read_text(
            encoding="utf-8")
        for token in ("JSDELIVR", "cdn.jsdelivr.net/gh/cn-wanmei/",
                      "镜像与更新", "update_interval",
                      "domain-suffix-set/china-list.yaml",
                      "curl -L -o geosite.dat"):
            self.assertIn(token, src)
        # sing-box example must not teach the deprecated field as config
        self.assertNotIn('\\"download_detour\\": \\"proxy\\"', src)

    def test_issue_templates(self):
        base = ROOT / ".github" / "ISSUE_TEMPLATE"
        for name in ("rule-error.yml", "device-error.yml",
                     "feature-request.yml", "config.yml"):
            self.assertTrue((base / name).is_file(), name)
        for name in ("rule-error.yml", "device-error.yml"):
            body = (base / name).read_text(encoding="utf-8")
            for token in ("客户端", "版本", "链接", "预期", "实际"):
                self.assertIn(token, body, f"{name}:{token}")


if __name__ == "__main__":
    unittest.main()
