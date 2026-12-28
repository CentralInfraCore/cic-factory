#!/usr/bin/env bash
# Verifies, offline, the one chain a relay recorded since the listed ones: builds the package from the recorded chain, hands it with the
# release's verifier material to the independent verifier (scripts/wp4_verify_packages.verify over o1verify) and prints its answer.
#   verify-real.sh <release> <outdir> <response-file> <known-chains-file> [kind]
set -euo pipefail
. "$(dirname "$0")/_lib.sh"
eval "RELAY_TREE=$RELAY_TREE"
REL=$RT/rel/${1:?}; OUT=${2:?}; RESP=${3:?}; KNOWN=${4:?}; KIND=${5:-}
[ ! -e "$OUT" ] || { echo "REFUSED: $OUT exists" >&2; exit 2; }
mkdir -p "$OUT/trace"
docker exec "cic-real-relay" tar -C /run-demo -cf - trace | tar -x -C "$OUT"
if [ ! -x "$RT/bin/o1verify" ]; then
  docker run --rm -i --network none --log-driver none -u "$(id -u):$(id -g)" -e HOME=/tmp -e GOFLAGS=-buildvcs=false -e GOTOOLCHAIN=local -e CGO_ENABLED=0 -e GOPROXY=off -e GOCACHE=/gc \
    -v "$HOME/.cache/cic-v0/gomod:/go/pkg/mod:ro" -v "$HOME/.cache/cic-v0/gocache:/gc" -v "$RELAY_TREE:/src:ro" -v "$RT/bin:/out" -w /src "$GO_IMAGE" go build -trimpath -o /out/o1verify ./cmd/o1verify </dev/null
fi
# the write evidence the relay holds (adoption, binding and create packages): each one the independent package verifier accepts under its kind's
# policy is handed to the chain verifier, which recomputes a reference resolution from their ledger (only a chain that closed one needs them)
mkdir -p "$OUT/state"
docker exec "cic-real-relay" tar -C /run-demo/state -cf - packages 2>/dev/null | tar -x -C "$OUT/state" 2>/dev/null || true
if [ ! -x "$RT/bin/m5verify" ]; then
  docker run --rm -i --network none --log-driver none -u "$(id -u):$(id -g)" -e HOME=/tmp -e GOFLAGS=-buildvcs=false -e GOTOOLCHAIN=local -e CGO_ENABLED=0 -e GOPROXY=off -e GOCACHE=/gc \
    -v "$HOME/.cache/cic-v0/gomod:/go/pkg/mod:ro" -v "$HOME/.cache/cic-v0/gocache:/gc" -v "$RELAY_TREE:/src:ro" -v "$RT/bin:/out" -w /src "$GO_IMAGE" go build -trimpath -o /out/m5verify ./cmd/m5verify </dev/null
fi
WRITE_PKGS=""
for dir in "$OUT"/state/packages/*; do
  [ -f "$dir/manifest.json" ] || continue
  base=$(basename "$dir"); case "$base" in adoption-*) pk=adoption;; binding-*) pk=binding;; create-*) pk=create;; update-attempt-*) continue;; update-*) pk=update;; *) continue;; esac
  for obj in vcn subnet instance; do
    pol=$REL/config/package-policy.json; [ "$obj" = vcn ] || pol=$REL/config/$obj-package-policy.json
    if "$RT/bin/m5verify" --kind "$pk" --package "$dir" --policy "$pol" >/dev/null 2>&1; then WRITE_PKGS="$WRITE_PKGS$pk:$dir:$pol"$'\n'; break; fi
  done
done
export WRITE_PKGS
# the effective-configuration profile the operator pinned for the kind, when the release has one: its digest is pinned to the verifier and the
# document is handed in with the evidence objects (content-addressed: a document that is not the pinned one is refused as altered)
export EFFECTIVE_PROFILE_FILE=""
[ -z "$KIND" ] || [ ! -f "$REL/config/$KIND-profile.json" ] || EFFECTIVE_PROFILE_FILE="$REL/config/$KIND-profile.json"
python3 -I -B - "$OUT" "$REL/verify" "$RESP" "$KNOWN" "$RELAY_TREE" "$RT/bin/o1verify" "$KIND" <<'PY'
import hashlib, json, pathlib, shutil, sys
kind = sys.argv[7]
out, verify, resp, known, repo, verifier = (pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), pathlib.Path(sys.argv[4]), sys.argv[5], pathlib.Path(sys.argv[6]).resolve())
sys.path.insert(0, repo + "/scripts"); sys.dont_write_bytecode = True
import wp4_verify_packages as wp4
trace = out / "trace"
chains = sorted(p.name[:-5] for p in trace.glob("*.json") if p.name.count(".") == 1)
seen = set(known.read_text().split()) if known.exists() else set()
new = [c for c in chains if c not in seen]
assert len(new) == 1, "new chains: %d" % len(new)
chain = new[0]
package = out / "package"; package.mkdir()
for part in ("", ".interactions", ".decisions", ".contexts", ".persistence", ".attestation"):
    shutil.copy(trace / (chain + part + ".json"), package / ((part or ".artifact")[1:] + ".json"))
shutil.copytree(trace / "objects", package / "objects")
shutil.copytree(verify, package, dirs_exist_ok=True)
if kind:
    # the kind's own materialization manifest, its signature and its authored document replace the VCN's
    for f in (verify / "kinds" / kind).iterdir():
        shutil.copy(f, package / f.name)
    shutil.rmtree(package / "kinds")
import os
extra = []
for spec in os.environ.get("WRITE_PKGS", "").split():
    extra += ["--write-package", spec]
profile = os.environ.get("EFFECTIVE_PROFILE_FILE", "")
if profile:
    raw = pathlib.Path(profile).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    (package / "objects" / digest).write_bytes(raw)
    extra += ["--accept-effective-config-profile", "sha256:" + digest]
code, result = wp4.verify(package.resolve(), verifier, None, extra)
(out / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
r = result["result"]
text = resp.read_text()
verdict = [v for v in ("CONFORMANT", "DRIFT") if '"%s"' % v in text]
print("chain", chain[:12], "| verdict:", verdict, "| evidence:", r["evidence_verdict"], "| acceptance:", r["acceptance"], "| full_acceptance:", r["full_acceptance"])
with known.open("a") as f:
    f.write(chain + "\n")
PY
