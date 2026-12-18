#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2025-2026 Sinkó Gábor Zoltán / CentralInfraCore
"""measure_e3.py - E3 status: the Relay's enginecli client against the REAL evaluator (component), and whether any Relay runtime code calls it (integration).

Usage: measure_e3.py <relay-dir> <engine-eval-binary> <engine-elemid-fixtures-dir> [<go-binary>]
component: the client's real-engine protocol 2 tests (TestRealEngineV2*) must RUN (a skip or a missing test is a FAIL) and pass.
integration: a package scan lists the NON-TEST importers of pkg/enginecli, pkg/observation and pkg/releaseadmission. None means the bridge is
BROKEN at that point (a documented break, reported as such, NOT a pass). Exit 1 only if the component part fails.
"""
import json
import os
import subprocess
import sys


def main():
    relay, binary, fx = (os.path.abspath(a) for a in sys.argv[1:4])
    go = sys.argv[4] if len(sys.argv) > 4 else "go"
    env = dict(os.environ, CIC_ENGINE_BIN=binary, CIC_ENGINE_ELEMID=fx)
    p = subprocess.run([go, "test", "-count=1", "-json", "-run", "TestRealEngineV2", "./pkg/enginecli/"], cwd=relay, env=env, capture_output=True, text=True, check=False)
    st = {}
    for line in p.stdout.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("Test") and "/" not in e["Test"] and e.get("Action") in ("pass", "fail", "skip"):
            st[e["Test"]] = e["Action"]
    required = ["TestRealEngineV2TheAsymmetricPairsUnderBothOrders", "TestRealEngineV2ResponseBinding"]
    cases = [{"case": n, "got": st.get(n, "missing"), "pass": st.get(n) == "pass"} for n in required]
    others = {k: v for k, v in st.items() if k not in required}
    failed = sum(0 if c["pass"] else 1 for c in cases) + sum(1 for v in others.values() if v != "pass") + (1 if p.returncode else 0)
    lst = subprocess.run([go, "list", "-f", "{{.ImportPath}} {{join .Imports \" \"}}", "./..."], cwd=relay, capture_output=True, text=True, check=False)
    targets = ["centralrelay/pkg/enginecli", "centralrelay/pkg/observation", "centralrelay/pkg/releaseadmission"]
    importers = {t: [] for t in targets}
    for line in lst.stdout.splitlines():
        parts = line.split()
        for t in targets:
            if parts and parts[0] != t and t in parts[1:]:
                importers[t].append(parts[0])
    # `go list .Imports` excludes test imports: what is listed here is production code only
    broken = [t for t in targets if not [i for i in importers[t] if i not in targets]]
    out = {"measure": "E3", "component": {"cases": cases, "other_tests": others, "failed": failed, "scope": "enginecli client vs the real evaluator"},
           "integration": {"non_test_importers": importers, "documented_break": broken,
                           "status": "BROKEN: no production caller" if broken else "has callers (verify they run)"}}
    json.dump(out, sys.stdout, indent=1, sort_keys=True)
    print()
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
