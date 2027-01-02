"""Unit tests for tools/build_dist.py (public dist boundary).

Covers the fail-closed decisions that must never regress: MIT/CC0/WTFPL
allowlist (china-list cases in test_china_list.py), excluded namespaces/clients/formats (incl. Surge
DOMAIN-SET), attribute filename stems, and header sanitization.
Full-tree build+gate is exercised by the publish-dist workflow.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]
                       / "tools"))
import build_dist  # noqa: E402


def entry(namespace, fmt, path="x"):
    return {"namespace": namespace, "format": fmt, "path": path,
            "value_count": 1, "sha256": "0" * 64}


def snapshot(sources):
    return {"snapshot_kind": "internal-production",
            "public_export": False, "publication_target": "internal",
            "build_id": "test", "sources": sources}


def source(sid, license_, status="approved"):
    return {"source_id": sid, "license": license_,
            "license_status": status, "upstream_commit": "abc",
            "upstream_repository": "example/repo",
            "attribution_text": "example"}


GOOD_SOURCES = [
    source("geosite.v2fly.domain-list-community", "MIT"),
    source("geoip.ipverse.as-metadata", "CC0-1.0"),
    source("geoip.ipverse.country-ip-blocks", "CC0-1.0"),
]


class StemTest(unittest.TestCase):
    def test_attribute_and_negation(self):
        self.assertEqual(build_dist.stem("google@cn"), "google-at-cn")
        self.assertEqual(build_dist.stem("geolocation-!cn"),
                         "geolocation-not-cn")
        self.assertEqual(build_dist.stem("category-ads-all"),
                         "category-ads-all")


class AllowlistTest(unittest.TestCase):
    def test_mit_cc0_approved_passes(self):
        sources = build_dist.assert_public_export_allowlist(
            snapshot(GOOD_SOURCES))
        self.assertEqual(set(sources),
                         set(build_dist.DISTRIBUTED_SOURCES))

    def test_review_source_rejected(self):
        bad = GOOD_SOURCES + [source("geosite.sing.example", "GPL-3.0",
                                     status="review")]
        with self.assertRaises(ValueError):
            build_dist.assert_public_export_allowlist(snapshot(bad))

    def test_wrong_license_rejected(self):
        bad = [source("geosite.v2fly.domain-list-community", "GPL-3.0"),
               *GOOD_SOURCES[1:]]
        with self.assertRaises(ValueError):
            build_dist.assert_public_export_allowlist(snapshot(bad))

    def test_unapproved_status_rejected(self):
        bad = [source("geosite.v2fly.domain-list-community", "MIT",
                      status="pending"), *GOOD_SOURCES[1:]]
        with self.assertRaises(ValueError):
            build_dist.assert_public_export_allowlist(snapshot(bad))

    def test_merged_snapshot_rejected(self):
        snap = snapshot(GOOD_SOURCES)
        snap["snapshot_kind"] = "merged"
        with self.assertRaises(ValueError):
            build_dist.assert_public_export_allowlist(snap)

    def test_public_export_snapshot_rejected(self):
        snap = snapshot(GOOD_SOURCES)
        snap["public_export"] = True
        with self.assertRaises(ValueError):
            build_dist.assert_public_export_allowlist(snap)


class MappingTest(unittest.TestCase):
    def test_excluded_namespaces(self):
        for client in build_dist.CLIENTS:
            for ns in ("network-registration-country/CN",
                       "asn-origin-metadata", "asn-origin-prefix/AS1"):
                e = entry(ns, "classical-yaml")
                self.assertIsNone(build_dist.map_path(client, e), (client, ns))
                self.assertIsNotNone(
                    build_dist.exclusion_reason(client, e), (client, ns))

    def test_surge_domain_set_excluded_rule_set_kept(self):
        derived = entry("geosite/google", "surge-domain-set-research",
                        "surge-domain-set/geosite/google.txt")
        self.assertIsNone(build_dist.map_path("surge", derived))
        self.assertIsNotNone(
            build_dist.exclusion_reason("surge", derived))
        main = entry("geosite/google", "surge-list-research",
                     "geosite/google.list")
        self.assertEqual(build_dist.map_path("surge", main),
                         ("geosite", "google",
                          "surge/geosite/rule-set/google.list"))

    def test_attribute_variant_paths(self):
        e = entry("geosite/google@cn", "classical-yaml",
                  "geosite/google@cn.yaml")
        self.assertEqual(
            build_dist.map_path("mihomo", e)[2],
            "mihomo/geosite/classical/google-at-cn.yaml")
        e = entry("geosite/geolocation-!cn", "binary-srs",
                  "geosite/geolocation-!cn.srs")
        self.assertEqual(
            build_dist.map_path("sing-box", e)[2],
            "sing-box/geosite/binary/geolocation-not-cn.srs")

    def test_v2ray_xray_dat_only(self):
        frag = entry("geosite/google", "routing-rule-fragment-json",
                     "geosite/google.json")
        self.assertIsNone(build_dist.map_path("v2ray", frag))
        dat = entry("geosite", "geosite-dat", "geosite.dat")
        self.assertEqual(build_dist.map_path("xray", dat),
                         ("geosite-dat", None, "xray/geosite.dat"))

    def test_unknown_format_is_unmapped_and_not_excluded(self):
        # plan_records turns this into a hard error (renderer drift).
        e = entry("geosite/google", "brand-new-format",
                  "geosite/google.new")
        self.assertIsNone(build_dist.map_path("mihomo", e))
        self.assertIsNone(build_dist.exclusion_reason("mihomo", e))

    def test_shadowrocket_and_qx_distributed(self):
        # 2027-01-02: QX official sample verified + user
        # real-device check passed -> quantumultx/; Shadowrocket
        # user real-device format sample -> shadowrocket/, both
        # isomorphic to loon/ (path fixed once, no rename later).
        self.assertIn("shadowrocket", build_dist.CLIENTS)
        self.assertIn("quantumult-x", build_dist.CLIENTS)
        self.assertEqual(build_dist.DIST_DIR["quantumult-x"],
                         "quantumultx")
        self.assertEqual(build_dist.DIST_DIR["shadowrocket"],
                         "shadowrocket")
        for namespace, fmt, expected in (
                ("geosite/google@cn", "shadowrocket-list-research",
                 ("geosite", "google@cn",
                  "shadowrocket/geosite/google-at-cn.list")),
                ("geosite/geolocation-!cn",
                 "shadowrocket-list-research",
                 ("geosite", "geolocation-!cn",
                  "shadowrocket/geosite/geolocation-not-cn.list")),
                ("rir-country/CN", "shadowrocket-list-research",
                 ("rir-country", "cn",
                  "shadowrocket/rir-country/cn.list")),
                ("geoip-country/CN", "shadowrocket-list-research",
                 ("geoip-country", "cn",
                  "shadowrocket/geoip-country/cn.list")),
                ("geoip-service/google",
                 "shadowrocket-list-research",
                 ("geoip-service", "google",
                  "shadowrocket/geoip-service/google.list")),
                ("asn-registration", "shadowrocket-list-research",
                 ("asn", "asn-registration",
                  "shadowrocket/asn/asn-registration.list")),
                ("geosite/china-list", "shadowrocket-list-research",
                 ("geosite", "china-list",
                  "shadowrocket/geosite/china-list.list"))):
            self.assertEqual(
                build_dist.map_path("shadowrocket",
                                    entry(namespace, fmt)),
                expected, namespace)
        e = entry("geosite/google@cn", "quantumult-x-list-research",
                  "geosite/google@cn.list")
        self.assertEqual(
            build_dist.map_path("quantumult-x", e),
            ("geosite", "google@cn",
             "quantumultx/geosite/google-at-cn.list"))
        e = entry("rir-country/CN", "quantumult-x-list-research",
                  "rir-country/CN.list")
        self.assertEqual(build_dist.map_path("quantumult-x", e)[2],
                         "quantumultx/rir-country/cn.list")
        e = entry("asn-registration", "quantumult-x-list-research",
                  "asn-registration.list")
        self.assertEqual(build_dist.map_path("quantumult-x", e)[2],
                         "quantumultx/asn/asn-registration.list")
        e = entry("geosite/china-list", "quantumult-x-list-research",
                  "geosite/china-list.list")
        self.assertEqual(build_dist.map_path("quantumult-x", e)[2],
                         "quantumultx/geosite/china-list.list")


class HeaderTest(unittest.TestCase):
    def test_internal_header_replaced(self):
        data = (b"# INTERNAL ONLY - do not distribute\n"
                b"# build_id=x\npayload:\n  - DOMAIN,example.com\n")
        out = build_dist.transform_text(data, "geosite", "b1",
                                        "2027-01-02").decode()
        self.assertNotIn("INTERNAL", out)
        self.assertIn("# updated=2027-01-02", out)
        self.assertNotIn("build_id", out)
        self.assertIn("v2fly/domain-list-community (MIT)", out)
        self.assertTrue(out.endswith("  - DOMAIN,example.com\n"))

    def test_rir_header_states_registration_semantics(self):
        data = b"# INTERNAL ONLY\nIP-CIDR,192.0.2.0/24,no-resolve\n"
        out = build_dist.transform_text(data, "rir-country", "b1",
                                        "2027-01-02").decode()
        self.assertIn("RIR registration country, not IP geolocation",
                      out)


class AggregateClientValuesTest(unittest.TestCase):
    def record(self, client, values, label="geolocation-cn",
               typ="geosite"):
        return {"client": client, "type": typ, "label": label,
                "values": values}

    def test_egern_split_sets_are_summed(self):
        # domain 69 + domain_suffix 8784 + domain_regex 3 = 8856,
        # not the largest single *_set file (8784).
        vals = build_dist.aggregate_client_values([
            self.record("egern", 69),
            self.record("egern", 8784),
            self.record("egern", 3),
        ])
        self.assertEqual(
            vals[("geosite", "geolocation-cn", "egern")], 8856)

    def test_egern_rir_v4_v6_are_summed(self):
        vals = build_dist.aggregate_client_values([
            self.record("egern", 5516, label="cn", typ="rir-country"),
            self.record("egern", 2034, label="cn", typ="rir-country"),
        ])
        self.assertEqual(vals[("rir-country", "cn", "egern")], 7550)

    def test_duplicate_formats_take_max(self):
        vals = build_dist.aggregate_client_values([
            self.record("mihomo", 8856),
            self.record("mihomo", 8784),
            self.record("sing-box", 8856),
            self.record("sing-box", 8856),
        ])
        self.assertEqual(
            vals[("geosite", "geolocation-cn", "mihomo")], 8856)
        self.assertEqual(
            vals[("geosite", "geolocation-cn", "sing-box")], 8856)

    def test_unlabelled_records_ignored(self):
        vals = build_dist.aggregate_client_values([
            self.record("egern", 122085, label=None)])
        self.assertEqual(vals, {})


class RegexUnsupportedEntriesTest(unittest.TestCase):
    """Per-category-file regex accounting (2027-01-02 CN audit).

    The same 3 regex values are absent from both geosite/cn and
    geosite/cn@cn files, so both categories must appear; counting
    canonical records once (378) understated per-file drops (425).
    """

    def record(self, client, label, values, path):
        return {"client": client, "type": "geosite", "label": label,
                "values": values, "path": path}

    def records(self):
        recs = []
        # cn: 69 domain + 8815 suffix + 3 regex (egern split sets);
        # cn@cn variant: 23 + 53 + 3. Surge renders without regex.
        for label, parts, surge in (
                ("cn", (69, 8815, 3), 8884),
                ("cn@cn", (23, 53, 3), 76),
                ("google", (0, 10, 0), 10)):
            for values in parts:
                if values:
                    recs.append(self.record(
                        "egern", label, values,
                        f"egern/geosite/domain-set/{label}.yaml"))
            recs.append(self.record(
                "surge", label, surge,
                f"surge/geosite/rule-set/{label}.list"))
            recs.append(self.record(
                "mihomo", label, surge,
                f"mihomo/geosite/domain/{label}.yaml"))
        return recs

    def test_base_and_variant_both_counted(self):
        entries = build_dist.regex_unsupported_entries(
            self.records(), "surge")
        self.assertEqual(
            [(e["namespace"], e["record_count"]) for e in entries],
            [("geosite/cn", 3), ("geosite/cn-at-cn", 3)])

    def test_mihomo_derived_scope(self):
        entries = build_dist.regex_unsupported_entries(
            self.records(), "mihomo")
        self.assertEqual(len(entries), 2)
        self.assertTrue(all(
            e["capability_status"] == "derived-lossy"
            and e["derived_scope"] == "mihomo-derived-mrs"
            for e in entries))

    def test_rendered_exceeding_canonical_fails_closed(self):
        recs = self.records()
        recs.append(self.record("surge", "google", 11,
                                "surge/geosite/rule-set/google.list"))
        # last surge record for google wins in rendered map
        with self.assertRaises(ValueError):
            build_dist.regex_unsupported_entries(recs, "surge")


class CategoryTest(unittest.TestCase):
    def test_categories(self):
        self.assertEqual(build_dist.category("category-ads-all"),
                         "categories")
        self.assertEqual(build_dist.category("geolocation-cn"), "regions")
        self.assertEqual(build_dist.category("cn"), "regions")
        self.assertEqual(build_dist.category("google"), "services")


if __name__ == "__main__":
    unittest.main()
