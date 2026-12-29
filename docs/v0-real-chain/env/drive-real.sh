#!/usr/bin/env bash
# Runs one step of the scenario against the running real-OCI relay: the driver (a compiled test of the pinned real-OCI Relay tree) asks the relay
# over HTTP on the run's docker network. It prints the step's RESULT line. The driver judges nothing.
#   drive-real.sh <release-name> <step> [request-file]
set -euo pipefail
. "$(dirname "$0")/_lib.sh"
REL=$RT/rel/${1:?release}; STEP=${2:?step}; REQ=${3:-}; NET=cic-real-net
REQARGS=(); [ -z "$REQ" ] || REQARGS=(-v "$REQ:/req.json:ro" -e CIC_DEMO_REQUEST=/req.json)
if [ ! -x "$RT/bin/driver.test" ]; then
  eval "RELAY_TREE=$RELAY_TREE"
  docker run --rm -i --network none --log-driver none -u "$(id -u):$(id -g)" -e HOME=/tmp -e GOFLAGS=-buildvcs=false -e GOTOOLCHAIN=local -e CGO_ENABLED=0 -e GOPROXY=off -e GOCACHE=/gc \
    -v "$HOME/.cache/cic-v0/gomod:/go/pkg/mod:ro" -v "$HOME/.cache/cic-v0/gocache:/gc" -v "$RELAY_TREE:/src:ro" -v "$RT/bin:/out" -w /src "$GO_IMAGE" \
    go test -c -o /out/driver.test ./cmd/relay/ </dev/null
fi
PASS=(); for v in CIC_DEMO_APPROVAL CIC_DEMO_PARENT CIC_DEMO_NAME CIC_DEMO_EXPECT CIC_DEMO_ORIGIN CIC_DEMO_RESOURCE CIC_DEMO_TAG CIC_DEMO_TAG_TO CIC_DEMO_DECISION CIC_DEMO_DEPENDENTS; do [ -z "${!v:-}" ] || PASS+=(-e "$v=${!v}"); done
case "$STEP" in *:*) TESTRUN='^TestDemoKindStep$' ;; *) TESTRUN='^TestDemoStep$' ;; esac
docker run --rm --network "$NET" --log-driver none -u "$(id -u):$(id -g)" -e HOME=/tmp \
  -v "$RT/bin:/b:ro" -v "$REL:/rel:ro" -v "$RT/api-token:/tok:ro" -v "$REAL_INSTANCE_PARAMS:/params.json:ro" -w /tmp \
  -e CIC_DEMO_RELAY_URL="http://cic-real-relay:8080" -e CIC_DEMO_STEP="$STEP" -e CIC_DEMO_RELEASE=/rel -e CIC_DEMO_TOKEN_FILE=/tok -e CIC_REAL_INSTANCE_PARAMS=/params.json "${REQARGS[@]}" "${PASS[@]}" \
  "$GO_IMAGE" /b/driver.test -test.run "$TESTRUN" -test.v 2>&1 | grep -E "^RESULT |FAIL|panic|Error:|Messages:|demo_" | head -8
