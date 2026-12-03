#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2025-2026 Sinkó Gábor Zoltán / CentralInfraCore
"""mutate_go_pkg.py - hand-made mutants of one Go source file, each run against the package tests (a targeted counter-probe, not a mutation tool).
Usage: mutate_go_pkg.py <relay-dir> <package-dir-relative> <mutants.json> <go-binary-dir>
mutants.json: {"file": "x.go", "mutants": [{"id":..., "old":..., "new":...}]}. A mutant whose `old` does not occur exactly once is a FAIL of the probe itself (never a silent skip).
Killed = `go test` fails (a build failure is reported as `build`, and is NOT counted as killed). Survived = the tests still pass. Exit 1 if any survives or is invalid."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

relay, pkg, spec, gobin = sys.argv[1:5]
spec = json.load(open(spec))
env = dict(os.environ, GOTOOLCHAIN="local", PATH=gobin + "/bin:" + os.environ["PATH"], GOROOT=gobin)
src = open(os.path.join(relay, pkg, spec["file"]), encoding="utf-8").read()
res = {"killed": 0, "survived": [], "build": [], "invalid": []}
for m in spec["mutants"]:
    if src.count(m["old"]) != 1:
        res["invalid"].append(m["id"])
        continue
    tmp = tempfile.mkdtemp(prefix="mut-")
    wt = os.path.join(tmp, "r")
    shutil.copytree(relay, wt, ignore=shutil.ignore_patterns(".git", "target", "node_modules"), symlinks=True)
    open(os.path.join(wt, pkg, spec["file"]), "w", encoding="utf-8").write(src.replace(m["old"], m["new"]))
    p = subprocess.run(["go", "test", "-count=1", "./" + pkg + "/"], cwd=wt, env=env, capture_output=True, text=True)
    out = p.stdout + p.stderr
    if p.returncode == 0:
        res["survived"].append(m["id"])
    elif "[build failed]" in out or "setup failed" in out:
        res["build"].append(m["id"])
    else:
        res["killed"] += 1
    shutil.rmtree(tmp, ignore_errors=True)
total = len(spec["mutants"])
print(json.dumps({"total": total, **res}, indent=1))
sys.exit(1 if res["survived"] or res["invalid"] or res["build"] else 0)
