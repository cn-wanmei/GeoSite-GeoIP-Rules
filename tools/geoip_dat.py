#!/usr/bin/env python3
"""Compile geoip.dat (v2fly GeoIPList protobuf) from DB-IP geoip-country.

User-approved 2027-01-02 (task 5): the dat contains *only* the
DB-IP Country Lite IP-geolocation country categories
(``geoip-country/<CC>``, CC BY 4.0, attribution
``IP Geolocation by DB-IP — https://db-ip.com``).  RIR registration
country (``rir-country``) and Loyalsoldier service prefix sets
(``geoip-service``) are never written into it: registration country
must not be presented as IP geolocation, and service sets keep their
own namespace/fragments.  Categories are the uppercase two-letter
codes exactly as canonicalised (``ZZ`` = DB-IP unknown/reserved is
kept); there is no ``private``/``lan``/service category.

Schema (v2fly routercommon common.proto, same family as
geosite.dat; official-docs review in docs/GEOIP_DAT.md):

  message GeoIPList { repeated GeoIP entry = 1; }
  message GeoIP { string country_code = 1; repeated CIDR cidr = 2;
                  bool inverse_match = 3; }
  message CIDR { bytes ip = 1; uint32 prefix = 2; }

``ip`` is 4 bytes (IPv4) or 16 bytes (IPv6), network address only
(host bits must be zero); ``prefix`` is the CIDR prefix length
(proto3 omits the default 0, so /0 round-trips through absence).
Encoding is deterministic: categories sorted, CIDRs sorted by
(address family, network address, prefix length).
"""
from __future__ import annotations

import ipaddress
import re
from typing import Any

_COUNTRY_RE = re.compile(r"^[A-Z]{2}$")


def _varint(value: int) -> bytes:
    out = bytearray()
    while True:
        byte = value & 0x7F
        value >>= 7
        if value:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            return bytes(out)


def _tag(field: int, wire: int) -> bytes:
    return _varint((field << 3) | wire)


def _bytes_field(field: int, payload: bytes) -> bytes:
    return _tag(field, 2) + _varint(len(payload)) + payload


def _string_field(field: int, text: str) -> bytes:
    return _bytes_field(field, text.encode("utf-8"))


def _varint_field(field: int, value: int) -> bytes:
    return _tag(field, 0) + _varint(value)


def geoip_entries(
        ir: dict[str, Any]) -> dict[str, set[tuple[str, str]]]:
    """{lowercase cc: {(matcher, cidr)}} from geoip-country IR only.

    Any other namespace/matcher is ignored by construction (the
    caller decides whether a dat may exist at all); a geoip-country
    namespace carrying a non-CIDR matcher or a malformed country
    code fails closed instead of being silently dropped.
    """
    entries: dict[str, set[tuple[str, str]]] = {}
    for (namespace, matcher), values in ir["grouped"].items():
        if not namespace.startswith("geoip-country/"):
            continue
        cc = namespace[len("geoip-country/"):]
        if not _COUNTRY_RE.match(cc):
            raise ValueError(
                f"geoip-country category is not an uppercase "
                f"alpha-2 code: {namespace!r}")
        if matcher not in ("ip_cidr4", "ip_cidr6"):
            raise ValueError(
                f"geoip-country namespace {namespace} carries "
                f"non-CIDR matcher {matcher!r}; refusing geoip.dat")
        bucket = entries.setdefault(cc.lower(), set())
        for value in values:
            network = ipaddress.ip_network(value, strict=True)
            if network.version != (4 if matcher == "ip_cidr4" else 6):
                raise ValueError(
                    f"{namespace} {matcher} value has the wrong "
                    f"address family: {value!r}")
            if str(network) != value:
                raise ValueError(
                    f"{namespace} CIDR is not canonical: {value!r} "
                    f"!= {network}")
            bucket.add((matcher, value))
    return entries


