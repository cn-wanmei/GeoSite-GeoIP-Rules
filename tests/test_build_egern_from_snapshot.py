import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_egern_from_snapshot import build_from_snapshot
from generate_egern_rules import build_rule_sets, classify

SOURCES = [
    ("geosite.v2fly.domain-list-community", "v2fly/domain-list-community", "MIT", "repository"),
    ("geoip.ipverse.as-ip-blocks", "ipverse/as-ip-blocks", "CC0-1.0", "dataset"),
    ("geoip.ipverse.as-metadata", "ipverse/as-metadata", "CC0-1.0", "dataset"),
    ("geoip.ipverse.country-ip-blocks", "ipverse/country-ip-blocks", "CC0-1.0", "dataset"),
    ("geoip.ipverse.geo-ip-blocks", "ipverse/geo-ip-blocks", "CC0-1.0", "repository"),
]


def geosite_record(label="google", value="google.com", attrs=None, **overrides):
    record = {
        "canonical_id": f"geosite-canonical:{label}:{value}",
        "dataset_kind": "geosite",
        "source_family": "v2fly",
        "target_label": label,
        "matcher_type": "domain_suffix",
        "matcher_value": value,
        "label_attribute": None,
        "rule_attributes": attrs or [],
        "logical_context": [],
        "invert": False,
        "source_snapshots": [{
            "source_id": "geosite.v2fly.domain-list-community",
            "license": "MIT",
            "license_status": "approved",
        }],
        "public_export_allowed": False,
    }
    record.update(overrides)
    return record


def geoip_record(kind, semantics, source_file_id, **overrides):
    record = {
        "record_id": f"{semantics}:{source_file_id}:{overrides.get('prefix', '')}",
        "dataset_kind": kind,
        "semantics": semantics,
        "prefix": None,
        "address_family": None,
        "asn": None,
        "country_code": None,
        "source_file_id": source_file_id,
    }
    record.update(overrides)
    return record


def default_files():
    return {
        "geosite/v2fly-canonical.jsonl": (
            "geosite-canonical", "geosite.v2fly.domain-list-community", [
                geosite_record(),
                geosite_record("github", "github.com"),
                geosite_record("github", "github.cn", attrs=["cn"]),
            ]),
        "geoip/as-ip-blocks.records.jsonl": (
            "geoip-as-ip-blocks-records", "geoip.ipverse.as-ip-blocks", [
                geoip_record("ip-prefix", "asn-origin-prefix", "asip-file-1",
                             prefix="198.51.100.0/24", address_family=4, asn=13335),
                geoip_record("asn-metadata", "asn-origin-metadata", "asip-file-1",
                             asn=13335),
            ]),
        "geoip/as-ip-blocks.source-files.jsonl": (
            "geoip-as-ip-blocks-source-files", "geoip.ipverse.as-ip-blocks", [
                {"source_file_id": "asip-file-1",
                 "source_id": "geoip.ipverse.as-ip-blocks", "license": "CC0-1.0"},
            ]),
        "geoip/as-metadata.records.jsonl": (
            "geoip-as-metadata-records", "geoip.ipverse.as-metadata", [
                geoip_record("asn-metadata", "asn-registration-metadata",
                             "asmeta-file-1", asn=13335),
            ]),
        "geoip/as-metadata.source-files.jsonl": (
            "geoip-as-metadata-source-files", "geoip.ipverse.as-metadata", [
                {"source_file_id": "asmeta-file-1",
                 "source_id": "geoip.ipverse.as-metadata", "license": "CC0-1.0"},
            ]),
        "geoip/country-ip-blocks.records.jsonl": (
            "geoip-country-ip-blocks-records", "geoip.ipverse.country-ip-blocks", [
                geoip_record("ip-prefix", "rir-delegated-country", "country-file-1",
                             prefix="192.0.2.0/24", address_family=4, country_code="US"),
                geoip_record("country-metadata", "rir-delegated-country-metadata",
                             "country-file-1", country_code="US"),
            ]),
        "geoip/country-ip-blocks.source-files.jsonl": (
            "geoip-country-ip-blocks-source-files", "geoip.ipverse.country-ip-blocks", [
                {"source_file_id": "country-file-1",
                 "source_id": "geoip.ipverse.country-ip-blocks", "license": "CC0-1.0"},
            ]),
        "geoip/geo-ip-blocks.records.jsonl": (
            "geoip-geo-ip-blocks-records", "geoip.ipverse.geo-ip-blocks", [
                geoip_record("ip-prefix", "network-registration-country", "geo-file-1",
                             prefix="2001:db8::/32", address_family=6, country_code="US"),
                geoip_record("country-metadata", "network-registration-country-metadata",
                             "geo-file-1", country_code="US"),
            ]),
        "geoip/geo-ip-blocks.source-files.jsonl": (
            "geoip-geo-ip-blocks-source-files", "geoip.ipverse.geo-ip-blocks", [
                {"source_file_id": "geo-file-1",
                 "source_id": "geoip.ipverse.geo-ip-blocks", "license": "CC0-1.0"},
            ]),
        # Real Database snapshot shape: multi-source auxiliary file with
        # source_id=null (role geoip-source-snapshots); produces no rules.
        "geoip/source-snapshots.json": (
            "geoip-source-snapshots", None, [
                {"products": ["as-ip-blocks", "as-metadata",
                              "country-ip-blocks", "geo-ip-blocks"]},
            ]),
    }


