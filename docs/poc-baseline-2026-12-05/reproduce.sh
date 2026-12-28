#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2025-2026 Sinkó Gábor Zoltán / CentralInfraCore
# Reproduce the technological PoC baseline of 2026-12-05 from the public repositories, and verify its archived packages
# with the verifier built here. Needs git, python3 (>= 3.11), docker and network access for the clones and Go modules.
#   usage: reproduce.sh <new-work-dir>
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir "$1"; WORK=$(cd "$1" && pwd)
RELAY=c823610fde198107c350ee094e94859bb29671c7
ENGINE=109d3e2b57b7b21bef3c5e29e2f2335e422b9860
MODULE=a59e0fc473dbc8073dba64c5ba7caf9bf48d69c3
IMAGE=golang@sha256:957952ae74dc010608717144399a59a2c6e82ea03d63be1c7ff6577c5a135f93
ENGINE_BIN=sha256:758b214766992984fd93e0a88c266bc163395532ac4f11d5e943b8898f10268a

(cd "$HERE" && sha256sum --quiet -c SHA256SUMS)
clone() { git clone -q "https://github.com/CentralInfraCore/$1" "$WORK/$1" && git -C "$WORK/$1" checkout -q --detach "$2"; }
clone CIC_Relay "$RELAY"
clone cic-primitive-engine "$ENGINE"
clone cic-module-oracle-cloud "$MODULE"

# 1. the whole measurement again: builds, real evaluator and module, new signed runs, separate verification
ORACLE_MODULE_DIR="$WORK/cic-module-oracle-cloud" ORACLE_MODULE_COMMIT="$MODULE" ENGINE_SHA256="$ENGINE_BIN" \
  WP4_OUT="$WORK/out" "$WORK/CIC_Relay/scripts/engine_vertical_slice.sh" "$WORK/cic-primitive-engine" "$ENGINE" "$IMAGE"

# 2. what was built here is what was built for the baseline
for f in o1verify bind.wasm reference.wasm; do
  want=$(awk -v f="./$f" '$2 == f {print $1}' "$HERE/evidence/ci-SHA256SUMS")
  got=$(sha256sum "$WORK/out/$f" | cut -d' ' -f1)
  [ "$got" = "$want" ] || { echo "FAIL: $f is $got, the baseline has $want" >&2; exit 1; }
  echo "PASS: $f is the baseline's sha256:$got"
done

# 3. the archived packages of the baseline, judged by the verifier built here
mkdir "$WORK/packages"
for f in "$HERE"/packages/*.tar.gz; do tar -xzf "$f" -C "$WORK/packages"; done
python3 -I "$HERE/verify_packages.py" "$WORK/CIC_Relay/scripts" "$WORK/packages" "$WORK/out/o1verify" "$IMAGE"
