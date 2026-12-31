#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2025-2026 Sinkó Gábor Zoltán / CentralInfraCore
"""measure_e1.py - the E1 measurement: the 7 accepted keyed Forms objects through the REAL Engine evaluator (protocol 2).

Usage: measure_e1.py <forms-dir> <engine-eval-binary>
Each case maps the object with the reference map (objreq_map.py), takes the observed side from a provider that mirrors the intent
(a value present in the intent is observed, a plan field not in the intent is observed absent), and evaluates. A case passes only if the
verdict AND, for a refusal, the error code equal the expectation written in this file; any other result is a FAIL. The result is
JSON on stdout (exit 1 on any FAIL). The version set is NOT checked here: run check-pins.sh and embed its output.
"""
import copy
import json
import subprocess
import sys

import objreq_map as M


def evaluate(binary, request):
    """Runs the evaluator on a request (a dict, or raw text for the refusals of the wire) and returns (exit, object, fields, error code)."""
    text = request if isinstance(request, str) else json.dumps(request)
    p = subprocess.run([binary], input=text, capture_output=True, text=True, check=False)
    try:
        j = json.loads(p.stdout)
    except ValueError:
        return p.returncode, None, None, "NOT_JSON"
    v = j.get("verdict") or {}
    return p.returncode, v.get("object"), v.get("fields"), (j.get("error") or {}).get("code")


def mirror(schema, proj):
    """The provider that shows exactly the intent: the observed side, and one observation entry per plan path."""
    intent, _plan, _ = M.map_object(schema, proj)
    observed = copy.deepcopy(intent)
    present = set(_leaf_paths(schema, proj))
    obs = [{"path": p, "coverage": "observed" if p in present else "absent"} for p in M.plan_paths(schema, proj)]
    return observed, obs


def _leaf_paths(schema, proj):
    return M.map_object(schema, proj)[2]


def main():
    forms, binary = sys.argv[1], sys.argv[2]
    d = json.load(open(forms + "/testdata/p5/materialize-keyed.json", encoding="utf-8"))
    results, fail = [], 0

    def record(name, got, want):
        nonlocal fail
        ok = got == want
        fail += 0 if ok else 1
        results.append({"case": name, "want": want, "got": got, "pass": ok})

    for c in d["cases"]:
        if not c["expect"].get("projection"):
            continue
        proj, schema = json.loads(c["expect"]["projection"]), d["schemas"][c["schema"]]
        observed, obs = mirror(schema, proj)
        base = M.build_request(schema, proj, observed, obs)
        e, o, _, code = evaluate(binary, base)
        record(c["id"] + " / mirror", [e, o, code], [0, "CONFORMANT", None])

    # the negatives, on the two-element case: each states the verdict or the refusal it must get
    case = [c for c in d["cases"] if c["id"] == "keyed.list-two-elements"][0]
    proj, schema = json.loads(case["expect"]["projection"]), d["schemas"][case["schema"]]
    observed, obs = mirror(schema, proj)

    def req(**over):
        r = M.build_request(schema, proj, copy.deepcopy(observed), copy.deepcopy(obs))
        r.update(over)
        return r

    drift = copy.deepcopy(observed)
    drift["routes"][0]["metric"] = 7
    e, o, f, code = evaluate(binary, req(observed=drift))
    record("observed metric differs / object", [e, o, code], [0, "DRIFT", None])
    record("observed metric differs / field", f.get('$.routes[{to="10.0.0.0/8"}].metric'), "DRIFT")
    gone = copy.deepcopy(observed)
    gone["routes"] = gone["routes"][1:]
    obs_gone = [x if "10.0.0.0/8" not in x["path"] else {"path": x["path"], "coverage": "absent"} for x in obs]
    e, o, f, code = evaluate(binary, req(observed=gone, observation=obs_gone))
    record("observed element missing / object", [e, o, code], [0, "DRIFT", None])
    e, o, f, code = evaluate(binary, req(observation=[x for x in obs if not x["path"].endswith(".metric")]))
    record("metric not observed / object", [e, o, code], [0, "INCOMPLETE", None])

    base = req()
    wire = [
        ("undeclared member", dict(base, extra=1), 3, "E_REQUEST_INVALID"),
        ("missing member", {k: v for k, v in base.items() if k != "plan"}, 3, "E_REQUEST_INVALID"),
        ("other protocol", dict(base, protocol=3), 3, "E_REQUEST_INVALID"),
        ("float in the intent", dict(base, intent=dict(base["intent"], label=1.5)), 3, "E_NUMERIC_PROFILE"),
        ("legacy slash path", dict(base, plan={"scalars": [{"path": "/type", "compare": "exact"}], "collections": []}), 3, "E_PLAN_INVALID"),
    ]
    for name, r, exit_code, want in wire:
        e, o, f, code = evaluate(binary, r)
        record("refusal: " + name, [e, code], [exit_code, want])
    e, o, f, code = evaluate(binary, json.dumps(base)[:-1] + ",\"plan\":{}}")
    record("refusal: repeated member", [e, code], [3, "E_REQUEST_INVALID"])
    json.dump({"measure": "E1", "cases": results, "failed": fail}, sys.stdout, indent=1, sort_keys=True)
    print()
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
