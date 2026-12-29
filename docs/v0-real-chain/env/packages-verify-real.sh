#!/usr/bin/env bash
# Verifies, offline, every evidence package the running relay wrote (create, binding, adoption, delete), under the policy of each kind, with
# the independent verifier m5verify, and prints the facts of the accepted ones (the Approval, the target and the roles the signer expected).
# The packages are copied out of the relay; the verifier uses no network, no Vault and no runtime code.
#   packages-verify.sh <release> <relay-suffix> <outdir>
set -euo pipefail
. "$(dirname "$0")/_lib.sh"
eval "RELAY_TREE=$RELAY_TREE"
REL=$RT/rel/${1:?}; : "${2:?relay suffix (unused here: the real relay is cic-real-relay)}"; OUT=${3:?}
[ ! -e "$OUT" ] || { echo "REFUSED: $OUT exists" >&2; exit 2; }
mkdir -p "$OUT/state"
docker exec "cic-real-relay" tar -C /run-demo/state -cf - packages ledger | tar -x -C "$OUT/state"
if [ ! -x "$RT/bin/m5verify" ]; then
  docker run --rm -i --network none --log-driver none -u "$(id -u):$(id -g)" -e HOME=/tmp -e GOFLAGS=-buildvcs=false -e GOTOOLCHAIN=local -e CGO_ENABLED=0 -e GOPROXY=off -e GOCACHE=/gc \
    -v "$HOME/.cache/cic-v0/gomod:/go/pkg/mod:ro" -v "$HOME/.cache/cic-v0/gocache:/gc" -v "$RELAY_TREE:/src:ro" -v "$RT/bin:/out" -w /src "$GO_IMAGE" go build -trimpath -o /out/m5verify ./cmd/m5verify </dev/null
fi
: > "$OUT/packages.tsv"
for dir in "$OUT"/state/packages/*; do
  base=$(basename "$dir"); case "$base" in adoption-*) kind=adoption;; binding-*) kind=binding;; create-*) kind=create;; delete-attempt-*|host-log|observation-objects|observed|resolution-*|*-attempt-*) continue;; delete-*) kind=delete;; *) continue;; esac
  [ -f "$dir/manifest.json" ] || continue
  verdict=REFUSED; owner=-
  for obj in vcn subnet instance; do
    pol=$REL/config/package-policy.json; [ "$obj" = vcn ] || pol=$REL/config/$obj-package-policy.json
    if "$RT/bin/m5verify" --kind "$kind" --facts --package "$dir" --policy "$pol" > "$OUT/$base.$obj.out" 2>/dev/null; then verdict=ACCEPTED; owner=$obj; break; fi
  done
  roles=-; [ "$verdict" = ACCEPTED ] && roles=$(python3 -I -c "
import json,sys
t=open('$OUT/$base.$owner.out').read(); i=t.rindex('{\n  \"approval\"'); f=json.loads(t[i:]); print(json.dumps(f['roles']))")
  printf '%s\t%s\t%s\t%s\troles=%s\n' "$base" "$kind" "$owner" "$verdict" "$roles" | tee -a "$OUT/packages.tsv"
done
