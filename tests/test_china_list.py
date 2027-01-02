"""Stage C felixonmars tests (dnsmasq-china-list, WTFPL).

Synthetic fixture only: china-list (domain_suffix) and google-cn /
apple-cn (domain/full exact, MetaCubeX-equivalent) are standalone
(never merged into cn/geolocation-cn or google/apple), optional in
snapshots predating them, and fail-closed in both directions --
felixonmars records may only be those labels with their pinned
matchers, those labels may only come from felixonmars, and
sing/review data stays rejected.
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
    CHINA_LIST_SOURCE_ID, load_snapshot_ir, require_internal_record)
from reconcile_internal_products import reconcile  # noqa: E402
from test_build_egern_from_snapshot import build_snapshot, geosite_record

CHINA_DOMAINS = ["example.cn", "example.com.cn", "cdn.example.net"]
GOOGLE_CN_DOMAINS = ["www.gstatic.com", "265.com"]
APPLE_CN_DOMAINS = ["apps.apple.com", "a1.mzstatic.com"]
CLIENTS = ["mihomo", "sing-box", "egern", "surge", "loon",
           "quantumult-x", "shadowrocket", "v2ray", "xray"]


def china_record(value, label="china-list", **overrides):
    record = geosite_record(label, value)
    if label in ("google-cn", "apple-cn"):
        record["matcher_type"] = "domain"
    record["source_family"] = "felixonmars"
    record["source_snapshots"] = [{
        "source_id": CHINA_LIST_SOURCE_ID,
        "license": "WTFPL",
        "license_status": "approved",
    }]
    record.update(overrides)
    return record


def add_china_source(snapshot_root: Path, manifest_path: Path,
                     records=None, status="approved",
                     license_name="WTFPL") -> Path:
    records = records if records is not None else (
        [china_record(v) for v in CHINA_DOMAINS]
        + [china_record(v, "google-cn") for v in GOOGLE_CN_DOMAINS]
        + [china_record(v, "apple-cn") for v in APPLE_CN_DOMAINS])
    rel = "geosite/felixonmars-canonical.jsonl"
    path = snapshot_root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    content = "".join(json.dumps(r, sort_keys=True) + "\n"
                      for r in records)
    path.write_text(content, encoding="utf-8")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["sources"].append({
        "source_id": CHINA_LIST_SOURCE_ID,
        "upstream_repository": "felixonmars/dnsmasq-china-list",
        "upstream_commit": "cec9ce1eb38bc8feced1282cf494a82e4e8b1e5f",
        "license": license_name,
        "license_scope": "repository",
        "license_status": status,
        "attribution_text": "felixonmars/dnsmasq-china-list",
    })
    manifest["data_files"].append({
        "path": rel,
        "role": "geosite-canonical",
        "source_id": CHINA_LIST_SOURCE_ID,
        "record_count": len(records),
        "size_bytes": len(content.encode("utf-8")),
        "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
    })
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n",
                             encoding="utf-8")
    return manifest_path


def add_licenses(snapshot_root: Path, china=True):
    licenses = snapshot_root / "licenses"
    licenses.mkdir(parents=True, exist_ok=True)
    (licenses / "v2fly-LICENSE").write_text("MIT fixture\n")
    (licenses / "ipverse-country-ip-blocks-LICENSE").write_text(
        "CC0 fixture\n")
    if china:
        (licenses / "china-list-LICENSE").write_text("WTFPL fixture\n")


class ChinaListInternalTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.snapshot = self.root / "snapshot"
        self.manifest = build_snapshot(self.snapshot)
        add_china_source(self.snapshot, self.manifest)
        add_licenses(self.snapshot)

    def test_internal_render_and_reconcile(self):
        ir = load_snapshot_ir(self.manifest)
        self.assertEqual(
            ir["grouped"][("geosite/china-list", "domain_suffix")],
            set(CHINA_DOMAINS))
        out = self.root / "out"
        build_clients(self.manifest, out, CLIENTS)
        internal = out / "internal"
        result = reconcile(self.manifest, internal)
        self.assertEqual(result["china_list"]["values"],
                         len(CHINA_DOMAINS))
        self.assertEqual(result["google_cn"]["values"],
                         len(GOOGLE_CN_DOMAINS))
        self.assertEqual(result["apple_cn"]["values"],
                         len(APPLE_CN_DOMAINS))
        self.assertEqual(result["china_list"]["license"], "WTFPL")
        self.assertEqual(
            ir["grouped"][("geosite/google-cn", "domain")],
            set(GOOGLE_CN_DOMAINS))
        self.assertEqual(
            ir["grouped"][("geosite/apple-cn", "domain")],
            set(APPLE_CN_DOMAINS))
        classical = (internal
                     / "mihomo/geosite/china-list.yaml").read_text()
        for domain in CHINA_DOMAINS:
            self.assertIn(f"DOMAIN-SUFFIX,{domain}", classical)
        for label, domains in (("google-cn", GOOGLE_CN_DOMAINS),
                               ("apple-cn", APPLE_CN_DOMAINS)):
            text = (internal
                    / f"mihomo/geosite/{label}.yaml").read_text()
            for domain in domains:
                # Exact/full only, never suffix widening.
                self.assertIn(f"DOMAIN,{domain}", text)
                self.assertNotIn(f"DOMAIN-SUFFIX,{domain}", text)
        dat_entries = (internal / "v2ray/mirror"
                       / "geosite-plain.txt")
        if dat_entries.exists():
            self.assertIn("china-list", dat_entries.read_text())

    def test_dist_build_and_china_gate(self):
        out = self.root / "out"
        build_clients(self.manifest, out, CLIENTS)
        dist = self.root / "dist-tree"
        summary = build_dist.build(
            out / "internal", self.manifest, self.snapshot, dist,
            rules_commit="d" * 40, updated="2027-01-02", tag=None)
        self.assertEqual(summary["china_list"]["rule_count"],
                         len(CHINA_DOMAINS))
        self.assertEqual(summary["google_cn"]["rule_count"],
                         len(GOOGLE_CN_DOMAINS))
        self.assertEqual(summary["google_cn"]["matcher"], "domain")
        self.assertEqual(summary["apple_cn"]["rule_count"],
                         len(APPLE_CN_DOMAINS))
        self.assertEqual(summary["china_list"]["license"], "WTFPL")
        for rel in ("mihomo/geosite/classical/china-list.yaml",
                    "sing-box/geosite/source/china-list.json",
                    "egern/geosite/domain-suffix-set/china-list.yaml",
                    "surge/geosite/rule-set/china-list.list",
                    "loon/geosite/china-list.list",
                    "quantumultx/geosite/china-list.list",
                    "shadowrocket/geosite/china-list.list",
                    "mihomo/geosite/classical/google-cn.yaml",
                    "sing-box/geosite/source/google-cn.json",
                    "egern/geosite/domain-set/google-cn.yaml",
                    "surge/geosite/rule-set/google-cn.list",
                    "loon/geosite/google-cn.list",
                    "quantumultx/geosite/google-cn.list",
                    "shadowrocket/geosite/google-cn.list",
                    "mihomo/geosite/classical/apple-cn.yaml",
                    "egern/geosite/domain-set/apple-cn.yaml",
                    "quantumultx/geosite/apple-cn.list",
                    "shadowrocket/geosite/apple-cn.list",
                    "licenses/felixonmars-WTFPL-LICENSE"):
            self.assertTrue((dist / rel).is_file(), rel)
        # QX exact form is host, never host-suffix.
        qx = (dist / "quantumultx/geosite/google-cn.list").read_text()
        self.assertIn("host, www.gstatic.com, proxy", qx)
        self.assertNotIn("host-suffix", qx)
        # geosite.dat carries google-cn/apple-cn as Full (domain).
        from geosite_dat import decode_geosite_dat
        dat = decode_geosite_dat((dist / "v2ray/geosite.dat").read_bytes())
        self.assertEqual(
            {v for m, v, _a in dat["google-cn"] if m == "domain"},
            set(GOOGLE_CN_DOMAINS))
        self.assertEqual(
            {v for m, v, _a in dat["apple-cn"] if m == "domain"},
            set(APPLE_CN_DOMAINS))
        catalog = json.loads(
            (dist / "catalog/geosite.json").read_text())
        by_label = {e["label"]: e for e in catalog["entries"]}
        entry = by_label["china-list"]
        self.assertEqual(entry["source"],
                         "felixonmars/dnsmasq-china-list")
        self.assertEqual(entry["license"], "WTFPL")
        for label in ("google-cn", "apple-cn"):
            self.assertEqual(by_label[label]["source"],
                             "felixonmars/dnsmasq-china-list")
            self.assertEqual(by_label[label]["license"], "WTFPL")
            self.assertEqual(by_label[label]["category"], "regions")
        self.assertEqual(entry["updated"], "2027-01-02")
        # v2fly labels keep MIT attribution; china-list not merged.
        self.assertEqual(by_label["google"]["license"], "MIT")
        header = (dist / "mihomo/geosite/classical/china-list.yaml"
                  ).read_text().splitlines()[:6]
        self.assertTrue(any("felixonmars" in line and "WTFPL" in line
                            for line in header))
        self.assertFalse(any("v2fly" in line for line in header))
        manifest = json.loads((dist / "manifest.json").read_text())
        self.assertEqual(
            manifest["upstream"][CHINA_LIST_SOURCE_ID]["license"],
            "WTFPL")
        self.assertIn("WTFPL", manifest["public_export_scope"])
        records, _ = build_dist.plan_records(
            build_dist.load_product_manifests(
                out / "internal",
                json.loads(self.manifest.read_text())["build_id"]))
        files = sorted(p.relative_to(dist).as_posix()
                       for p in dist.rglob("*") if p.is_file())
        checks = build_dist.china_list_gate_checks(
            records, files, by_label, manifest, dist, True)
        self.assertTrue(all(ok for ok, _ in checks), checks)
        # (Full gate() needs geolocation-!cn etc. from the real
        # snapshot; china_list_gate_checks above covers the exact
        # value-set + geosite.dat reconciliation for these labels.)

    def test_dist_without_china_source_still_builds(self):
        # Optional source: old-pin snapshots (no felixonmars) build,
        # and the gate asserts no china-list artifact sneaks in.
        snapshot = self.root / "snapshot-old"
        manifest = build_snapshot(snapshot)
        add_licenses(snapshot, china=False)
        out = self.root / "out-old"
        build_clients(manifest, out, CLIENTS)
        dist = self.root / "dist-old"
        summary = build_dist.build(
            out / "internal", manifest, snapshot, dist,
            rules_commit="d" * 40, updated="2027-01-02", tag=None)
        self.assertIsNone(summary["china_list"])
        self.assertIsNone(summary["google_cn"])
        self.assertIsNone(summary["apple_cn"])
        self.assertFalse(any(label in p.name for label in
                             ("china-list", "google-cn", "apple-cn")
                             for p in dist.rglob("*")))
        checks = build_dist.china_list_gate_checks(
            [], [], {}, {}, dist, False)
        self.assertTrue(all(ok for ok, _ in checks), checks)
        orphan = build_dist.china_list_gate_checks(
            [], ["mihomo/geosite/classical/china-list.yaml"],
            {}, {}, dist, False)
        self.assertFalse(all(ok for ok, _ in orphan), orphan)


class ChinaListNegativeTest(unittest.TestCase):
    def test_record_gate_both_directions(self):
        require_internal_record(china_record("example.cn"),
                                source_id=CHINA_LIST_SOURCE_ID)
        with self.assertRaises(ValueError):  # wrong label
            require_internal_record(
                china_record("example.cn", target_label="cn"),
                source_id=CHINA_LIST_SOURCE_ID)
        with self.assertRaises(ValueError):  # wrong matcher
            require_internal_record(
                china_record("example.cn", matcher_type="domain"),
                source_id=CHINA_LIST_SOURCE_ID)
        # google-cn/apple-cn exact: domain ok, suffix widening rejected,
        # v2fly filling the reserved labels rejected.
        require_internal_record(
            china_record("www.gstatic.com", "google-cn"),
            source_id=CHINA_LIST_SOURCE_ID)
        require_internal_record(
            china_record("apps.apple.com", "apple-cn"),
            source_id=CHINA_LIST_SOURCE_ID)
        for label in ("google-cn", "apple-cn"):
            with self.assertRaises(ValueError):
                require_internal_record(
                    china_record("x.example", label,
                                 matcher_type="domain_suffix"),
                    source_id=CHINA_LIST_SOURCE_ID)
            with self.assertRaises(ValueError):
                require_internal_record(
                    geosite_record(label, "x.example",
                                   matcher_type="domain"),
                    source_id="geosite.v2fly.domain-list-community")
        with self.assertRaises(ValueError):  # attributes
            require_internal_record(
                china_record("example.cn", rule_attributes=["cn"]),
                source_id=CHINA_LIST_SOURCE_ID)
        with self.assertRaises(ValueError):  # v2fly filling the label
            require_internal_record(
                geosite_record("china-list", "example.cn"),
                source_id="geosite.v2fly.domain-list-community")
        with self.assertRaises(ValueError):  # wrong family
            require_internal_record(
                china_record("example.cn", source_family="v2fly"),
                source_id=CHINA_LIST_SOURCE_ID)
        with self.assertRaises(ValueError):  # sing provenance
            record = china_record("example.cn")
            record["source_snapshots"][0]["source_id"] = \
                "geosite.sing.domain-list"
            record["source_snapshots"][0]["license_status"] = "review"
            require_internal_record(record,
                                    source_id=CHINA_LIST_SOURCE_ID)

    def test_snapshot_license_and_status_gates(self):
        for kwargs in ({"status": "review"},
                       {"license_name": "MIT"}):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                snapshot = root / "snapshot"
                manifest = build_snapshot(snapshot)
                add_china_source(snapshot, manifest, **kwargs)
                with self.assertRaises(ValueError):
                    load_snapshot_ir(manifest)

    def test_public_allowlist_optional_and_fail_closed(self):
        def source(sid, license_name, status="approved"):
            return {"source_id": sid, "license": license_name,
                    "license_status": status,
                    "upstream_repository": "example/repo",
                    "upstream_commit": "abc",
                    "attribution_text": "example"}

        def snapshot(sources):
            return {"snapshot_kind": "internal-production",
                    "public_export": False,
                    "publication_target": "internal",
                    "build_id": "test", "sources": sources}

        good = [source("geosite.v2fly.domain-list-community", "MIT"),
                source("geoip.ipverse.as-metadata", "CC0-1.0"),
                source("geoip.ipverse.country-ip-blocks", "CC0-1.0")]
        # Absent china-list is fine (old pins); present WTFPL is fine.
        build_dist.assert_public_export_allowlist(snapshot(good))
        build_dist.assert_public_export_allowlist(
            snapshot(good + [source(CHINA_LIST_SOURCE_ID, "WTFPL")]))
        for bad in (source(CHINA_LIST_SOURCE_ID, "MIT"),
                    source(CHINA_LIST_SOURCE_ID, "WTFPL",
                           status="review"),
                    source("geosite.sing.example", "GPL-3.0",
                           status="review")):
            with self.assertRaises(ValueError):
                build_dist.assert_public_export_allowlist(
                    snapshot(good + [bad]))

    def test_header_and_category(self):
        data = (b"# INTERNAL ONLY\npayload:\n"
                b"  - DOMAIN-SUFFIX,example.cn\n")
        out = build_dist.transform_text(
            data, "geosite", "b1", "2027-01-02",
            label="china-list").decode()
        self.assertIn("felixonmars/dnsmasq-china-list (WTFPL)", out)
        self.assertNotIn("v2fly", out)
        self.assertEqual(build_dist.category("china-list"), "regions")
        self.assertEqual(build_dist.category("google-cn"), "regions")
        self.assertEqual(build_dist.category("apple-cn"), "regions")
        out = build_dist.transform_text(
            data, "geosite", "b1", "2027-01-02",
            label="google-cn").decode()
        self.assertIn("felixonmars/dnsmasq-china-list (WTFPL)", out)
        self.assertNotIn("v2fly", out)


if __name__ == "__main__":
    unittest.main()
