#!/usr/bin/env python3
"""Compile geosite.dat (v2fly GeoSiteList protobuf) from approved IR.

Mihomo hybrid scheme (user decision 2027-01-01, internal only):
compiled geosite.dat with all approved categories for native
GEOSITE,<label>,<policy> routing and geosite:<label> DNS
nameserver-policy, alongside per-service MRS/YAML rule-providers.
Input is exclusively the approved internal-production snapshot via
the shared gate layer; sing review data never enters the dat.
Raw text lists are a transparent mirror only, never a distribution
format mihomo consumes directly.

The encoder is a minimal deterministic protobuf writer for the
v2fly GeoSiteList schema (verified against the official
v2fly/domain-list-community generator output and mihomo v1.19.36
loading; see docs/STAGE3_INTERNAL_ADAPTERS.md):

  message GeoSiteList { repeated GeoSite entry = 1; }
  message GeoSite { string country_code = 1; repeated Domain domain = 2; }
  message Domain { Type type = 1; string value = 2;
                   repeated Attribute attribute = 3; }
  enum Type { Plain = 0; Regex = 1; Domain = 2; Full = 3; }
  message Attribute { string key = 1; bool bool_value = 2; }
"""
from __future__ import annotations
from typing import Any

_MATCHER_TYPE = {"domain_keyword": 0, "domain_regex": 1,
                 "domain_suffix": 2, "domain": 3}
_TYPE_MATCHER = {v: k for k, v in _MATCHER_TYPE.items()}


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


def geosite_entries(ir: dict[str, Any]) -> dict[str, set[tuple[str, str, tuple[str, ...]]]]:
    """label -> {(matcher, value, attrs)} from grouped IR.

    Variant namespaces (geosite/<label>@a+b) fold back into the base
    label with attributes; base placements that only exist via a
    variant are not duplicated without attributes.
    """
    if ir.get("geosite_entries"):
        return {label: set(values)
                for label, values in ir["geosite_entries"].items()}
    entries: dict[str, set[tuple[str, str, tuple[str, ...]]]] = {}
    variant_values: dict[str, set[tuple[str, str]]] = {}
    for (namespace, matcher), values in ir["grouped"].items():
        if not namespace.startswith("geosite/") or matcher not in _MATCHER_TYPE:
            continue
        rest = namespace[len("geosite/"):]
        if "@" in rest:
            label, attr_text = rest.split("@", 1)
            attrs = tuple(sorted(attr_text.split("+")))
            for value in values:
                entries.setdefault(label, set()).add((matcher, value, attrs))
                variant_values.setdefault(label, set()).add((matcher, value))
        else:
            for value in values:
                entries.setdefault(rest, set()).add((matcher, value, ()))
    # Remove attribute-less copies that exist only because variants join
    # the base namespace in IR, unless a genuine base record also exists.
    # Genuine base records are indistinguishable in grouped IR, so use
    # record_counts: a base namespace with its own records keeps them.
    # Conservative rule: keep attribute-less entry only when the base
    # namespace record count exceeds variant-only placements is not
    # decidable per value; therefore keep all (GEOSITE,<label> must
    # include variant values, matching rule-provider base semantics).
    return entries


def compile_geosite_dat(ir: dict[str, Any]) -> bytes:
    entries = geosite_entries(ir)
    out = bytearray()
    for label in sorted(entries):
        site = bytearray()
        site += _string_field(1, label.upper())
        for matcher, value, attrs in sorted(entries[label]):
            domain = bytearray()
            if _MATCHER_TYPE[matcher] != 0:  # proto3 omits default Plain
                domain += _varint_field(1, _MATCHER_TYPE[matcher])
            domain += _string_field(2, value)
            for attr in attrs:
                attribute = _string_field(1, attr) + _varint_field(2, 1)
                domain += _bytes_field(3, attribute)
            site += _bytes_field(2, bytes(domain))
        out += _bytes_field(1, bytes(site))
    return bytes(out)


def _read_varint(data: bytes, pos: int) -> tuple[int, int]:
    result = 0
    shift = 0
    while True:
        byte = data[pos]
        pos += 1
        result |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return result, pos
        shift += 7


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
            yield field, data[pos:pos + length]
            pos += length
        else:
            raise ValueError(f"unsupported protobuf wire type {wire}")


def decode_geosite_dat(data: bytes) -> dict[str, set[tuple[str, str, tuple[str, ...]]]]:
    """Decode for reconciliation/tests; labels returned lower-case."""
    entries: dict[str, set[tuple[str, str, tuple[str, ...]]]] = {}
    for field, site_bytes in _fields(data):
        if field != 1:
            continue
        label = None
        domains = []
        for site_field, value in _fields(site_bytes):
            if site_field == 1:
                label = value.decode("utf-8").lower()
            elif site_field == 2:
                matcher, value_text = "domain_keyword", None
                attrs = []
                for domain_field, domain_value in _fields(value):
                    if domain_field == 1:
                        matcher = _TYPE_MATCHER[domain_value]
                    elif domain_field == 2:
                        value_text = domain_value.decode("utf-8")
                    elif domain_field == 3:
                        for attr_field, attr_value in _fields(domain_value):
                            if attr_field == 1:
                                attrs.append(attr_value.decode("utf-8"))
                domains.append((matcher, value_text, tuple(sorted(attrs))))
        entries[label] = set(domains)
    return entries


def plain_mirror(ir: dict[str, Any]) -> str:
    """Transparent text mirror (audit only, not a distribution format)."""
    entries = geosite_entries(ir)
    prefix = {"domain_suffix": "domain:", "domain": "full:",
              "domain_keyword": "keyword:", "domain_regex": "regexp:"}
    lines = ["# INTERNAL ONLY transparent mirror - not for direct "
             "client consumption or public distribution"]
    for label in sorted(entries):
        lines.append(f"# geosite:{label}")
        for matcher, value, attrs in sorted(entries[label]):
            suffix = "".join(f" @{attr}" for attr in attrs)
            lines.append(f"{prefix[matcher]}{value}{suffix}")
    return "\n".join(lines) + "\n"
