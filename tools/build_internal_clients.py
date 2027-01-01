#!/usr/bin/env python3
"""Build internal-only Mihomo / sing-box / Egern products (stage 3).

Input is exclusively the approved internal-production snapshot
(v2fly MIT + ipverse CC0-1.0) through the shared gate layer in
internal_snapshot.py. Merged/review snapshots (containing sing data)
are rejected fail-closed; no client product, attribution or report may
contain sing review data. Output lands in <output>/internal/<client>/
with INTERNAL_ONLY.txt, product-manifest.json, unsupported-report.json
and attribution sidecars. Public export stays closed; there is no
force/skip flag.

Pinned tools (official-docs review 2027-01-01): Mihomo v1.19.36
(convert-ruleset for .mrs), sing-box v1.14.13 (rule-set compile for
.srs, source version=1). A mismatched tool version refuses to build;
--no-binary explicitly records binary products as not generated.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geosite_dat import compile_geosite_dat, geosite_entries, plain_mirror  # noqa: E402
from internal_snapshot import (  # noqa: E402
    attribution_header,
    load_snapshot_ir,
    resolve_client_output_dir,
    sha256_file,
    unsupported_entries,
    verify_accounting,
    write_client_outputs,
)

MIHOMO_PIN = "v1.19.36"
SING_BOX_PIN = "1.14.13"
DOMAIN_MATCHERS = ("domain", "domain_suffix", "domain_keyword", "domain_regex")


def _namespaces(ir: dict[str, Any]) -> list[str]:
    return sorted({ns for ns, _m in ir["grouped"]})


def _values(ir: dict[str, Any], namespace: str, matcher: str) -> list[str]:
    return sorted(ir["grouped"].get((namespace, matcher), set()))


def _license_files(ir: dict[str, Any]) -> dict[str, bytes]:
    root = Path(ir["snapshot_root"]) / "licenses"
    if not root.is_dir():
        return {}
    return {p.name: p.read_bytes() for p in sorted(root.iterdir()) if p.is_file()}


def _accounting(ir, unsupported_records, rendered_records):
    return {
        "input_records": ir["total_records"],
        "rendered_records": rendered_records,
        "unsupported_records": unsupported_records,
        "excluded_records": sum(int(v) for v in ir["excluded"].values()),
        "excluded": {k: int(ir["excluded"].get(k, 0))
                     for k in ("asn-origin-prefix", "country-metadata")},
    }


def _tool_info(binary: Path | None, pin: str, version_args: list[str],
               ) -> dict[str, Any]:
    if binary is None:
        return {"binary": None, "pinned_version": pin,
                "binary_products": "not-generated (--no-binary)"}
    out = subprocess.run([str(binary), *version_args], capture_output=True,
                         text=True, timeout=60)
    version_text = (out.stdout + out.stderr).strip().splitlines()
    first = version_text[0] if version_text else ""
    if pin.lstrip("v") not in first:
        raise ValueError(
            f"tool version mismatch: pinned {pin}, got {first!r} from {binary}")
    return {"binary": binary.name, "pinned_version": pin,
            "version_output": first, "sha256": sha256_file(binary),
            "binary_products": "generated"}


def _run_parallel(jobs: list[list[str]]) -> None:
    def run(cmd: list[str]) -> None:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if result.returncode != 0:
            raise ValueError(
                f"tool failed ({' '.join(cmd[:4])}...): "
                f"{(result.stderr or result.stdout).strip()[:500]}")
    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(run, jobs))


# ---------------------------------------------------------------------------
# Mihomo (3.1): classical YAML main product + domain/ipcidr YAML/.mrs derived
# ---------------------------------------------------------------------------

_MIHOMO_CLASSICAL = {
    "domain": "DOMAIN", "domain_suffix": "DOMAIN-SUFFIX",
    "domain_keyword": "DOMAIN-KEYWORD", "domain_regex": "DOMAIN-REGEX",
}


def render_mihomo(ir: dict[str, Any]) -> tuple[dict[str, bytes], dict[str, Any]]:
    header = attribution_header(ir["manifest"])
    files: dict[str, bytes] = {}
    meta: dict[str, dict[str, Any]] = {}
    derived_jobs: list[tuple[str, str, str]] = []  # (behavior, yaml name, mrs name)
    for namespace in _namespaces(ir):
        lines: list[str] = []
        composition: dict[str, int] = {}
        for matcher in DOMAIN_MATCHERS:
            values = _values(ir, namespace, matcher)
            composition[matcher] = len(values)
            for value in values:
                line = f"{_MIHOMO_CLASSICAL[matcher]},{value}"
                # Quote when the value itself contains a comma (regex
                # quantifiers) or YAML-significant characters; verified
                # against mihomo v1.19.36 -t (all 163 unique regex pass).
                if matcher == "domain_regex" or "," in value or "#" in value:
                    line = json.dumps(line, ensure_ascii=False)
                lines.append(f"  - {line}")
        for matcher, rule in (("ip_cidr4", "IP-CIDR"), ("ip_cidr6", "IP-CIDR6")):
            values = _values(ir, namespace, matcher)
            composition[matcher] = len(values)
            lines.extend(f"  - {rule},{v},no-resolve" for v in values)
        asn_values = _values(ir, namespace, "asn")
        composition["asn"] = len(asn_values)
        # IP-ASN resolves through the client's ASN mmdb at runtime.
        lines.extend(f"  - IP-ASN,{v}" for v in sorted(asn_values, key=int))
        if not lines:
            continue
        name = f"{namespace}.yaml"
        files[name] = (header + "payload:\n" + "\n".join(lines) + "\n").encode()
        meta[name] = {"namespace": namespace, "format": "classical-yaml",
                      "value_count": len(lines),
                      "matcher_composition": composition,
                      "lossy_derived": False, "attribution": "header+sidecar"}
        # Derived domain/ipcidr products (subset only, lossy registered).
        if namespace.startswith("geosite/"):
            derived = [f"  - {json.dumps(v)}"
                       for v in _values(ir, namespace, "domain")]
            derived += [f"  - {json.dumps('+.' + v)}"
                        for v in _values(ir, namespace, "domain_suffix")]
            lossy = composition["domain_keyword"] + composition["domain_regex"]
            if derived:
                dname = f"{namespace}.domain.yaml"
                files[dname] = (header + "payload:\n"
                                + "\n".join(derived) + "\n").encode()
                meta[dname] = {"namespace": namespace, "format": "domain-yaml",
                               "value_count": len(derived),
                               "lossy_derived": bool(lossy),
                               "lossy_missing_values": lossy,
                               "attribution": "header+sidecar"}
                derived_jobs.append(("domain", dname,
                                     f"{namespace}.domain.mrs"))
        elif namespace.startswith(("rir-country/",
                                   "network-registration-country/")):
            cidrs = _values(ir, namespace, "ip_cidr4") \
                + _values(ir, namespace, "ip_cidr6")
            if cidrs:
                dname = f"{namespace}.ipcidr.yaml"
                files[dname] = (header + "payload:\n" + "\n".join(
                    f"  - {json.dumps(v)}" for v in cidrs) + "\n").encode()
                meta[dname] = {"namespace": namespace, "format": "ipcidr-yaml",
                               "value_count": len(cidrs),
                               "lossy_derived": True,
                               "lossy_missing_values": 0,
                               "lossy_note": "no-resolve equivalence not "
                                             "officially documented",
                               "attribution": "header+sidecar"}
                derived_jobs.append(("ipcidr", dname,
                                     f"{namespace}.ipcidr.mrs"))
    return files, {"meta": meta, "derived_jobs": derived_jobs}


def build_mihomo(ir, output_dir: Path, binary: Path | None) -> dict[str, Any]:
    tool = _tool_info(binary, MIHOMO_PIN, ["-v"])
    entries, unsupported_records, rendered = unsupported_entries(
        "mihomo-classical", ir)
    derived_entries, _u, _r = unsupported_entries("mihomo-derived-mrs", ir)
    entries = entries + [{**e, "derived_scope": "mihomo-derived-mrs"}
                         for e in derived_entries
                         if e["capability_status"] == "derived-lossy"
                         or e["matcher"] == "asn"]
    entries.sort(key=lambda e: (e["namespace"] or "", e["matcher"]))
    verify_accounting(ir, unsupported_records, rendered)
    files, extra = render_mihomo(ir)
    meta = extra["meta"]
    # Hybrid scheme (user decision 2027-01-01): compiled geosite.dat
    # with all approved categories + transparent text mirror.
    dat = compile_geosite_dat(ir)
    entries_by_label = geosite_entries(ir)
    dat_values = sum(len(v) for v in entries_by_label.values())
    files["geosite.dat"] = dat
    meta["geosite.dat"] = {
        "namespace": "geosite", "format": "geosite-dat",
        "value_count": dat_values, "category_count": len(entries_by_label),
        "lossy_derived": False, "attribution": "sidecar"}
    files["geosite.dat.sha256sum"] = (
        f"{hashlib.sha256(dat).hexdigest()}  geosite.dat\n").encode()
    meta["geosite.dat.sha256sum"] = {
        "namespace": "geosite", "format": "sha256sum", "value_count": 0,
        "lossy_derived": False, "attribution": "sidecar"}
    files["mirror/geosite-plain.txt"] = plain_mirror(ir).encode()
    meta["mirror/geosite-plain.txt"] = {
        "namespace": "geosite", "format": "plain-mirror",
        "value_count": dat_values, "lossy_derived": False,
        "attribution": "sidecar",
        "note": "transparent mirror only, not a distribution format"}
    if binary is not None:
        with tempfile.TemporaryDirectory(prefix="mihomo-mrs-") as tmp:
            tmp_path = Path(tmp)
            jobs = []
            for behavior, yaml_name, mrs_name in extra["derived_jobs"]:
                src = tmp_path / yaml_name
                src.parent.mkdir(parents=True, exist_ok=True)
                src.write_bytes(files[yaml_name])
                jobs.append([str(binary), "convert-ruleset", behavior, "yaml",
                             str(src), str(tmp_path / mrs_name)])
            _run_parallel(jobs)
            for behavior, yaml_name, mrs_name in extra["derived_jobs"]:
                files[mrs_name] = (tmp_path / mrs_name).read_bytes()
                meta[mrs_name] = {
                    "namespace": meta[yaml_name]["namespace"],
                    "format": f"{behavior}-mrs",
                    "value_count": meta[yaml_name]["value_count"],
                    "lossy_derived": meta[yaml_name]["lossy_derived"],
                    "lossy_missing_values":
                        meta[yaml_name].get("lossy_missing_values", 0),
                    "attribution": "sidecar"}
    target = write_client_outputs(
        output_dir, "mihomo", files, meta, ir["manifest"], ir["manifest_raw"],
        entries, _accounting(ir, unsupported_records, rendered),
        tool_info=tool, license_files=_license_files(ir))
    return {"client": "mihomo", "output_dir": str(target),
            "file_count": len(files),
            "total_values": sum(m["value_count"] for m in meta.values())}


# ---------------------------------------------------------------------------
# sing-box (3.2): JSON version=1 + .srs; ASN unsupported-report
# ---------------------------------------------------------------------------

def render_sing_box(ir: dict[str, Any]) -> tuple[dict[str, bytes], dict]:
    files: dict[str, bytes] = {}
    meta: dict[str, dict[str, Any]] = {}
    for namespace in _namespaces(ir):
        if _values(ir, namespace, "asn"):
            continue  # no ASN field: unsupported-report, no file
        rules: list[dict[str, Any]] = []
        domain_rule = {m: _values(ir, namespace, m) for m in DOMAIN_MATCHERS
                       if _values(ir, namespace, m)}
        # domain_suffix values carry NO leading dot: bare value matches
        # itself + subdomains; ".cn" would match subdomains only.
        if domain_rule:
            rules.append(domain_rule)
        cidrs = _values(ir, namespace, "ip_cidr4") \
            + _values(ir, namespace, "ip_cidr6")
        if cidrs:
            rules.append({"ip_cidr": cidrs})
        if not rules:
            continue
        document = {"version": 1, "rules": rules}
        name = f"{namespace}.json"
        files[name] = (json.dumps(document, ensure_ascii=False, indent=2,
                                  sort_keys=True) + "\n").encode()
        meta[name] = {"namespace": namespace, "format": "source-json-v1",
                      "value_count": sum(len(v) for r in rules
                                         for v in r.values()),
                      "lossy_derived": False, "attribution": "sidecar"}
    return files, meta


def build_sing_box(ir, output_dir: Path, binary: Path | None) -> dict[str, Any]:
    tool = _tool_info(binary, SING_BOX_PIN, ["version"])
    entries, unsupported_records, rendered = unsupported_entries("sing-box", ir)
    verify_accounting(ir, unsupported_records, rendered)
    files, meta = render_sing_box(ir)
    if binary is not None:
        with tempfile.TemporaryDirectory(prefix="sing-box-srs-") as tmp:
            tmp_path = Path(tmp)
            jobs = []
            for name in sorted(files):
                src = tmp_path / name
                src.parent.mkdir(parents=True, exist_ok=True)
                src.write_bytes(files[name])
                jobs.append([str(binary), "rule-set", "compile",
                             "--output", str(tmp_path / (name[:-5] + ".srs")),
                             str(src)])
            _run_parallel(jobs)
            for name in sorted(list(files)):
                srs_name = name[:-5] + ".srs"
                files[srs_name] = (tmp_path / srs_name).read_bytes()
                meta[srs_name] = {**meta[name], "format": "binary-srs"}
    target = write_client_outputs(
        output_dir, "sing-box", files, meta, ir["manifest"], ir["manifest_raw"],
        entries, _accounting(ir, unsupported_records, rendered),
        tool_info=tool, license_files=_license_files(ir))
    return {"client": "sing-box", "output_dir": str(target),
            "file_count": len(files),
            "total_values": sum(m["value_count"] for m in meta.values())}


# ---------------------------------------------------------------------------
# Egern (3.3): shared-layer alignment; YAML bytes unchanged from stage 1,
# attribution via sidecar only (official docs do not document the *_set
# file format or comment tolerance; status stays research).
# ---------------------------------------------------------------------------

_EGERN_FIELDS = {
    "domain": "domain_set", "domain_suffix": "domain_suffix_set",
    "domain_keyword": "domain_keyword_set",
    "domain_regex": "domain_regex_set",
    "ip_cidr4": "ip_cidr_set", "ip_cidr6": "ip_cidr6_set",
    "asn": "asn_set",
}


def render_egern(ir: dict[str, Any]) -> tuple[dict[str, bytes], dict]:
    files: dict[str, bytes] = {}
    meta: dict[str, dict[str, Any]] = {}
    for (namespace, matcher), values in sorted(ir["grouped"].items()):
        field = _EGERN_FIELDS[matcher]
        rendered = sorted(f"AS{v}" if matcher == "asn" else v for v in values)
        lines = [f"{field}:"] + [f"  - {json.dumps(v, ensure_ascii=False)}"
                                 for v in rendered]
        name = f"{namespace}.{field}.yaml"
        files[name] = ("\n".join(lines) + "\n").encode()
        meta[name] = {"namespace": namespace, "format": "egern-yaml-research",
                      "matcher": matcher, "value_count": len(rendered),
                      "lossy_derived": False, "attribution": "sidecar"}
    return files, meta


def build_egern(ir, output_dir: Path) -> dict[str, Any]:
    entries, unsupported_records, rendered = unsupported_entries("egern", ir)
    verify_accounting(ir, unsupported_records, rendered)
    files, meta = render_egern(ir)
    legacy = {
        "schema_version": "1.0.0", "kind": "internal-egern-output",
        "public_export": False, "publication_target": "internal",
        "build_id": ir["manifest"]["build_id"],
        "snapshot_generated_at": ir["manifest"]["generated_at"],
        "snapshot_manifest_sha256":
            hashlib.sha256(ir["manifest_raw"]).hexdigest(),
        "file_count": len(files),
        "total_values": sum(m["value_count"] for m in meta.values()),
        "geoip_set_generated": False,
        "excluded_from_client": [
            {"semantics": k, "record_count": int(ir["excluded"].get(k, 0))}
            for k in ("asn-origin-prefix", "country-metadata")],
        "files": [{"path": name, "value_count": meta[name]["value_count"],
                   "size_bytes": len(files[name]),
                   "sha256": hashlib.sha256(files[name]).hexdigest()}
                  for name in sorted(files)],
    }
    target = write_client_outputs(
        output_dir, "egern", files, meta, ir["manifest"], ir["manifest_raw"],
        entries, _accounting(ir, unsupported_records, rendered),
        tool_info={"binary": None, "pinned_version": "2.22.0 (App, research)",
                   "binary_products": "none (no desktop kernel)"},
        license_files=_license_files(ir),
        extra_files={"internal-egern-manifest.json": (
            json.dumps(legacy, ensure_ascii=False, indent=2, sort_keys=True)
            + "\n").encode()})
    return {"client": "egern", "output_dir": str(target),
            "file_count": len(files),
            "total_values": legacy["total_values"]}


def build_clients(manifest_path: Path, output_dir: Path,
                  clients: list[str], mihomo_bin: Path | None = None,
                  sing_box_bin: Path | None = None,
                  snapshot_root: Path | None = None) -> list[dict[str, Any]]:
    for client in clients:
        resolve_client_output_dir(output_dir, client)  # refuse early
    ir = load_snapshot_ir(manifest_path, snapshot_root=snapshot_root)
    results = []
    for client in clients:
        if client == "mihomo":
            results.append(build_mihomo(ir, output_dir, mihomo_bin))
        elif client == "sing-box":
            results.append(build_sing_box(ir, output_dir, sing_box_bin))
        elif client == "egern":
            results.append(build_egern(ir, output_dir))
        else:
            raise ValueError(f"unknown client: {client}")
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot-manifest", type=Path, required=True)
    parser.add_argument("--snapshot-root", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--client", action="append",
                        choices=["mihomo", "sing-box", "egern"],
                        help="repeatable; default all three")
    parser.add_argument("--mihomo-bin", type=Path, default=None)
    parser.add_argument("--sing-box-bin", type=Path, default=None)
    parser.add_argument("--no-binary", action="store_true",
                        help="explicitly skip .mrs/.srs (recorded in manifest)")
    args = parser.parse_args(argv)
    clients = args.client or ["mihomo", "sing-box", "egern"]
    if not args.no_binary:
        if "mihomo" in clients and args.mihomo_bin is None:
            parser.error("--mihomo-bin is required (pinned "
                         f"{MIHOMO_PIN}) or pass --no-binary")
        if "sing-box" in clients and args.sing_box_bin is None:
            parser.error("--sing-box-bin is required (pinned "
                         f"v{SING_BOX_PIN}) or pass --no-binary")
    results = build_clients(
        args.snapshot_manifest, args.output_dir, clients,
        mihomo_bin=None if args.no_binary else args.mihomo_bin,
        sing_box_bin=None if args.no_binary else args.sing_box_bin,
        snapshot_root=args.snapshot_root)
    for result in results:
        print(f"{result['client']}: {result['file_count']} files, "
              f"{result['total_values']} values in {result['output_dir']}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