def compile_geoip_dat(ir: dict[str, Any]) -> bytes:
    """Deterministic GeoIPList bytes; empty IR -> empty bytes."""
    entries = geoip_entries(ir)
    out = bytearray()
    for cc in sorted(entries):
        entry = bytearray()
        entry += _string_field(1, cc.upper())
        networks = sorted(
            (ipaddress.ip_network(value)
             for _matcher, value in entries[cc]),
            key=lambda n: (n.version, int(n.network_address),
                           n.prefixlen))
        for network in networks:
            cidr = bytearray()
            cidr += _bytes_field(1, network.network_address.packed)
            if network.prefixlen:  # proto3 omits default 0
                cidr += _varint_field(2, network.prefixlen)
            entry += _bytes_field(2, bytes(cidr))
        out += _bytes_field(1, bytes(entry))
    return bytes(out)


def _read_varint(data: bytes, pos: int) -> tuple[int, int]:
    result = 0
    shift = 0
    while True:
        if pos >= len(data):
            raise ValueError("truncated protobuf varint")
        byte = data[pos]
        pos += 1
        result |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return result, pos
        shift += 7
        if shift > 63:
            raise ValueError("protobuf varint too long")


def _fields(data: bytes):
    pos = 0
    while pos < len(data):
        tag, pos = _read_varint(data, pos)
        field, wire = tag >> 3, tag & 7
        if wire == 0:
            value, pos = _read_varint(data, pos)
            yield field, value
        elif wire == 2:
            length, pos = _read_varint(data, pos)
            if pos + length > len(data):
                raise ValueError("truncated protobuf length-delimited "
                                 "field")
            yield field, data[pos:pos + length]
            pos += length
        else:
            raise ValueError(f"unsupported protobuf wire type {wire}")


def decode_geoip_dat(
        data: bytes) -> dict[str, set[tuple[str, str]]]:
    """Decode for reconciliation/tests; labels returned lower-case.

    Strict: duplicate categories/CIDRs, non-alpha-2 codes,
    inverse_match, bad ip lengths, out-of-range prefixes and host
    bits set all raise, so a mutated dat cannot decode to the
    canonical set by accident.
    """
    entries: dict[str, set[tuple[str, str]]] = {}
    for field, entry_bytes in _fields(data):
        if field != 1:
            raise ValueError(f"GeoIPList unknown field {field}")
        cc = None
        cidrs: set[tuple[str, str]] = set()
        for entry_field, value in _fields(entry_bytes):
            if entry_field == 1:
                if cc is not None:
                    raise ValueError("GeoIP entry with two country codes")
                cc = value.decode("utf-8")
                if not _COUNTRY_RE.match(cc):
                    raise ValueError(
                        f"geoip.dat category is not an uppercase "
                        f"alpha-2 code: {cc!r}")
            elif entry_field == 2:
                packed = None
                prefix = 0
                for cidr_field, cidr_value in _fields(value):
                    if cidr_field == 1:
                        packed = cidr_value
                    elif cidr_field == 2:
                        prefix = cidr_value
                    else:
                        raise ValueError(
                            f"CIDR unknown field {cidr_field}")
                if packed is None or len(packed) not in (4, 16):
                    raise ValueError(
                        f"CIDR ip must be 4 or 16 bytes, got "
                        f"{None if packed is None else len(packed)}")
                version = 4 if len(packed) == 4 else 6
                if prefix > (32 if version == 4 else 128):
                    raise ValueError(
                        f"CIDR prefix /{prefix} out of range for "
                        f"IPv{version}")
                network = ipaddress.ip_network((packed, prefix),
                                               strict=True)
                item = (f"ip_cidr{version}", str(network))
                if item in cidrs:
                    raise ValueError(f"duplicate CIDR in geoip.dat "
                                     f"category {cc}: {item}")
                cidrs.add(item)
            elif entry_field == 3:
                if value:
                    raise ValueError(
                        "geoip.dat inverse_match entries are not "
                        "generated or accepted")
            else:
                raise ValueError(f"GeoIP unknown field {entry_field}")
        if cc is None:
            raise ValueError("GeoIP entry without country_code")
        label = cc.lower()
        if label in entries:
            raise ValueError(f"duplicate geoip.dat category {cc}")
        entries[label] = cidrs
    return entries
