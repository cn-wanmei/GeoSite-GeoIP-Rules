import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
from generate_asn_origin_on_demand import (  # noqa: E402
    HARD_MAX_ASNS, HARD_MAX_PREFIXES, classify_asn, generate, main,
    parse_asn_list, read_asn_file)
from test_build_egern_from_snapshot import (  # noqa: E402
    build_snapshot, default_files, geoip_record, mutate_manifest)

CLIENTS = ["mihomo", "sing-box", "v2ray", "xray"]


def asn_files():
    """Default fixture plus AS15169 (v4+v6, one prefix shared with
    AS13335 for merge-overlap accounting) and private AS64512."""
    files = default_files()
    role, source_id, records = files["geoip/as-ip-blocks.records.jsonl"]
    records = records + [
        geoip_record("ip-prefix", "asn-origin-prefix", "asip-file-1",
                     prefix="198.51.100.0/25", address_family=4, asn=13335),
        geoip_record("ip-prefix", "asn-origin-prefix", "asip-file-1",
                     prefix="203.0.113.0/24", address_family=4, asn=15169),
        geoip_record("ip-prefix", "asn-origin-prefix", "asip-file-1",
                     prefix="198.51.100.0/24", address_family=4, asn=15169),
        geoip_record("ip-prefix", "asn-origin-prefix", "asip-file-1",
                     prefix="2001:db8:1::/48", address_family=6, asn=15169),
        geoip_record("ip-prefix", "asn-origin-prefix", "asip-file-1",
                     prefix="192.0.2.128/25", address_family=4, asn=64512),
    ]
    files["geoip/as-ip-blocks.records.jsonl"] = (role, source_id, records)
    return files


class AsnOriginOnDemandTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.snapshot = self.root / "snapshot"
        self.manifest = build_snapshot(self.snapshot, asn_files())
        self.out = self.root / "out"
        self.base = self.out / "internal" / "asn-origin-on-demand"

    def run_generate(self, clients=CLIENTS, asns=(13335, 15169), **kw):
        return generate(self.manifest, self.out, list(clients),
                        list(asns), **kw)

    def sidecar(self, client):
        return json.loads(
            (self.base / client / "asn-origin-manifest.json").read_text())

    def test_four_client_output_contracts(self):
        results = self.run_generate()
        self.assertEqual([r["client"] for r in results], CLIENTS)
        # Mihomo: ipcidr payload, family-grouped sorted CIDRs, header.
        mihomo = (self.base / "mihomo/asn-origin/as13335.yaml").read_text()
        self.assertIn("# INTERNAL ONLY", mihomo)
        self.assertIn("public_export=false", mihomo)
        self.assertIn("Not IP geolocation", mihomo)
        self.assertIn("payload:\n", mihomo)
        self.assertIn('  - "198.51.100.0/24"', mihomo)
        self.assertIn('  - "198.51.100.0/25"', mihomo)
        # sing-box: source rule-set v1 ip_cidr.
        sing = json.loads(
            (self.base / "sing-box/asn-origin/as15169.json").read_text())
        self.assertEqual(sing, {"version": 1, "rules": [{"ip_cidr": [
            "198.51.100.0/24", "203.0.113.0/24", "2001:db8:1::/48"]}]})
        # V2Ray / Xray: routing ip fragments, identical bytes.
        for client in ("v2ray", "xray"):
            fragment = json.loads(
                (self.base / client / "asn-origin/as13335.json").read_text())
            self.assertEqual(fragment, {"ip": [
                "198.51.100.0/24", "198.51.100.0/25"]})
        self.assertEqual(
            (self.base / "v2ray/asn-origin/as15169.json").read_bytes(),
            (self.base / "xray/asn-origin/as15169.json").read_bytes())
        for client in CLIENTS:
            tree = self.base / client
            for name in ("INTERNAL_ONLY.txt", "asn-origin-manifest.json",
                         "unsupported-report.json", "ATTRIBUTION.md",
                         "attribution.json", "snapshot-manifest.json"):
                self.assertTrue((tree / name).is_file(), f"{client}/{name}")
            for path in tree.rglob("*"):
                self.assertNotIn("geoip", path.name.lower())
            marker = (tree / "INTERNAL_ONLY.txt").read_text()
            self.assertIn("public_export=false", marker)
            self.assertIn("not registration country", marker)
            copied = json.loads((tree / "snapshot-manifest.json").read_text())
            self.assertIs(copied["public_export"], False)

    def test_sidecar_provenance_and_accounting(self):
        self.run_generate(clients=["sing-box"])
        sidecar = self.sidecar("sing-box")
        self.assertIs(sidecar["public_export"], False)
        self.assertEqual(sidecar["asn_list"], [13335, 15169])
        self.assertEqual(
            sidecar["asn_list_sha256"],
            hashlib.sha256(b"13335\n15169\n").hexdigest())
        self.assertEqual(
            sidecar["snapshot_manifest_sha256"],
            hashlib.sha256(self.manifest.read_bytes()).hexdigest())
        self.assertEqual(sidecar["limits"]["hard_max_asns"], HARD_MAX_ASNS)
        self.assertEqual(sidecar["limits"]["hard_max_prefixes"],
                         HARD_MAX_PREFIXES)
        self.assertEqual(sidecar["source"]["source_id"],
                         "geoip.ipverse.as-ip-blocks")
        self.assertEqual(sidecar["source"]["license"], "CC0-1.0")
        self.assertFalse(sidecar["tool"]["cidr_aggregation"])
        per_asn = {e["asn"]: e for e in sidecar["per_asn"]}
        self.assertEqual(per_asn[13335]["snapshot_record_count"], 2)
        self.assertEqual(per_asn[13335]["generated_prefix_count"], 2)
        self.assertEqual(per_asn[15169]["ipv6_prefix_count"], 1)
        for entry in sidecar["files"]:
            content = (self.base / "sing-box" / entry["path"]).read_bytes()
            self.assertEqual(entry["sha256"],
                             hashlib.sha256(content).hexdigest())
            self.assertEqual(entry["prefix_count"],
                             entry["snapshot_record_count"])
        acc = sidecar["accounting"]
        self.assertEqual(
            acc["input_records"],
            acc["rendered_records"]
            + acc["unselected_asn_origin_prefix_records"]
            + acc["non_asn_origin_records"])
        self.assertEqual(acc["rendered_records"], 5)
        self.assertEqual(acc["unselected_asn_origin_prefix_records"], 1)
        report = json.loads(
            (self.base / "sing-box/unsupported-report.json").read_text())
        self.assertEqual(report["accounting"], acc)
        counted = sum(e["record_count"] for e in report["entries"]
                      if not e.get("derived_scope"))
        self.assertEqual(counted, acc["unsupported_records"])
        unselected = [e for e in report["entries"]
                      if e["matcher"] == "asn-origin-prefix"]
        self.assertEqual(unselected[0]["record_count"], 1)
        self.assertIn("excluded_from_client", unselected[0]["reason"])
        # ASN-matcher note is informational, outside the accounting sum.
        note = [e for e in report["entries"]
                if e.get("derived_scope") == "asn-matcher-note"]
        self.assertEqual(len(note), 1)
        self.assertIn("no ASN matcher", note[0]["reason"])

    def test_merge_names_all_asns_and_counts_overlap(self):
        self.run_generate(clients=["mihomo"], merge=True)
        merged = self.base / "mihomo/asn-origin/as13335-as15169.yaml"
        self.assertTrue(merged.is_file())
        text = merged.read_text()
        # Shared 198.51.100.0/24 appears once in the union.
        self.assertEqual(text.count('"198.51.100.0/24"'), 1)
        entry = self.sidecar("mihomo")["files"][0]
        self.assertEqual(entry["snapshot_record_count"], 5)
        self.assertEqual(entry["prefix_count"], 4)
        self.assertEqual(entry["cross_asn_overlap_count"], 1)
        self.assertEqual(entry["asns"], [13335, 15169])

    def test_deterministic_two_runs(self):
        self.run_generate()
        def hashes():
            return {str(p.relative_to(self.base)):
                    hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in sorted(self.base.rglob("*")) if p.is_file()}
        first = hashes()
        self.run_generate()
        self.assertEqual(hashes(), first)

    def test_empty_and_invalid_asn_list_rejected(self):
        with self.assertRaisesRegex(ValueError, "empty ASN list"):
            parse_asn_list([])
        empty_file = self.root / "empty.txt"
        empty_file.write_text("# only a comment\n\n")
        with self.assertRaisesRegex(ValueError, "empty ASN list"):
            parse_asn_list(read_asn_file(empty_file))
        for token in ("AS13335", "-1", "13.5", "013335", "4294967296", ""):
            with self.assertRaises(ValueError, msg=token):
                parse_asn_list([token])
        # Duplicates deduplicate and sort.
        self.assertEqual(parse_asn_list(["15169", "13335", "15169"]),
                         [13335, 15169])
        with self.assertRaisesRegex(ValueError, "empty ASN list"):
            self.run_generate(clients=["mihomo"], asns=())
        self.assertFalse(self.base.exists())

    def test_hard_limits_rejected(self):
        over = [str(1000 + i) for i in range(HARD_MAX_ASNS + 1)]
        with self.assertRaisesRegex(ValueError, "over the limit"):
            parse_asn_list(over)
        with self.assertRaisesRegex(ValueError, "hard ceiling"):
            parse_asn_list(["13335"], max_asns=HARD_MAX_ASNS + 1)
        with self.assertRaisesRegex(ValueError, "hard ceiling"):
            self.run_generate(clients=["mihomo"],
                              max_prefixes=HARD_MAX_PREFIXES + 1)
        # Lowered prefix limit: 5 selected prefixes over a limit of 4.
        with self.assertRaisesRegex(ValueError, "over the limit"):
            self.run_generate(clients=["mihomo"], max_prefixes=4)
        self.assertFalse(self.base.exists())

    def test_unauthorized_snapshot_rejected(self):
        cases = [
            ("public_export", True, "public_export=false"),
            ("publication_target", "public", "publication_target=internal"),
            ("snapshot_kind", "geosite-merged-internal", "snapshot_kind"),
        ]
        for index, (key, value, message) in enumerate(cases):
            manifest = build_snapshot(self.root / f"snap-{index}", asn_files())
            mutate_manifest(manifest, lambda m, k=key, v=value:
                            m.__setitem__(k, v))
            with self.assertRaisesRegex(ValueError, message, msg=key):
                generate(manifest, self.root / f"out-{index}",
                         ["mihomo"], [13335])
        # sing review source is not in the allowlist (isolation).
        manifest = build_snapshot(self.root / "snap-sing", asn_files())
        def poison(m):
            m["sources"][0]["source_id"] = "geosite.sing.domain-list"
            m["sources"][0]["license_status"] = "review"
        mutate_manifest(manifest, poison)
        with self.assertRaises(ValueError):
            generate(manifest, self.root / "out-sing", ["mihomo"], [13335])
        # Tampered data file fails the manifest hash binding.
        manifest = build_snapshot(self.root / "snap-tamper", asn_files())
        data = self.root / "snap-tamper/geoip/as-ip-blocks.records.jsonl"
        data.write_text(data.read_text() + "\n")
        with self.assertRaisesRegex(ValueError, "sha256 mismatch|size_bytes"):
            generate(manifest, self.root / "out-tamper", ["mihomo"], [13335])
        self.assertFalse(self.base.exists())

    def test_unknown_asn_rejected_and_allow_empty(self):
        with self.assertRaisesRegex(ValueError, "0 asn-origin-prefix"):
            self.run_generate(clients=["mihomo"], asns=(13335, 424242))
        self.assertFalse(self.base.exists())
        self.run_generate(clients=CLIENTS, asns=(424242,), allow_empty=True)
        self.assertIn("payload: []",
                      (self.base / "mihomo/asn-origin/as424242.yaml")
                      .read_text())
        self.assertEqual(
            json.loads((self.base / "sing-box/asn-origin/as424242.json")
                       .read_text()),
            {"version": 1, "rules": [{"ip_cidr": []}]})
        self.assertEqual(
            json.loads((self.base / "v2ray/asn-origin/as424242.json")
                       .read_text()), {"ip": []})
        per_asn = self.sidecar("mihomo")["per_asn"][0]
        self.assertEqual(per_asn["generated_prefix_count"], 0)

    def test_private_asn_labeled_not_filtered(self):
        self.assertEqual(classify_asn(64512), "private")
        self.assertEqual(classify_asn(64496), "documentation")
        self.assertEqual(classify_asn(0), "reserved")
        self.assertEqual(classify_asn(13335), "public")
        self.run_generate(clients=["xray"], asns=(64512,))
        self.assertEqual(self.sidecar("xray")["per_asn"][0]["classification"],
                         "private")
        fragment = json.loads(
            (self.base / "xray/asn-origin/as64512.json").read_text())
        self.assertEqual(fragment, {"ip": ["192.0.2.128/25"]})

    def test_client_selection_explicit(self):
        with self.assertRaisesRegex(ValueError, "no client selected"):
            self.run_generate(clients=[])
        with self.assertRaisesRegex(ValueError, "unknown client"):
            self.run_generate(clients=["egern"])
        with self.assertRaisesRegex(ValueError, "duplicate client"):
            self.run_generate(clients=["mihomo", "mihomo"])

    def test_output_path_gates_and_failure_preserves_previous(self):
        self.run_generate(clients=["mihomo"])
        before = (self.base / "mihomo/asn-origin/as13335.yaml").read_bytes()
        for bad in (self.root / "public", self.root / "raw",
                    self.root / "dist", self.root / "raw-staging"):
            with self.assertRaisesRegex(ValueError, "must not be written"):
                generate(self.manifest, bad, ["mihomo"], [13335])
        git_tree = self.root / "repo"
        (git_tree / ".git").mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, "git working tree"):
            generate(self.manifest, git_tree, ["mihomo"], [13335])
        with self.assertRaisesRegex(ValueError, "snapshot tree"):
            generate(self.manifest, self.snapshot, ["mihomo"], [13335])
        # A later failing run leaves the previous product untouched.
        with self.assertRaises(ValueError):
            self.run_generate(clients=["mihomo"], asns=(424242,))
        self.assertEqual(
            (self.base / "mihomo/asn-origin/as13335.yaml").read_bytes(),
            before)

    def test_duplicate_prefix_record_rejected(self):
        files = asn_files()
        role, source_id, records = files["geoip/as-ip-blocks.records.jsonl"]
        records = records + [
            geoip_record("ip-prefix", "asn-origin-prefix", "asip-file-1",
                         prefix="198.51.100.0/24", address_family=4,
                         asn=13335)]
        files["geoip/as-ip-blocks.records.jsonl"] = (role, source_id, records)
        manifest = build_snapshot(self.root / "snap-dup", files)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            generate(manifest, self.root / "out-dup", ["mihomo"], [13335])

    def test_cli_smoke_and_error_exit(self):
        asn_file = self.root / "asns.txt"
        asn_file.write_text("# requested\n13335\n\n15169\n")
        code = main(["--snapshot-manifest", str(self.manifest),
                     "--output-dir", str(self.out),
                     "--client", "sing-box",
                     "--asn-file", str(asn_file)])
        self.assertEqual(code, 0)
        self.assertTrue(
            (self.base / "sing-box/asn-origin/as13335.json").is_file())
        code = main(["--snapshot-manifest", str(self.manifest),
                     "--output-dir", str(self.out),
                     "--client", "sing-box"])
        self.assertEqual(code, 2)  # empty ASN list fails closed


if __name__ == "__main__":
    unittest.main()
