#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2025-2026 Sinkó Gábor Zoltán / CentralInfraCore
"""objreq_map.py - the reference mapping cic-object-request-map/1 of docs/wp4/object-request-map-contract.md.

Maps a keyed Forms object (its projection) and the schema it was made from to the intent and the plan of a
protocol 2 Engine request. It is an independent implementation: it shares no code with the Forms Go or Rust
packages and reads only the schema YAML and the projection JSON. The observed side and the observation list are
NOT mapped from the object (the object is the intent); they come from the observation and are given by the caller.
"""
import json
import sys

import yaml

MAP_ID = "cic-object-request-map/1"


def _json_string(s):
    """The canonical double-quoted JSON text of ADR 0006 (escapes: quote, backslash, b f n r t, other controls as \\u00xx)."""
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\b":
            out.append("\\b")
        elif ch == "\f":
            out.append("\\f")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 0x20:
            out.append("\\u%04x" % o)
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def element_path(field, key_names, record, key_types):
    """The ADR 0006 path of one element's identity: $.field[{k1="v",n=1}] in declared key order."""
    parts = []
    for name in key_names:
        v = record[name]
        if name not in record:
            raise ValueError("%s: an element without its key %s" % (field, name))
        if key_types[name] == "integer":
            if not isinstance(v, int) or isinstance(v, bool):
                raise ValueError("%s: key %s is not an integer" % (field, name))
            parts.append("%s=%d" % (name, v))
        else:
            if not isinstance(v, str):
                raise ValueError("%s: key %s is not a string" % (field, name))
            parts.append("%s=%s" % (name, _json_string(v)))
    return "$.%s[{%s}]" % (field, ",".join(parts))


def schema_shape(schema_text):
    """Reads the config_surface nodes of a schema YAML: {field: ('scalar', None) | ('list', {keys, key_types, fields})}."""
    nodes = yaml.safe_load(schema_text)["spec"]["config_surface"]["nodes"]
    shape = {}
    for n in nodes:
        if n.get("shape_type") == "scalar":
            shape[n["name"]] = ("scalar", None)
        elif n.get("shape_type") == "collection" and n.get("collection_variant") == "list":
            items = n["item_fields"]
            keys = [f["name"] for f in items if f.get("role") == "key"]
            types = {f["name"]: f["scalar_type"] for f in items if f.get("role") == "key"}
            if not keys or any(t not in ("string", "integer") for t in types.values()):
                raise ValueError("%s: a list without a key, or a key of an unsupported type" % n["name"])
            shape[n["name"]] = ("list", {"keys": keys, "key_types": types, "fields": [f["name"] for f in items]})
        else:
            raise ValueError("%s: a shape the map does not cover (%s)" % (n["name"], n.get("shape_type")))
    return shape


def map_object(schema_text, projection):
    """Returns (intent, plan, leaf_paths): the intent member, the plan member and the observation paths of the intent."""
    shape = schema_shape(schema_text)
    intent, scalars, collections, leaves = {}, [], [], []
    names = [f["key"] for f in projection["fields"]]
    if len(set(names)) != len(names):
        raise ValueError("a field is repeated")
    for f in sorted(projection["fields"], key=lambda x: x["key"]):
        key = f["key"]
        kind, desc = shape[key]
        has_value = "value" in f
        if kind == "scalar":
            scalars.append({"path": "$." + key, "compare": "exact"})
            if has_value:
                intent[key] = f["value"]
                leaves.append("$." + key)
            continue
        # a list in the object: present (with or without elements) or declared absent (no value): a collection in the plan
        elements = [{"path": "$." + n, "compare": "exact"} for n in desc["fields"] if n not in desc["keys"]]
        collections.append(
            {
                "path": "$." + key,
                "keys": [{"name": k, "type": desc["key_types"][k]} for k in desc["keys"]],
                "elements": elements,
            }
        )
        records = f["value"] if has_value else []
        if not isinstance(records, list):
            raise ValueError("%s: the value of a list is not a list" % key)
        intent[key] = records
        for rec in records:
            if not isinstance(rec, dict) or any(n not in desc["fields"] for n in rec):
                raise ValueError("%s: an element that is not an object of the schema's fields" % key)
            base = element_path(key, desc["keys"], rec, desc["key_types"])
            for n in desc["fields"]:
                if n not in desc["keys"] and n in rec:
                    leaves.append("%s.%s" % (base, n))
    return intent, {"scalars": scalars, "collections": collections}, leaves


def plan_paths(schema_text, projection):
    """Every path the plan compares: each scalar of the plan and each plan field of each element of the intent. An observation must name
    all of them: a plan path with no observation entry is UNOBSERVED and the object INCOMPLETE."""
    shape = schema_shape(schema_text)
    out = []
    for f in sorted(projection["fields"], key=lambda x: x["key"]):
        kind, desc = shape[f["key"]]
        if kind == "scalar":
            out.append("$." + f["key"])
            continue
        for rec in f.get("value", []):
            base = element_path(f["key"], desc["keys"], rec, desc["key_types"])
            out.extend("%s.%s" % (base, n) for n in desc["fields"] if n not in desc["keys"])
    return out


def canonical(intent, plan, leaves, plan_paths):
    """The byte form both implementations must agree on: sorted keys, no spaces, characters as they are."""
    doc = {"intent": intent, "plan": plan, "leaf_paths": leaves, "plan_paths": plan_paths}
    return json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def build_request(schema_text, projection, observed, observation):
    """The whole protocol 2 request: the intent and the plan from the object, the observed side and the list from the caller."""
    intent, plan, _ = map_object(schema_text, projection)
    return {
        "protocol": 2,
        "path_scheme": "cic-path/1",
        "identity_scheme": "cic-elemid/1",
        "profile": "cic-poc-numeric/1",
        "intent": intent,
        "observed": observed,
        "observation": observation,
        "plan": plan,
    }


if __name__ == "__main__":
    schema, proj = sys.argv[1], sys.argv[2]
    s = open(schema, encoding="utf-8").read()
    p = json.load(open(proj, encoding="utf-8"))
    i, pl, lv = map_object(s, p)
    print(json.dumps({"map": MAP_ID, "intent": i, "plan": pl, "leaf_paths": lv}, sort_keys=True))
