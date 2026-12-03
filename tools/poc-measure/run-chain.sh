#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2025-2026 Sinkó Gábor Zoltán / CentralInfraCore
# run-chain.sh - the linked E1 + G4 + E4 (component and boundary) + E3 run over one pin manifest.
# Usage: run-chain.sh <forms> <engine> <relay> <oracle> <primitives> <registry> <engine-eval-binary> <engine-elemid-fixtures> [<go>]
# 1. check-pins.sh (poc-versions.env) FIRST: any pin mismatch or dirty checkout ends the run with PINS_FAILED and measures nothing (fail closed).
# 2. measure_e1.py, measure_g4.py, measure_e4.py, measure_e4_boundary.py, measure_e3.py, each judged by its own exit status.
# 3. one JSON on stdout: the pins and the tool commit (from check-pins.sh), every measurement's result, and the integration status. E3's missing
#    runtime caller is a DOCUMENTED BREAK in "integration", never counted as a pass. The overall "status" is
#    COMPONENTS_PASS_INTEGRATION_BROKEN when every measurement passes and a break is documented; FAILED if any measurement failed.
# The caller sets the Go toolchain (GOROOT/PATH, GOTOOLCHAIN=local) as the checkouts require. Exit: 0 all measurements pass, 1 a measurement failed, 2 pins.
set -u
[ "$#" -ge 8 ] || { echo "usage: $0 <forms> <engine> <relay> <oracle> <primitives> <registry> <eval-bin> <elemid-dir> [go]" >&2; exit 64; }
here="$(cd "$(dirname "$0")" && pwd)"
forms=$1 engine=$2 relay=$3 oracle=$4 prim=$5 reg=$6 evalbin=$7 elemid=$8 go=${9:-go}
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT

if ! "$here/check-pins.sh" "$forms" "$engine" "$relay" "$oracle" "$prim" "$reg" >"$tmp/pins.txt" 2>&1; then
	pins_json="$(tail -n 1 "$tmp/pins.txt")"
	python3 -I - "$tmp/pins.txt" <<'PY'
import json, sys
print(json.dumps({"status": "PINS_FAILED", "pins_output": open(sys.argv[1]).read().splitlines()}, indent=1))
PY
	exit 2
fi
tail -n 1 "$tmp/pins.txt" >"$tmp/pins.json"

rc=0
run() { # name, command...
	local name=$1; shift
	"$@" >"$tmp/$name.out" 2>"$tmp/$name.err"; echo $? >"$tmp/$name.rc"
	[ "$(cat "$tmp/$name.rc")" = 0 ] || rc=1
}
export CIC_PRIMITIVES_ROOT="$prim" CIC_REGISTRY_ROOT="$reg" CIC_FORMS_ROOT="$forms"
run e1 python3 "$here/measure_e1.py" "$forms" "$evalbin"
run g4 python3 "$here/measure_g4.py" "$evalbin"
run e4 python3 "$here/measure_e4.py" "$relay" "$go"
run e4_boundary python3 "$here/measure_e4_boundary.py" "$oracle" "$relay" "$go"
run e3 python3 "$here/measure_e3.py" "$relay" "$evalbin" "$elemid" "$go"

python3 -I - "$tmp" "$rc" <<'PY'
import json, os, sys
t, rc = sys.argv[1], int(sys.argv[2])
def load(n):
    raw = open(os.path.join(t, n + ".out")).read()
    code = int(open(os.path.join(t, n + ".rc")).read())
    try:
        body = json.loads(raw)
    except ValueError:
        body = {"text": raw.splitlines()}
    return {"exit": code, "result": body, "stderr_tail": open(os.path.join(t, n + ".err")).read()[-300:]}
m = {n: load(n) for n in ("e1", "g4", "e4", "e4_boundary", "e3")}
breaks = m["e3"]["result"].get("integration", {}).get("documented_break", []) if isinstance(m["e3"]["result"], dict) else []
status = "FAILED" if rc else ("COMPONENTS_PASS_INTEGRATION_BROKEN" if breaks else "PASS")
out = {"status": status, "pins": json.load(open(os.path.join(t, "pins.json"))), "measurements": m,
       "integration": {"documented_break": breaks,
                       "note": "component and boundary passes are not an integration pass: the Relay has no production caller of enginecli/observation/releaseadmission"}}
print(json.dumps(out, indent=1, sort_keys=True))
PY
exit "$rc"
