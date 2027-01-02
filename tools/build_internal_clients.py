#!/usr/bin/env python3
"""Build internal-only client products (stages 3-4).

Stage 3: Mihomo / sing-box / Egern. Stage 4: Surge / Shadowrocket /
Quantumult X / Loon (research, no desktop kernel; domain_regex
unsupported-report) and V2Ray / Xray (routing JSON fragments +
geosite.dat, real-parse verified against pinned cores; ASN
unsupported-report). See docs/STAGE4_INTERNAL_ADAPTERS.md.
geoip.dat (task 5, user-approved 2027-01-02, docs/GEOIP_DAT.md):
Mihomo/V2Ray/Xray additionally carry geoip.dat + .sha256sum beside
geosite.dat, containing only DB-IP geoip-country categories
(CC BY 4.0); rir-country registration and geoip-service sets are
never written into it, and snapshots without the DB-IP source
produce no geoip.dat at all. iOS
deepening (2027-01-02, docs/IOS_ADAPTER_DEEPENING.md): Surge
DOMAIN-SET derived product (lossy-registered, separate paths) and
fail-closed .list line-shape validation; Loon reference template
corrected to the officially documented form. Shadowrocket line
forms follow the user's real-device format sample (2027-01-02;
DOMAIN/DOMAIN-SUFFIX/DOMAIN-KEYWORD, IP-CIDR/IP-ASN + no-resolve,
no policy field; IP-CIDR6 + no-resolve per public community
rule-set convention, no official docs) and Quantumult X passed
the user's real-device check the same day; both stay
research-native (no full device matrix).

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
import ipaddress
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geoip_dat import compile_geoip_dat, geoip_entries  # noqa: E402
from geosite_dat import compile_geosite_dat, geosite_entries, plain_mirror  # noqa: E402
from internal_snapshot import (  # noqa: E402
    CAPABILITY_MATRIX,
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


def _add_geoip_dat(files: dict[str, bytes], meta: dict[str, Any],
                   ir: dict[str, Any]) -> None:
    """geoip.dat + sidecar from DB-IP geoip-country only.

    No geoip-country namespace (snapshot predating DB-IP) means no
    file: an empty/orphan geoip.dat must never ship.  The dat is a
    duplicate-format product like geosite.dat, so it does not change
    rendered/unsupported record accounting.
    """
    entries = geoip_entries(ir)
    if not entries:
        return
    dat = compile_geoip_dat(ir)
    files["geoip.dat"] = dat
    meta["geoip.dat"] = {
        "namespace": "geoip-country", "format": "geoip-dat",
        "value_count": sum(len(v) for v in entries.values()),
        "category_count": len(entries),
        "lossy_derived": False, "attribution": "sidecar",
        "source": "DB-IP Country Lite", "license": "CC-BY-4.0",
        "attribution_text":
            "IP Geolocation by DB-IP \u2014 https://db-ip.com",
        "note": "DB-IP IP geolocation country only; no rir-country "
                "registration, no geoip-service, no private/lan"}
    files["geoip.dat.sha256sum"] = (
        f"{hashlib.sha256(dat).hexdigest()}  geoip.dat\n").encode()
    meta["geoip.dat.sha256sum"] = {
        "namespace": "geoip-country", "format": "sha256sum",
        "value_count": 0, "lossy_derived": False,
        "attribution": "sidecar"}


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
        elif namespace.startswith(("rir-country/", "geoip-country/",
                                   "geoip-service/",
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
    _add_geoip_dat(files, meta, ir)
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


# ---------------------------------------------------------------------------
# Stage 4 list clients: Surge / Shadowrocket / Loon (.list, no policy
# field; policy comes from the RULE-SET / remote-rule reference) and
# Quantumult X (host-*/ip6-cidr/ip-asn with a placeholder policy field
# that filter_remote force-policy must override). Official-docs review
# 2027-01-01 (docs/STAGE4_INTERNAL_ADAPTERS.md): none of the four
# documents a domain-regex rule type, so domain_regex records are
# unsupported-report and never rendered or silently dropped. No
# desktop kernel exists for these iOS clients here, so all rendered
# matchers stay research-native until real-device verification.
# ---------------------------------------------------------------------------

_LIST_RULES = {
    "domain": "DOMAIN", "domain_suffix": "DOMAIN-SUFFIX",
    "domain_keyword": "DOMAIN-KEYWORD",
    "ip_cidr4": "IP-CIDR", "ip_cidr6": "IP-CIDR6", "asn": "IP-ASN",
}
_QX_RULES = {
    "domain": "host", "domain_suffix": "host-suffix",
    "domain_keyword": "host-keyword",
    "ip_cidr4": "ip-cidr", "ip_cidr6": "ip6-cidr", "asn": "ip-asn",
}
# Placeholder only: Quantumult X filter lines carry a policy field;
# the reference must set force-policy to the user's real policy,
# which per the official sample overrides the file policy.
QX_PLACEHOLDER_POLICY = "proxy"

STAGE4_PINS = {
    "surge": "iOS 6.1.1 / Mac 6.13.1 (research, no desktop kernel)",
    "shadowrocket": "2.2.94 (user real-device format sample "
                      "2027-01-02; IP-CIDR6 community convention, "
                      "no official syntax docs; research)",
    "quantumult-x": "1.9.1 (official sample verified 2027-01-02; "
                       "distributed as quantumultx/; user "
                       "real-device check passed 2027-01-02, "
                       "full matrix pending, not tested)",
    "loon": "3.5.5 (research, no desktop kernel)",
    "v2ray": "v5.57.2 (real-parse verified, config test)",
    "xray": "v26.12.31 (real-parse verified, config test)",
}


# Fail-closed line-shape validation (official-docs review 2027-01-02;
# docs/IOS_ADAPTER_DEEPENING.md). Surge documents that invalid lines in
# a RULE-SET / DOMAIN-SET file are skipped with a warning; that must
# never become a silent data-loss channel, so every rendered value is
# shape-checked here and an invalid value fails the build instead of
# relying on the client to skip it. The same checks guard the other
# list clients, whose comment/line tolerance is not fully documented.
_DOMAIN_VALUE_RE = re.compile(r"^[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)*$")
_ASN_VALUE_RE = re.compile(r"^(0|[1-9][0-9]*)$")


def validate_list_value(matcher: str, value: str) -> None:
    """Raise ValueError unless value can be rendered losslessly."""
    if not isinstance(value, str) or not value:
        raise ValueError(f"{matcher} value must be a non-empty string")
    if any(c.isspace() or ord(c) < 0x20 or ord(c) == 0x7f
           for c in value) or "," in value:
        raise ValueError(
            f"{matcher} value contains whitespace/comma/control "
            f"characters and cannot be rendered in a .list line: "
            f"{value!r}")
    if matcher in ("domain", "domain_suffix"):
        # Canonical values carry no leading dot; the DOMAIN-SET
        # renderer adds it for suffix semantics itself.
        if not _DOMAIN_VALUE_RE.match(value):
            raise ValueError(
                f"{matcher} value is not a canonical hostname "
                f"(no leading/trailing dot, dot-separated labels): "
                f"{value!r}")
    elif matcher in ("ip_cidr4", "ip_cidr6"):
        try:
            network = ipaddress.ip_network(value, strict=True)
        except ValueError as exc:
            raise ValueError(
                f"{matcher} value is not a canonical CIDR: {value!r}"
            ) from exc
        if network.version != (4 if matcher == "ip_cidr4" else 6):
            raise ValueError(
                f"{matcher} value has the wrong address family: "
                f"{value!r}")
    elif matcher == "asn":
        if not _ASN_VALUE_RE.match(value) or int(value) > 4294967295:
            raise ValueError(
                f"asn value is not a bare decimal ASN: {value!r}")
    elif matcher != "domain_keyword":
        raise ValueError(f"unknown list matcher: {matcher}")


def _validate_rendered_line(line: str) -> None:
    # FINAL / pre-matching must not enter a Surge rule set (official
    # manual), and extended-matching is never generated: one marked
    # domain line would widen matching (TLS SNI / HTTP Host) for the
    # whole set, so it stays an explicit user decision, documented in
    # the reference template only.
    fields = line.split(",")
    if fields[0] == "FINAL" or "pre-matching" in fields \
            or "extended-matching" in fields:
        raise ValueError(f"forbidden token in rendered .list line: {line!r}")


def render_surge_domain_set(ir: dict[str, Any],
                            ) -> tuple[dict[str, bytes], dict]:
    """Surge DOMAIN-SET derived product (research, lossy-registered).

    Official manual (2027-01-02): a DOMAIN-SET file is a plain
    hostname list; a bare line matches exactly (DOMAIN), a
    leading-dot line matches the domain itself plus all subdomains
    (DOMAIN-SUFFIX); # and // lines are comments. The same URL/file
    must not serve as both RULE-SET and DOMAIN-SET in one profile,
    so derived files live under surge-domain-set/, strictly separate
    from the RULE-SET .list paths. keyword/regex/IP/ASN cannot be
    expressed: they stay in the RULE-SET main product and are
    counted per namespace (matcher_composition /
    lossy_missing_values) plus derived-lossy unsupported entries;
    derived values never enter main-product record accounting.
    """
    header = attribution_header(ir["manifest"])
    files: dict[str, bytes] = {}
    meta: dict[str, dict[str, Any]] = {}
    for namespace in _namespaces(ir):
        if not namespace.startswith("geosite/"):
            continue
        composition = {matcher: len(_values(ir, namespace, matcher))
                       for matcher in ("domain", "domain_suffix",
                                       "domain_keyword", "domain_regex",
                                       "ip_cidr4", "ip_cidr6", "asn")}
        lines: list[str] = []
        for value in _values(ir, namespace, "domain"):
            validate_list_value("domain", value)
            lines.append(value)
        for value in _values(ir, namespace, "domain_suffix"):
            validate_list_value("domain_suffix", value)
            lines.append("." + value)
        if not lines:
            continue  # nothing expressible; lossy entries still count it
        missing = sum(composition[m] for m in
                      ("domain_keyword", "domain_regex",
                       "ip_cidr4", "ip_cidr6", "asn"))
        name = f"surge-domain-set/{namespace}.txt"
        files[name] = (header + "\n".join(lines) + "\n").encode()
        meta[name] = {"namespace": namespace,
                      "format": "surge-domain-set-research",
                      "value_count": len(lines),
                      "matcher_composition": composition,
                      "lossy_derived": bool(missing),
                      "lossy_missing_values": missing,
                      "derived_scope": "surge-domain-set",
                      "attribution": "header+sidecar"}
    return files, meta


def render_list_client(ir: dict[str, Any], client: str,
                       ) -> tuple[dict[str, bytes], dict]:
    """Surge/Shadowrocket/Loon .list or Quantumult X filter list."""
    header = attribution_header(ir["manifest"])
    rules = _QX_RULES if client == "quantumult-x" else _LIST_RULES
    files: dict[str, bytes] = {}
    meta: dict[str, dict[str, Any]] = {}
    for namespace in _namespaces(ir):
        lines: list[str] = []
        composition: dict[str, int] = {}
        for matcher in ("domain", "domain_suffix", "domain_keyword",
                        "ip_cidr4", "ip_cidr6", "asn"):
            values = _values(ir, namespace, matcher)
            composition[matcher] = len(values)
            ordered = sorted(values, key=int) if matcher == "asn" else values
            for value in ordered:
                validate_list_value(matcher, value)
                if client == "quantumult-x":
                    # Official sample has no no-resolve form; IP rules
                    # may trigger resolution (documented semantic
                    # difference, real-device check pending).
                    # Spacing aligned to the official sample
                    # (crossutility/Quantumult-X filter.snippet /
                    # sample.conf v1.9.0 build 973, rechecked
                    # 2027-01-02): "host-suffix, example.com, proxy".
                    lines.append(f"{rules[matcher]}, {value}, "
                                 f"{QX_PLACEHOLDER_POLICY}")
                elif matcher in ("ip_cidr4", "ip_cidr6") or (
                        client == "shadowrocket" and matcher == "asn"):
                    # Shadowrocket user real-device sample
                    # (2027-01-02): IP-CIDR/IP-ASN lines carry
                    # no-resolve and no policy field, e.g.
                    # IP-ASN,20473,no-resolve. IP-CIDR6 follows
                    # the same shape (community convention).
                    lines.append(f"{rules[matcher]},{value},no-resolve")
                else:
                    lines.append(f"{rules[matcher]},{value}")
                _validate_rendered_line(lines[-1])
        composition["domain_regex"] = len(
            _values(ir, namespace, "domain_regex"))
        name = f"{namespace}.list"
        files[name] = (header + "\n".join(lines)
                       + ("\n" if lines else "")).encode()
        meta[name] = {"namespace": namespace,
                      "format": f"{client}-list-research",
                      "value_count": len(lines),
                      "matcher_composition": composition,
                      "lossy_derived": False,
                      "attribution": "header+sidecar"}
    return files, meta


def build_list_client(ir, output_dir: Path, client: str) -> dict[str, Any]:
    entries, unsupported_records, rendered = unsupported_entries(client, ir)
    verify_accounting(ir, unsupported_records, rendered)
    files, meta = render_list_client(ir, client)
    derived_files = 0
    derived_values = 0
    derived_matrices = None
    if client == "surge":
        # DOMAIN-SET derived product: derived-lossy entries are
        # registered with derived_scope (like mihomo-derived-mrs) and
        # never change main-product accounting above.
        derived, derived_meta = render_surge_domain_set(ir)
        files.update(derived)
        meta.update(derived_meta)
        derived_files = len(derived)
        derived_values = sum(m["value_count"]
                             for m in derived_meta.values())
        derived_entries, _u, _r = unsupported_entries(
            "surge-domain-set", ir)
        entries = entries + [
            {**e, "derived_scope": "surge-domain-set"}
            for e in derived_entries
            if e["capability_status"] == "derived-lossy"]
        entries.sort(key=lambda e: (e["namespace"] or "", e["matcher"]))
        derived_matrices = {
            "surge-domain-set": CAPABILITY_MATRIX["surge-domain-set"]}
    target = write_client_outputs(
        output_dir, client, files, meta, ir["manifest"], ir["manifest_raw"],
        entries, _accounting(ir, unsupported_records, rendered),
        tool_info={"binary": None, "pinned_version": STAGE4_PINS[client],
                   "binary_products": "none (no desktop kernel; research)"},
        license_files=_license_files(ir),
        derived_capability_matrices=derived_matrices)
    return {"client": client, "output_dir": str(target),
            "file_count": len(files),
            "total_values": sum(m["value_count"] for m in meta.values()),
            "derived_file_count": derived_files,
            "derived_values": derived_values}


# ---------------------------------------------------------------------------
# Stage 4 V2Ray / Xray: per-namespace routing rule fragments (JSON,
# insert into routing.rules and add outboundTag; domain and ip never
# share one rule object because fields are ANDed) + compiled
# geosite.dat (same deterministic bytes as the Mihomo hybrid scheme,
# referenced as geosite:<label>[@attrs] or ext:geosite.dat:<label>)
# + geoip.dat (DB-IP geoip-country only, referenced as geoip:<cc> or
# ext:geoip.dat:<cc>; docs/GEOIP_DAT.md).
# Registration-country CIDRs stay explicit ip fragments and are
# never written into geoip.dat; geoip-service likewise stays
# explicit fragments only.
# ASN metadata has no routing matcher: unsupported-report.
# ---------------------------------------------------------------------------

_V2RAY_DOMAIN_PREFIX = {
    "domain": "full:", "domain_suffix": "domain:",
    "domain_keyword": "keyword:", "domain_regex": "regexp:",
}


def render_v2ray_xray(ir: dict[str, Any]) -> tuple[dict[str, bytes], dict]:
    files: dict[str, bytes] = {}
    meta: dict[str, dict[str, Any]] = {}
    for namespace in _namespaces(ir):
        if _values(ir, namespace, "asn"):
            continue  # no ASN matcher: unsupported-report, no file
        domain_values: list[str] = []
        composition: dict[str, int] = {}
        for matcher in DOMAIN_MATCHERS:
            values = _values(ir, namespace, matcher)
            composition[matcher] = len(values)
            domain_values.extend(
                f"{_V2RAY_DOMAIN_PREFIX[matcher]}{v}" for v in values)
        cidrs = _values(ir, namespace, "ip_cidr4") \
            + _values(ir, namespace, "ip_cidr6")
        composition["ip_cidr4"] = len(_values(ir, namespace, "ip_cidr4"))
        composition["ip_cidr6"] = len(_values(ir, namespace, "ip_cidr6"))
        if domain_values and cidrs:
            raise ValueError(
                f"namespace {namespace} mixes domain and ip values; "
                "one routing rule would AND them")
        if not domain_values and not cidrs:
            continue
        fragment = ({"domain": domain_values} if domain_values
                    else {"ip": cidrs})
        name = f"{namespace}.json"
        files[name] = (json.dumps(fragment, ensure_ascii=False, indent=2,
                                  sort_keys=True) + "\n").encode()
        meta[name] = {"namespace": namespace,
                      "format": "routing-rule-fragment-json",
                      "value_count": len(domain_values) + len(cidrs),
                      "matcher_composition": composition,
                      "lossy_derived": False, "attribution": "sidecar"}
    dat = compile_geosite_dat(ir)
    dat_values = sum(len(v) for v in geosite_entries(ir).values())
    files["geosite.dat"] = dat
    meta["geosite.dat"] = {
        "namespace": "geosite", "format": "geosite-dat",
        "value_count": dat_values,
        "category_count": len(geosite_entries(ir)),
        "lossy_derived": False, "attribution": "sidecar"}
    files["geosite.dat.sha256sum"] = (
        f"{hashlib.sha256(dat).hexdigest()}  geosite.dat\n").encode()
    meta["geosite.dat.sha256sum"] = {
        "namespace": "geosite", "format": "sha256sum", "value_count": 0,
        "lossy_derived": False, "attribution": "sidecar"}
    _add_geoip_dat(files, meta, ir)
    return files, meta


def build_v2ray_xray(ir, output_dir: Path, client: str) -> dict[str, Any]:
    entries, unsupported_records, rendered = unsupported_entries(client, ir)
    verify_accounting(ir, unsupported_records, rendered)
    files, meta = render_v2ray_xray(ir)
    target = write_client_outputs(
        output_dir, client, files, meta, ir["manifest"], ir["manifest_raw"],
        entries, _accounting(ir, unsupported_records, rendered),
        tool_info={"binary": None, "pinned_version": STAGE4_PINS[client],
                   "binary_products": "geosite.dat + geoip.dat (deterministic encoder)"},
        license_files=_license_files(ir))
    return {"client": client, "output_dir": str(target),
            "file_count": len(files),
            "total_values": sum(m["value_count"] for m in meta.values())}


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
        elif client in ("surge", "shadowrocket", "quantumult-x", "loon"):
            results.append(build_list_client(ir, output_dir, client))
        elif client in ("v2ray", "xray"):
            results.append(build_v2ray_xray(ir, output_dir, client))
        else:
            raise ValueError(f"unknown client: {client}")
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot-manifest", type=Path, required=True)
    parser.add_argument("--snapshot-root", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--client", action="append",
                        choices=["mihomo", "sing-box", "egern", "surge",
                                 "shadowrocket", "quantumult-x", "loon",
                                 "v2ray", "xray"],
                        help="repeatable; default all nine")
    parser.add_argument("--mihomo-bin", type=Path, default=None)
    parser.add_argument("--sing-box-bin", type=Path, default=None)
    parser.add_argument("--no-binary", action="store_true",
                        help="explicitly skip .mrs/.srs (recorded in manifest)")
    args = parser.parse_args(argv)
    clients = args.client or ["mihomo", "sing-box", "egern", "surge",
                              "shadowrocket", "quantumult-x", "loon",
                              "v2ray", "xray"]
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