def build_snapshot(root: Path, files=None) -> Path:
    files = files if files is not None else default_files()
    data_files = []
    excluded = {"asn-origin-prefix": 0, "country-metadata": 0}
    for relative, (role, source_id, records) in sorted(files.items()):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        content = "".join(json.dumps(r, sort_keys=True) + "\n" for r in records)
        path.write_text(content, encoding="utf-8")
        for record in records:
            if record.get("semantics") == "asn-origin-prefix":
                excluded["asn-origin-prefix"] += 1
            if record.get("dataset_kind") == "country-metadata":
                excluded["country-metadata"] += 1
        data_files.append({
            "path": relative,
            "role": role,
            "source_id": source_id,
            "record_count": len(records),
            "size_bytes": len(content.encode("utf-8")),
            "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
            "schema": "schemas/fixture.schema.json",
        })
    manifest = {
        "schema_version": "1.0.0",
        "snapshot_kind": "internal-production",
        "build_id": "20270101-fixture0000001",
        "generated_at": "2027-01-01T00:00:00Z",
        "publication_target": "internal",
        "public_export": False,
        "source_repository": {
            "repository": "cn-wanmei/GeoSite-GeoIP-Source",
            "commit_sha": "a" * 40,
        },
        "database_repository": {"commit_sha": "b" * 40},
        "sources": [
            {
                "source_id": source_id,
                "upstream_repository": repo,
                "upstream_commit": "c" * 40,
                "license": license_name,
                "license_scope": scope,
                "license_status": "approved",
                "license_evidence_url": f"https://example.invalid/{repo}/LICENSE",
                "future_source_field": {"tolerated": True},
            }
            for source_id, repo, license_name, scope in SOURCES
        ],
        "data_files": data_files,
        "counts": {"fixture": True},
        "excluded_from_client": [
            {"semantics": key, "record_count": count, "reason": "fixture"}
            for key, count in sorted(excluded.items())
        ],
        "generation": {"builder": "fixture"},
        "validation": {"status": "passed", "checks": ["fixture"]},
        "future_top_level_field": [1, 2, 3],
    }
    manifest_path = root / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest_path


def mutate_manifest(manifest_path: Path, mutator) -> None:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    mutator(manifest)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


class InternalSnapshotAdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.snapshot = self.root / "snapshot"
        self.manifest_path = build_snapshot(self.snapshot)
        self.output = self.root / "out"

    def build(self, output=None):
        return build_from_snapshot(self.manifest_path, output or self.output)

    def test_end_to_end_internal_outputs(self):
        summary = self.build()
        target = self.output / "internal" / "egern"
        self.assertEqual(summary["output_dir"], str(target))
        self.assertEqual(summary["excluded"],
                         {"asn-origin-prefix": 1, "country-metadata": 2})
        names = {str(p.relative_to(target)) for p in target.rglob("*") if p.is_file()}
        self.assertIn("geosite/google.domain_suffix_set.yaml", names)
        self.assertIn("geosite/github.domain_suffix_set.yaml", names)
        self.assertIn("geosite/github@cn.domain_suffix_set.yaml", names)
        self.assertIn("rir-country/US.ip_cidr_set.yaml", names)
        self.assertIn("network-registration-country/US.ip_cidr6_set.yaml", names)
        self.assertIn("asn-registration.asn_set.yaml", names)
        self.assertIn("asn-origin-metadata.asn_set.yaml", names)
        self.assertIn("INTERNAL_ONLY.txt", names)
        self.assertIn("snapshot-manifest.json", names)
        self.assertIn("internal-egern-manifest.json", names)
        # Excluded semantics and geoip_set never produce files.
        self.assertFalse(any("asn-origin/AS" in name for name in names))
        self.assertFalse(any("geoip_set" in name for name in names))
        for name in names:
            if name.endswith(".yaml"):
                self.assertNotIn("geoip_set",
                                 (target / name).read_text(encoding="utf-8"))
        base = (target / "geosite/github.domain_suffix_set.yaml").read_text()
        variant = (target / "geosite/github@cn.domain_suffix_set.yaml").read_text()
        self.assertIn("github.cn", base)
        self.assertIn("github.cn", variant)
        self.assertNotIn("github.com", variant)
        marker = (target / "INTERNAL_ONLY.txt").read_text(encoding="utf-8")
        self.assertIn("public_export=false", marker)
        self.assertIn("build_id=20270101-fixture0000001", marker)
        self.assertIn("geosite.v2fly.domain-list-community license=MIT", marker)
        self.assertIn("geoip.ipverse.as-ip-blocks license=CC0-1.0", marker)
        copied = json.loads((target / "snapshot-manifest.json").read_text())
        self.assertIs(copied["public_export"], False)
        product = json.loads((target / "internal-egern-manifest.json").read_text())
        self.assertIs(product["public_export"], False)
        self.assertIs(product["geoip_set_generated"], False)
        self.assertEqual(
            {e["semantics"]: e["record_count"]
             for e in product["excluded_from_client"]},
            {"asn-origin-prefix": 1, "country-metadata": 2})
        for entry in product["files"]:
            content = (target / entry["path"]).read_bytes()
            self.assertEqual(entry["sha256"], hashlib.sha256(content).hexdigest())
            self.assertEqual(entry["size_bytes"], len(content))
            self.assertGreater(entry["value_count"], 0)

    def test_deterministic_two_runs(self):
        first = self.root / "out1"
        second = self.root / "out2"
        self.build(first)
        self.build(second)

        def hashes(base):
            target = base / "internal" / "egern"
            return {str(p.relative_to(target)):
                    hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in sorted(target.rglob("*")) if p.is_file()}

        self.assertEqual(hashes(first), hashes(second))
        # Rebuilding over an existing output is also stable.
        before = hashes(first)
        self.build(first)
        self.assertEqual(hashes(first), before)

    def test_rejects_publication_paths(self):
        for name in ("dist", "public", "raw"):
            with self.subTest(name=name):
                with self.assertRaisesRegex(ValueError, "must not be written"):
                    self.build(self.root / name / "egern-out")
                self.assertFalse((self.root / name).exists())

    def test_manifest_public_export_true_rejected(self):
        mutate_manifest(self.manifest_path,
                        lambda m: m.__setitem__("public_export", True))
        with self.assertRaisesRegex(ValueError, "public_export=false"):
            self.build()

    def test_manifest_publication_target_public_rejected(self):
        mutate_manifest(self.manifest_path,
                        lambda m: m.__setitem__("publication_target", "public"))
        with self.assertRaisesRegex(ValueError, "publication_target=internal"):
            self.build()

    def test_unknown_and_unapproved_sources_rejected(self):
        def set_status(status):
            return lambda m: m["sources"][0].__setitem__("license_status", status)

        for status in ("review", "restricted", "blocked",
                       "approved-with-obligations"):
            with self.subTest(status=status):
                manifest_path = build_snapshot(self.root / f"snap-{status}")
                mutate_manifest(manifest_path, set_status(status))
                with self.assertRaisesRegex(ValueError, "license_status must be approved"):
                    build_from_snapshot(manifest_path, self.root / f"out-{status}")

        manifest_path = build_snapshot(self.root / "snap-unknown")
        mutate_manifest(manifest_path, lambda m: m["sources"].append({
            "source_id": "geosite.sing-geosite",
            "upstream_repository": "sing",
            "upstream_commit": "d" * 40,
            "license": "GPL-3.0",
            "license_status": "approved",
        }))
        with self.assertRaisesRegex(ValueError, "not in the internal allowlist"):
            build_from_snapshot(manifest_path, self.root / "out-unknown")

        manifest_path = build_snapshot(self.root / "snap-license")
        mutate_manifest(manifest_path,
                        lambda m: m["sources"][1].__setitem__("license", "MIT"))
        with self.assertRaisesRegex(ValueError, "license must be CC0-1.0"):
            build_from_snapshot(manifest_path, self.root / "out-license")

    def test_data_file_sha_mismatch_rejected(self):
        data = self.snapshot / "geosite" / "v2fly-canonical.jsonl"
        data.write_text(data.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "sha256 mismatch"):
            self.build()

    def test_null_source_id_only_for_auxiliary(self):
        # Auxiliary source-snapshots with source_id=null is accepted (fixture
        # default); a records file with source_id=null must still fail closed.
        def nullify_records(manifest):
            for entry in manifest["data_files"]:
                if entry["path"].endswith(".records.jsonl"):
                    entry["source_id"] = None
                    return

        mutate_manifest(self.manifest_path, nullify_records)
        with self.assertRaisesRegex(ValueError, "source_id=null must be auxiliary|ipverse, DB-IP or Loyalsoldier source"):
            self.build()

    def test_record_count_mismatch_rejected(self):
        mutate_manifest(
            self.manifest_path,
            lambda m: m["data_files"][0].__setitem__("record_count", 999))
        with self.assertRaisesRegex(ValueError, "record_count mismatch"):
            self.build()

    def test_internal_record_rejected_in_public_mode(self):
        record = geosite_record()
        with self.assertRaisesRegex(ValueError, "not approved for public export"):
            classify(record)  # default mode stays public
        with self.assertRaisesRegex(ValueError, "not approved for public export"):
            build_rule_sets([record])

    def test_record_public_export_true_rejected_internal(self):
        files = default_files()
        role, source_id, records = files["geosite/v2fly-canonical.jsonl"]
        records[0] = geosite_record(public_export_allowed=True)
        files["geosite/v2fly-canonical.jsonl"] = (role, source_id, records)
        manifest_path = build_snapshot(self.root / "snap-pub", files)
        with self.assertRaisesRegex(ValueError, "public_export_allowed=false"):
            build_from_snapshot(manifest_path, self.root / "out-pub")

    def test_canonical_review_snapshot_and_sing_family_rejected(self):
        for label, record in (
            ("review", geosite_record(source_snapshots=[{
                "source_id": "geosite.v2fly.domain-list-community",
                "license": "MIT", "license_status": "review"}])),
            ("sing", geosite_record(source_family="sing-geosite")),
        ):
            with self.subTest(label=label):
                files = default_files()
                role, source_id, records = files["geosite/v2fly-canonical.jsonl"]
                records[0] = record
                files["geosite/v2fly-canonical.jsonl"] = (role, source_id, records)
                manifest_path = build_snapshot(self.root / f"snap-{label}", files)
                with self.assertRaises(ValueError):
                    build_from_snapshot(manifest_path, self.root / f"out-{label}")

    def test_geoip_set_semantics_rejected_internal(self):
        # Task 4: ip-geolocation-country is allowed only as DB-IP
        # ip-prefix records (geoip-country category). A geoip-country
        # dataset_kind, or geolocation semantics from an ipverse
        # source, still fails closed -- registration data must never
        # be relabelled as geolocation, and no geoip_set is made.
        for label, record in (
                ("kind", geoip_record(
                    "geoip-country", "ip-geolocation-country",
                    "geo-file-1", country_code="US")),
                ("source", geoip_record(
                    "ip-prefix", "ip-geolocation-country", "geo-file-1",
                    prefix="192.0.2.0/24", address_family=4,
                    country_code="US"))):
            with self.subTest(label=label):
                files = default_files()
                role, source_id, records = files[
                    "geoip/geo-ip-blocks.records.jsonl"]
                records = list(records) + [record]
                files["geoip/geo-ip-blocks.records.jsonl"] = (
                    role, source_id, records)
                manifest_path = build_snapshot(
                    self.root / f"snap-geoip-{label}", files)
                with self.assertRaisesRegex(
                        ValueError,
                        "unsupported internal record dataset_kind|"
                        "DB-IP source only"):
                    build_from_snapshot(
                        manifest_path, self.root / f"out-geoip-{label}")

    def test_dangling_source_file_id_rejected(self):
        files = default_files()
        role, source_id, records = files["geoip/country-ip-blocks.records.jsonl"]
        records[0] = geoip_record(
            "ip-prefix", "rir-delegated-country", "no-such-file",
            prefix="192.0.2.0/24", address_family=4, country_code="US")
        files["geoip/country-ip-blocks.records.jsonl"] = (role, source_id, records)
        manifest_path = build_snapshot(self.root / "snap-dangling", files)
        with self.assertRaisesRegex(ValueError, "unknown source_file_id"):
            build_from_snapshot(manifest_path, self.root / "out-dangling")

    def test_excluded_count_mismatch_rejected(self):
        def bump(manifest):
            for entry in manifest["excluded_from_client"]:
                if entry["semantics"] == "asn-origin-prefix":
                    entry["record_count"] = 528156

        mutate_manifest(self.manifest_path, bump)
        with self.assertRaisesRegex(ValueError, "excluded count mismatch"):
            self.build()

    def test_failure_preserves_previous_output(self):
        self.build()
        target = self.output / "internal" / "egern"
        before = {str(p.relative_to(target)): p.read_bytes()
                  for p in target.rglob("*") if p.is_file()}
        mutate_manifest(self.manifest_path,
                        lambda m: m.__setitem__("public_export", True))
        with self.assertRaises(ValueError):
            self.build()
        after = {str(p.relative_to(target)): p.read_bytes()
                 for p in target.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "tools" / "generate_egern_rules.py"), *args],
            capture_output=True, text=True)

    def test_generate_cli_internal_requires_manifest(self):
        result = self.run_cli(
            "--mode", "internal",
            "--input", str(self.snapshot / "geosite" / "v2fly-canonical.jsonl"),
            "--output-dir", str(self.root / "cli-out"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--snapshot-manifest", result.stderr)

    def test_generate_cli_internal_end_to_end_and_sha_gate(self):
        input_path = self.snapshot / "geosite" / "v2fly-canonical.jsonl"
        result = self.run_cli(
            "--mode", "internal",
            "--snapshot-manifest", str(self.manifest_path),
            "--input", str(input_path),
            "--output-dir", str(self.root / "cli-out"))
        self.assertEqual(result.returncode, 0, result.stderr)
        target = self.root / "cli-out" / "internal" / "egern"
        self.assertTrue((target / "INTERNAL_ONLY.txt").is_file())
        self.assertTrue((target / "geosite" / "google.domain_suffix_set.yaml").is_file())

        tampered = self.root / "tampered.jsonl"
        tampered.write_text(input_path.read_text(encoding="utf-8") + "\n",
                            encoding="utf-8")
        result = self.run_cli(
            "--mode", "internal",
            "--snapshot-manifest", str(self.manifest_path),
            "--input", str(tampered),
            "--output-dir", str(self.root / "cli-out2"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("sha256 does not match", result.stderr)

    def test_generate_cli_public_default_rejects_internal_record(self):
        result = self.run_cli(
            "--input", str(self.snapshot / "geosite" / "v2fly-canonical.jsonl"),
            "--output-dir", str(self.root / "cli-public"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("not approved for public export", result.stderr)


if __name__ == "__main__":
    unittest.main()
