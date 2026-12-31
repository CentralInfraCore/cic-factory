#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2025-2026 Sinkó Gábor Zoltán / CentralInfraCore
# E1 receipt closure: the REAL Engine receipt verifier on the 7 keyed receipts (foreign, changed input/output digest, removed default entry:
# the harness asserts the exact code AND rule), plus the Forms verifier's negative controls (foreign receipt/evidence, missing/extra/wrong/unordered
# entry, tampered evidence text: each asserted by reason and field). Usage: measure_e1_receipt.sh <forms-dir> <engine-dir> <engine-eval-binary> <primitives-dir> <registry-dir> <workdir>
# Needs a Go toolchain on PATH. Exit non-zero on any failure.
set -euo pipefail
forms=$1 engine=$2 bin=$3 prim=$4 reg=$5 work=$6
mkdir -p "$work"
export CIC_PRIMITIVES_ROOT=$prim CIC_REGISTRY_ROOT=$reg CIC_FORMS_ROOT=$forms
(cd "$forms/go" && CIC_ENGINE_REQUIRED=1 CIC_ENGINE_BIN=$bin CIC_KEYED_DUMP=$work/keyed-dump.jsonl \
  go test -count=1 -v -run 'DumpKeyedReceipts|AKeyedReceiptIsRefusedWhenItDoesNotBelongToTheObject|AKeyedReceiptVerifiesAndTheEvidence' ./... | tee "$work/forms-receipt.log")
! grep -q -- '--- SKIP' "$work/forms-receipt.log"
grep -q -- '--- PASS: TestAKeyedReceiptIsRefusedWhenItDoesNotBelongToTheObject' "$work/forms-receipt.log"
test "$(wc -l < "$work/keyed-dump.jsonl")" -eq 7
rm -rf "$work/engine-keyed" && cp -r "$forms/tools/p5/engine-keyed-go" "$work/engine-keyed"
(cd "$work/engine-keyed" && sed -i "s#=> .*#=> $engine/go#" go.mod && go run . "$work/keyed-dump.jsonl")
