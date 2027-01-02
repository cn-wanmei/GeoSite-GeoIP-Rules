#!/usr/bin/env python3
"""Real-parse geosite.dat/geoip.dat with pinned Mihomo/V2Ray/Xray.

Used by CI twice: validate-attribution.yml with a synthetic dat
pair (PR evidence) and publish-dist.yml with the full-size dist
dat files (publish gate).  Checks, per core, that the documented
reference forms actually load -- Mihomo ``GEOIP,CN,DIRECT`` with
``geodata-mode: true`` (``-t`` plus external-controller ``/rules``
API), V2Ray/Xray ``geoip:cn`` and ``ext:geoip.dat:us`` routing
rules (config test) -- and that an unknown category is rejected
by every core, proving the dat is really consulted.  Category /
record counts are printed from an independent decode; the cores
themselves do not expose per-category CIDR counts.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from geoip_dat import decode_geoip_dat  # noqa: E402
from geosite_dat import decode_geosite_dat  # noqa: E402

MIHOMO_CONFIG = """\
mixed-port: 17890
external-controller: 127.0.0.1:19090
geodata-mode: true
geo-auto-update: false
geox-url:
  geoip: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geoip.dat"
  geosite: "https://raw.githubusercontent.com/cn-wanmei/GeoSite-GeoIP-Rules/dist/mihomo/geosite.dat"
rules:
  - GEOIP,CN,DIRECT,no-resolve
  - GEOSITE,cn,DIRECT
  - MATCH,DIRECT
"""

CORE_CONFIG = {
    "inbounds": [{"tag": "in", "port": 18080, "protocol": "socks"}],
    "outbounds": [{"tag": "direct", "protocol": "freedom"}],
    "routing": {"rules": [
        {"type": "field", "ip": ["geoip:cn"],
         "outboundTag": "direct"},
        {"type": "field", "ip": ["ext:geoip.dat:us"],
         "outboundTag": "direct"},
        {"type": "field", "domain": ["geosite:cn"],
         "outboundTag": "direct"},
    ]},
}


def run(cmd, env=None, expect_fail=False):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    result = subprocess.run(cmd, capture_output=True, text=True,
                            timeout=300, env=env)
    tail = (result.stdout + result.stderr).strip().splitlines()[-5:]
    for line in tail:
        print(" ", line)
    if expect_fail:
        if result.returncode == 0:
            raise SystemExit(f"expected failure but succeeded: {cmd}")
    elif result.returncode != 0:
        raise SystemExit(f"command failed ({result.returncode}): {cmd}")
    return result


def check_mihomo(binary: pathlib.Path, assets: pathlib.Path,
                 work: pathlib.Path, cn_records: int) -> None:
    config = work / "mihomo.yaml"
    config.write_text(MIHOMO_CONFIG, encoding="utf-8")
    bad = work / "mihomo-bad.yaml"
    bad.write_text(MIHOMO_CONFIG.replace("GEOIP,CN", "GEOIP,XX"),
                   encoding="utf-8")
    run([str(binary), "-t", "-d", str(assets), "-f", str(config)])
    run([str(binary), "-t", "-d", str(assets), "-f", str(bad)],
        expect_fail=True)
    proc = subprocess.Popen(
        [str(binary), "-d", str(assets), "-f", str(config)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        rules = None
        for _ in range(100):
            if proc.poll() is not None:
                break
            try:
                with urllib.request.urlopen(
                        "http://127.0.0.1:19090/rules",
                        timeout=2) as response:
                    rules = json.load(response)["rules"]
                break
            except Exception:
                time.sleep(0.2)
        print("mihomo API /rules:", rules)
        # Payload is normalised to lower case; size is the loaded
        # category record count (GEOIP,CN count evidence).
        if not rules or not any(
                r.get("type") == "GeoIP"
                and str(r.get("payload", "")).lower() == "cn"
                and r.get("size") == cn_records
                for r in rules):
            raise SystemExit(
                f"mihomo API rules lack GEOIP,CN size={cn_records}: "
                f"{rules}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()


def check_core(name: str, binary: pathlib.Path,
               assets: pathlib.Path, work: pathlib.Path) -> None:
    config = work / f"{name}.json"
    config.write_text(json.dumps(CORE_CONFIG), encoding="utf-8")
    bad_doc = json.loads(json.dumps(CORE_CONFIG))
    bad_doc["routing"]["rules"][0]["ip"] = ["geoip:xx"]
    bad = work / f"{name}-bad.json"
    bad.write_text(json.dumps(bad_doc), encoding="utf-8")
    env = dict(os.environ)
    env[f"{name.upper()}_LOCATION_ASSET"] = str(assets)
    if name == "v2ray":
        cmd = [str(binary), "test", "-c"]
    else:
        cmd = [str(binary), "run", "-test", "-c"]
    run([*cmd, str(config)], env=env)
    run([*cmd, str(bad)], env=env, expect_fail=True)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=pathlib.Path, required=True,
                        help="dir containing geosite.dat + geoip.dat")
    parser.add_argument("--mihomo", type=pathlib.Path, required=True)
    parser.add_argument("--v2ray", type=pathlib.Path, required=True)
    parser.add_argument("--xray", type=pathlib.Path, required=True)
    args = parser.parse_args(argv)
    assets = args.assets.resolve()
    geoip = decode_geoip_dat((assets / "geoip.dat").read_bytes())
    geosite = decode_geosite_dat(
        (assets / "geosite.dat").read_bytes())
    print(f"geoip.dat: {len(geoip)} categories, "
          f"{sum(len(v) for v in geoip.values())} CIDRs, "
          f"CN {len(geoip.get('cn', ()))}")
    print(f"geosite.dat: {len(geosite)} categories, "
          f"{sum(len(v) for v in geosite.values())} values")
    if not geoip.get("cn") or not geoip.get("us"):
        raise SystemExit("geoip.dat must carry CN and US categories")
    with tempfile.TemporaryDirectory(prefix="dat-real-parse-") as tmp:
        work = pathlib.Path(tmp)
        check_mihomo(args.mihomo.resolve(), assets, work,
                     len(geoip["cn"]))
        check_core("v2ray", args.v2ray.resolve(), assets, work)
        check_core("xray", args.xray.resolve(), assets, work)
    print("real-parse OK: mihomo/v2ray/xray loaded geoip.dat "
          "(GEOIP,CN / geoip:cn / ext:geoip.dat:us; unknown "
          "category rejected by all three)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
