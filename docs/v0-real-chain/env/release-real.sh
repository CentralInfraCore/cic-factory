#!/usr/bin/env bash
# Builds the relay binary from the pinned real-OCI tree, exports the operator configuration (with the real instance launch parameters as
# members of the signed instance contract), writes the real acceptance material of the VCN and the run's own release material into
# $RT/rel/<name>. Run time only. No network is used. The synthetic baseline's pins, trees and runtime directory are not touched.
#   release-real.sh <name>
set -euo pipefail
. "$(dirname "$0")/_lib.sh"
NAME=${1:?a name for this release directory}
eval "RELAY_TREE=$RELAY_TREE; ORACLE_TREE=$ORACLE_TREE; ORACLE_WASM=$ORACLE_WASM; ENGINE_BIN=$ENGINE_BIN"
[ "$(sha256sum "$ENGINE_BIN" | cut -d" " -f1)" = "$ENGINE_SHA256" ] || { echo "REFUSED: the evaluator binary is not the pinned one" >&2; exit 2; }
[ "$(sha256sum "$REAL_POLICY" | cut -d" " -f1)" = "$REAL_POLICY_SHA256" ] || { echo "REFUSED: the combined release policy is not the pinned one" >&2; exit 2; }
# the inputs that are used are the pinned bytes (when the pins file names a digest, it is checked here; the earlier pins name none)
for pair in "REAL_INSTANCE_PARAMS:REAL_INSTANCE_PARAMS_SHA256" "REAL_PRIMITIVE_RECORD:REAL_PRIMITIVE_RECORD_SHA256" "ORACLE_WASM:ORACLE_WASM_SHA256"; do
  f=${pair%%:*}; d=${pair##*:}; [ -z "${!d:-}" ] || [ "$(sha256sum "${!f}" | cut -d' ' -f1)" = "${!d}" ] || { echo "REFUSED: $f is not the pinned file ($d)" >&2; exit 2; }
done
for t in "$RELAY_TREE:$RELAY_COMMIT" "$ORACLE_TREE:$ORACLE_MODULE_COMMIT"; do
  d=${t%%:*}; want=${t##*:}
  [ "$(git -C "$d" rev-parse HEAD | cut -c1-${#want})" = "$want" ] || { echo "REFUSED: $d is not at the pinned commit $want" >&2; exit 2; }
  [ -z "$(git -C "$d" status --porcelain)" ] || { echo "REFUSED: $d has local changes" >&2; exit 2; }
done
mkdir -p "$RT/bin" "$RT/rel" "$RT/tpl" "$RT/vec"
GO=(docker run --rm -i --network none --log-driver none -u "$(id -u):$(id -g)" -e HOME=/tmp -e GOFLAGS=-buildvcs=false -e GOTOOLCHAIN=local -e CGO_ENABLED=0 -e GOPROXY=off -e GOCACHE=/gc
  -v "$HOME/.cache/cic-v0/gomod:/go/pkg/mod:ro" -v "$HOME/.cache/cic-v0/gocache:/gc" -v "$RELAY_TREE:/src:ro" -w /src)
if [ ! -x "$RT/bin/relay" ]; then
  "${GO[@]}" -v "$RT/bin:/out" "$GO_IMAGE" go build -trimpath -o /out/relay ./cmd/relay </dev/null
  sha256sum "$RT/bin/relay" | cut -d' ' -f1 > "$RT/bin/relay.sha256"
fi
if [ ! -f "$RT/tpl/export-manifest.json" ]; then
  "${GO[@]}" -v "$ORACLE_TREE:/m:ro" -v "$ORACLE_WASM:/w.wasm:ro" -v "$RT/tpl:/exp" -v "$REAL_INSTANCE_PARAMS:/params.json:ro" -e CIC_REAL_INSTANCE_PARAMS=/params.json \
    -e CIC_ORACLE_MODULE=/m -e CIC_ORACLE_WASM=/w.wasm -e CIC_DEMO_EXPORT_DIR=/exp "$GO_IMAGE" go test -count=1 -run TestExportDemoConfiguration ./cmd/relay/ </dev/null | grep -v level=
fi
[ ! -e "$RT/rel/$NAME" ] || { echo "REFUSED: $RT/rel/$NAME exists" >&2; exit 2; }
rm -f "${RT:?}/vec/$NAME.json"
python3 -I -B "$RELAY_TREE/scripts/real_vcn_vectors.py" "$REAL_TARGET_VCN" "$REAL_SCHEMA_VCN" "$REAL_CORR_VCN" "$REAL_POLICY" "$REAL_PRIMITIVE_RECORD" "$RT/vec/$NAME.json"
"${GO[@]}" -v "$ORACLE_TREE:/m:ro" -v "$ORACLE_WASM:/w.wasm:ro" -v "$ENGINE_BIN:/e:ro" -v "$RT/vec/$NAME.json:/v.json:ro" -v "$RT/tpl:/tpl:ro" -v "$RT/rel:/out" -v "$REAL_INSTANCE_PARAMS:/params.json:ro" \
  -e CIC_REAL_INSTANCE_PARAMS=/params.json -e CIC_ORACLE_MODULE=/m -e CIC_ORACLE_WASM=/w.wasm -e CIC_DEMO_ENGINE_BIN=/e -e CIC_M1_VECTORS=/v.json -e CIC_DEMO_TEMPLATE_DIR=/tpl -e CIC_DEMO_MOUNT=/demo \
  -e "CIC_DEMO_RELEASE_OUT=/out/$NAME" ${CIC_DEMO_ADOPT_INSTANCE_ID:+-e CIC_DEMO_ADOPT_INSTANCE_ID} ${CIC_DEMO_ADOPT_SUBNET_ID:+-e CIC_DEMO_ADOPT_SUBNET_ID} "$GO_IMAGE" go test -count=1 -run TestDemoWriteRelease ./cmd/relay/ </dev/null | grep -v level= | tail -5
echo "release $RT/rel/$NAME written; relay binary sha256 $(cat "$RT/bin/relay.sha256")"
