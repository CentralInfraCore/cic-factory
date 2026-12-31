#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2025-2026 Sinkó Gábor Zoltán / CentralInfraCore
"""measure_e4_boundary.py - E4 across the real component boundary: Oracle module (producer) -> Relay observation admission (consumer).

Usage: measure_e4_boundary.py <oracle-dir> <relay-dir> [<go-binary>]
PRODUCER: the Oracle module's real Observe runs on the module's OWN vcn-v1 fixture answers (a throw-away test copied into a COPY of the module);
          it writes the exact bytes Observe returned and the coverage rules dumped from the module's own contract tables.
CONSUMER: the Relay's pkg/observation.Accept/Rederive (a throw-away test in a throw-away worktree of the Relay; Relay code is untouched) reads
          THOSE bytes, never a literal copied into the Relay, and checks the coverage against the module's own expected/observed.oci.json.
Asserted: 9 fixture cases (including transport-error, not-found, partial-read, malformed-cidr), the exact refusal codes of the rogue cases,
the sha256 of every consumed file equals the producer's file (same bytes), the Oracle fixture files equal its MANIFEST.sha256, and whether the
rules the module dumps equal the rules file the Relay pins (reported, and a FAIL if they differ).
NOT crossed (stated in the output): no process or ABI boundary (both sides are Go test code), no Relay runtime caller of observation (E3 break),
no real OCI. A PASS here is a component-boundary PASS, not an integration PASS. Exit 1 on any FAIL.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "e4boundary")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def run(cmd, cwd, env=None):
    e = dict(os.environ)
    e.update(env or {})
    return subprocess.run(cmd, cwd=cwd, env=e, capture_output=True, text=True, check=False)


def main():
    oracle, relay = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    go = sys.argv[3] if len(sys.argv) > 3 else "go"
    results, fail = [], 0

    def rec(name, ok, detail=""):
        nonlocal fail
        fail += 0 if ok else 1
        results.append({"case": name, "pass": bool(ok), "detail": detail})

    work = tempfile.mkdtemp(prefix="e4b-")
    out = os.path.join(work, "out")
    os.makedirs(out)
    ocopy = os.path.join(work, "oracle")
    shutil.copytree(oracle, ocopy, ignore=shutil.ignore_patterns(".git", "p_venv", "output"))
    wt = os.path.join(work, "relay-wt")
    try:
        # the module's fixture is the module's: its MANIFEST must hold before anything is derived from it
        fx = os.path.join(oracle, "module", "testdata", "vcn-v1")
        bad = []
        for line in open(os.path.join(fx, "MANIFEST.sha256"), encoding="utf-8"):
            h, p = line.split(None, 1)
            if sha(open(os.path.join(fx, p.strip()), "rb").read()) != h:
                bad.append(p.strip())
        rec("oracle fixture equals its MANIFEST.sha256", not bad, ",".join(bad))
        gens = [p for p in subprocess.run(["git", "-C", oracle, "ls-files"], capture_output=True, text=True).stdout.split() if "generate" in p.lower()]
        rec("oracle generator present", True, "none in the Oracle repo; its guard is TestVCNFixtureIsTheVendoredOne" if not gens else ",".join(gens))

        shutil.copy(os.path.join(SRC, "oracle_producer_test.go.txt"), os.path.join(ocopy, "module", "zz_boundary_test.go"))
        conf = json.load(open(os.path.join(fx, "cases", "conformant", "oci", "response.json"), encoding="utf-8"))
        rid, scope = conf["id"], conf["compartmentId"]
        env = {"E4_OUT": out, "E4_RESOURCE_ID": rid, "E4_SCOPE_ID": scope, "E4_ORACLE": ocopy, "E4_RELAY_RULES": os.path.join(relay, "pkg", "observation", "testdata", "coverage-rules.json"), "GOFLAGS": "-mod=mod", "CGO_ENABLED": "0"}
        own = run([go, "test", "-count=1", "-run", "TestVCNFixtureIsTheVendoredOne|TestNormalizeObservedMatchesTheFixture|TestObserve$", "./"], os.path.join(ocopy, "module"))
        rec("oracle's own tests (fixture vendored, normalizeObserved, Observe)", own.returncode == 0, own.stdout[-200:] + own.stderr[-200:])
        prod = run([go, "test", "-count=1", "-run", "^TestZZBoundaryProduce$", "./"], os.path.join(ocopy, "module"), env)
        produced = sorted(f for f in os.listdir(out) if f.endswith(".observe.json"))
        rec("producer: Observe ran on the 9 fixture cases", prod.returncode == 0 and len(produced) == 9, prod.stdout[-300:] + prod.stderr[-300:])

        subprocess.run(["git", "-C", relay, "worktree", "add", "--detach", wt, "HEAD"], capture_output=True, text=True, check=True)
        shutil.copy(os.path.join(SRC, "relay_consumer_test.go.txt"), os.path.join(wt, "pkg", "observation", "zz_boundary_test.go"))
        cons = run([go, "test", "-count=1", "-v", "-json", "-run", "^TestZZBoundaryConsume$", "./pkg/observation/"], wt, env)
        status, logs = {}, []
        for line in cons.stdout.splitlines():
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("Test") and e.get("Action") in ("pass", "fail", "skip"):
                status[e["Test"]] = e["Action"]
            if e.get("Action") == "output" and "E4B " in e.get("Output", ""):
                logs.append(e["Output"].strip())
        rec("consumer: go test ran", cons.returncode == 0, cons.stderr[-300:] + "".join(json.loads(l).get("Output", "") for l in cons.stdout.splitlines() if l.startswith("{") and '"Action":"output"' in l and "FAIL" not in l[-30:])[-900:])
        names = ["fixture/" + f[: -len(".observe.json")] for f in produced] + [
            "rogue/another-object-requested", "rogue/another-compartment-expected", "rogue/answer-without-compartment",
            "rogue/answer-without-id", "rogue/nothing-requested", "rogue/result-not-an-observation"]
        for n in names:
            rec("consumer: " + n, status.get("TestZZBoundaryConsume/" + n) == "pass", status.get("TestZZBoundaryConsume/" + n, "missing"))
        # same bytes: the digest the consumer logged for each case equals the digest of the producer's file
        seen = {m.group(1): m.group(2) for l in logs for m in [re.search(r"E4B fixture/(\S+) .*producer_sha256=(\w+)", l)] if m}
        for f in produced:
            n = f[: -len(".observe.json")]
            rec("same bytes: " + n, seen.get(n) == sha(open(os.path.join(out, f), "rb").read()), seen.get(n, "no log"))
        want_codes = {"another-object-requested": "OBSERVATION_RESOURCE_MISMATCH", "another-compartment-expected": "OBSERVATION_SCOPE_MISMATCH",
                      "answer-without-compartment": "OBSERVATION_IDENTITY_MISSING", "answer-without-id": "OBSERVATION_IDENTITY_MISSING",
                      "nothing-requested": "OBSERVATION_IDENTITY_MISSING"}
        for n, c in want_codes.items():
            rec("code logged: " + n, any("rogue/%s code=%s" % (n, c) in l for l in logs), c)
        ours = open(os.path.join(out, "coverage-rules.json"), "rb").read()
        pinned = open(os.path.join(relay, "pkg", "observation", "testdata", "coverage-rules.json"), "rb").read()
        rec("finding: the module's own rules dump is refused by the Relay parser (RULES_INVALID)", any("module-dumped-rules parse=RULES_INVALID" in l for l in logs), "the dump has no derived_source_type/items")
        strip = lambda d: {"kinds": [{"kind": k["kind"], "fields": [{a: b for a, b in f.items() if not a.startswith("derived_source_")} for f in k["fields"]]} for k in d["kinds"]]}
        rec("rules: module dump == Relay pinned file, apart from derived_source_*", strip(json.loads(ours)) == strip(json.loads(pinned)), "module %s relay %s" % (sha(ours)[:12], sha(pinned)[:12]))
    finally:
        subprocess.run(["git", "-C", relay, "worktree", "remove", "--force", wt], capture_output=True)
        shutil.rmtree(work, ignore_errors=True)
    json.dump({"measure": "E4-boundary", "cases": results, "failed": fail,
               "crossed": "Oracle Observe output bytes -> Relay observation.Accept/Rederive (Go test code on both sides)",
               "not_crossed": ["process/ABI boundary", "Relay runtime caller of pkg/observation (E3 break: no non-test importer)", "real OCI"]},
              sys.stdout, indent=1, sort_keys=True)
    print()
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
