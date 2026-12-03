#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2025-2026 Sinkó Gábor Zoltán / CentralInfraCore
#
# check-pins.sh - verify that the checkouts of the PoC participants are exactly the pinned commits.
#
# Usage: check-pins.sh <forms-dir> <engine-dir> <relay-dir> <oracle-dir> <primitives-dir> <registry-dir> <factory-dir>
# Prints one line per participant ("ok" or "MISMATCH" with both SHAs) and the whole pin set as JSON on the last line,
# so a measurement can embed it. Exit 0 only if every checkout is the pinned commit and has a clean tracked tree.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=poc-versions.env
. "$here/poc-versions.env"

if [ "$#" -ne 7 ]; then
	echo "usage: $0 <forms> <engine> <relay> <oracle> <primitives> <registry> <factory>" >&2
	exit 2
fi

names=(forms engine relay oracle primitives registry factory)
pins=("$POC_FORMS_SHA" "$POC_ENGINE_SHA" "$POC_RELAY_SHA" "$POC_ORACLE_SHA" "$POC_PRIMITIVES_SHA" "$POC_REGISTRY_SHA" "$POC_FACTORY_SHA")
bad=0
json="{"
for i in "${!names[@]}"; do
	dir="$1"
	shift
	want="${pins[$i]}"
	got="$(git -C "$dir" rev-parse HEAD 2>/dev/null || echo "not-a-git-checkout")"
	dirty=""
	if [ "$got" != "not-a-git-checkout" ] && [ -n "$(git -C "$dir" status --porcelain --untracked-files=no)" ]; then
		dirty=" (tracked tree is dirty)"
	fi
	if [ "$got" = "$want" ] && [ -z "$dirty" ]; then
		echo "ok        ${names[$i]} $got"
	else
		echo "MISMATCH  ${names[$i]} want $want got $got$dirty"
		bad=1
	fi
	json="$json\"${names[$i]}\":\"$got\""
	[ "$i" -lt 6 ] && json="$json,"
done
echo "$json}"
exit "$bad"
