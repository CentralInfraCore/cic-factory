#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2025-2026 Sinkó Gábor Zoltán / CentralInfraCore
"""measure_e4.py - the E4 measurement: recorded Oracle answers through the Relay's observation admission (pkg/observation).

Usage: measure_e4.py <relay-dir> [<go-binary>]
The edge is the Relay's admission of an Oracle `observe` answer: identity (resource id, scope) is checked against what was requested and
the coverage is derived from the answer alone. This runs the Relay's own acceptance tests at the checkout and requires, test by test, that
the named case RAN (a skipped or missing case is a FAIL, never a pass) and passed. The expected refusal codes are asserted INSIDE those
tests (OBSERVATION_RESOURCE_MISMATCH, OBSERVATION_SCOPE_MISMATCH, OBSERVATION_IDENTITY_MISSING); this script pins which cases must exist.
The raw answer digest (Accepted.ObservationDigest = sha256 of the exact result bytes) is exercised by the shared-fixture test.
Exit 1 on any FAIL. The version set is NOT checked here: run check-pins.sh and embed its output.
"""
import json
import subprocess
import sys

REQUIRED = [
    "TestTheSharedVCNFixtureReproducesTheModulesCoverage",
    "TestAnAbsentFieldIsNotAnObservedAbsence",
    "TestAFailedReadIsNotAuthoritativeAboutAnyField",
    "TestAnObservationOfTheWrongObjectOrScopeIsRefused/another_object",
    "TestAnObservationOfTheWrongObjectOrScopeIsRefused/another_compartment",
    "TestAnObservationOfTheWrongObjectOrScopeIsRefused/no_compartment",
    "TestAnObservationOfTheWrongObjectOrScopeIsRefused/no_id",
    "TestAnObservationOfTheWrongObjectOrScopeIsRefused/nothing_requested",
    "TestRefusalsOfTheInputs",
    "TestRulesAreStrictAndPinned",
    "TestRederiveCatchesAClaimThatTheEvidenceDoesNotGive",
]


def main():
    relay = sys.argv[1]
    go = sys.argv[2] if len(sys.argv) > 2 else "go"
    p = subprocess.run(
        [go, "test", "-count=1", "-json", "-run", "^(" + "|".join(sorted({r.split("/")[0] for r in REQUIRED})) + ")$", "./pkg/observation/"],
        cwd=relay, capture_output=True, text=True, check=False,
    )
    status = {}
    for line in p.stdout.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("Test") and e.get("Action") in ("pass", "fail", "skip"):
            status[e["Test"]] = e["Action"]
    results, failed = [], 0
    for name in REQUIRED:
        got = status.get(name, "missing")
        ok = got == "pass"
        failed += 0 if ok else 1
        results.append({"case": name, "want": "pass", "got": got, "pass": ok})
    json.dump({"measure": "E4", "cases": results, "failed": failed, "go_exit": p.returncode}, sys.stdout, indent=1, sort_keys=True)
    print()
    sys.exit(1 if failed or p.returncode else 0)


if __name__ == "__main__":
    main()
