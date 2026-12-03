#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2025-2026 Sinkó Gábor Zoltán / CentralInfraCore
"""measure_g4.py - G4/M2: how the REAL Engine (protocol 2) treats omitted, empty and authored-absent, scalar and list. Usage: measure_g4.py <engine-eval-binary>
Every row states the expected exit and verdict; any other result is a FAIL (exit 1)."""
import json
import subprocess
import sys

B = sys.argv[1]
S = lambda p: {"path": p, "compare": "exact"}
LIST = {"path": "$.tags", "keys": [{"name": "key", "type": "string"}], "elements": [{"path": "$.value", "compare": "exact"}]}
X = '$.tags[{key="x"}].value'
T = {"path": "$.type", "coverage": "observed"}


def run(intent, observed, obs, scalars, colls):
    r = {"protocol": 2, "path_scheme": "cic-path/1", "identity_scheme": "cic-elemid/1", "profile": "cic-poc-numeric/1",
         "intent": intent, "observed": observed, "observation": obs, "plan": {"scalars": scalars, "collections": colls}}
    p = subprocess.run([B], input=json.dumps(r), capture_output=True, text=True, check=False)
    j = json.loads(p.stdout)
    return [p.returncode, (j.get("verdict") or {}).get("object")]


ty, note = [S("$.type")], [S("$.type"), S("$.note")]
el = [{"key": "x", "value": "1"}]
rows = [
    ("scalar authored_absent, observed absent", run({"type": "t"}, {"type": "t"}, [T, {"path": "$.note", "coverage": "absent"}], note, []), [0, "CONFORMANT"]),
    ("scalar authored_absent, observed present", run({"type": "t"}, {"type": "t", "note": "x"}, [T, {"path": "$.note", "coverage": "observed"}], note, []), [0, "DRIFT"]),
    ("scalar authored_absent, not observed", run({"type": "t"}, {"type": "t"}, [T], note, []), [0, "INCOMPLETE"]),
    ("scalar omitted (not in plan), observed present", run({"type": "t"}, {"type": "t", "note": "x"}, [T], ty, []), [0, "CONFORMANT"]),
    ("scalar null in intent is NOT authored_absent", run({"type": "t", "note": None}, {"type": "t"}, [T, {"path": "$.note", "coverage": "absent"}], note, []), [0, "DRIFT"]),
    ("list omitted (not in plan), element observed", run({"type": "t"}, {"type": "t", "tags": el}, [T, {"path": X, "coverage": "observed"}], ty, []), [0, "CONFORMANT"]),
    ("list omitted but in plan, element observed", run({"type": "t"}, {"type": "t", "tags": el}, [T, {"path": X, "coverage": "observed"}], ty, [LIST]), [0, "DRIFT"]),
    ("list explicit [], element observed", run({"type": "t", "tags": []}, {"type": "t", "tags": el}, [T, {"path": X, "coverage": "observed"}], ty, [LIST]), [0, "DRIFT"]),
    ("list authored_absent ([] in request), element observed", run({"type": "t", "tags": []}, {"type": "t", "tags": el}, [T, {"path": X, "coverage": "observed"}], ty, [LIST]), [0, "DRIFT"]),
    ("list explicit [], nothing observed", run({"type": "t", "tags": []}, {"type": "t", "tags": []}, [T], ty, [LIST]), [0, "CONFORMANT"]),
]
fail = 0
for name, got, want in rows:
    ok = got == want
    fail += 0 if ok else 1
    print("PASS" if ok else "FAIL", name, got if not ok else "")
print("failed", fail)
sys.exit(1 if fail else 0)
