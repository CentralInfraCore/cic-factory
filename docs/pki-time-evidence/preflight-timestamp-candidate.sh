#!/usr/bin/env bash
# Read-only preflight for the commit-evidence time-stamping candidate.
# Sends nothing, contacts no authority, uses no key. Exit 0 = the candidate is
# internally consistent; it does NOT mean sending is allowed (that needs the owner GO).
set -uo pipefail
cd "$(dirname "$0")" || exit 2
M=commit-evidence-manifest-CANDIDATE-2026-12-27.jsonl
D=corpus-descriptor-2026-12-27.json
R=corpus-refs-2026-12-27.txt
BOUNDARY="2026-12-31T13:22:39Z"
fail=0; ok() { echo "OK    $*"; }; bad() { echo "FAIL  $*"; fail=1; }
dm=$(sha256sum "$M" | cut -d' ' -f1); rd=$(sha256sum "$R" | cut -d' ' -f1)
want_m=$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1]))["manifest_sha256"])' "$D")
want_r=$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1]))["refs_file_sha256"])' "$D")
[ "$dm" = "$want_m" ] && ok "manifest digest equals the descriptor ($dm)" || bad "manifest digest differs from the descriptor"
[ "$rd" = "$want_r" ] && ok "refs-file digest equals the descriptor" || bad "refs-file digest differs from the descriptor"
sha256sum -c SHA256SUMS >/dev/null 2>&1 && ok "SHA256SUMS holds for all listed files" || bad "SHA256SUMS does not hold"
python3 -I - "$M" <<'PY' || fail=1
import json, sys, collections
rows = [json.loads(l) for l in open(sys.argv[1])]
shas = [r["commit"] for r in rows]
c = collections.Counter(r["verdict"] for r in rows)
def chk(name, cond): print(("OK    " if cond else "FAIL  ") + name); return cond
good = True
good &= chk(f"{len(rows)} lines, all unique commit SHAs", len(set(shas)) == len(rows))
good &= chk("sorted by (committer time claimed, sha)", [(r["committer_time_claimed"], r["commit"]) for r in rows] == sorted((r["committer_time_claimed"], r["commit"]) for r in rows))
good &= chk("every line has math-valid signatures (all blocks)", all(r["signature_math_valid"] for r in rows))
good &= chk("pins file present and its four anchor files match the recorded sha256", __import__("subprocess").run("python3 -I -c \"import json,hashlib;p=json.load(open('tsa-pins-2026-12-27.json'));import sys;sys.exit(0 if all(hashlib.sha256(open(a[k]['file'],'rb').read()).hexdigest()==a[k]['sha256'] for a in p['authorities'] for k in ('ca','tsa')) else 1)\"",shell=True).returncode==0)
good &= chk("certificates only 5ef739dc.. / 97053f43..", {r["cert_der_sha256"][:8] for r in rows} <= {"5ef739dc", "97053f43"})
four = [r for r in rows if r.get("known_finding")]
good &= chk("the four known v1-manifest findings are present and marked", len(four) == 4 and all(r["verdict"] == "UNBOUND_V1_DIGEST" for r in four))
good &= chk("all 160 unbound commits are kept with a verdict (159 v1 + 1 v4, v4 ticketed)", c.get("UNBOUND_V1_DIGEST")==159 and c.get("UNBOUND_V4_BINDING")==1 and [r["ticket"] for r in rows if r["verdict"]=="UNBOUND_V4_BINDING"]==["CentralInfraCore/CIC_Relay#344"])
print("INFO  verdicts:", dict(c))
sys.exit(0 if good else 1)
PY
d=$(mktemp -d); trap 'rm -rf "$d"' EXIT
q=$(openssl ts -query -digest "$dm" -sha256 -cert -out "$d/q.tsq" >/dev/null 2>&1 && openssl ts -query -in "$d/q.tsq" -text 2>/dev/null | sed -n 's/^ *[0-9a-f]\{4\} - \(.\{47\}\).*/\1/p' | tr -d ' \n-')
if [ "$q" = "$dm" ]; then
  ok "a local RFC 3161 request over the manifest digest builds and carries exactly that digest (throwaway, not kept, not sent)"
else bad "a local RFC 3161 request could not be built/checked"; fi
now=$(date -u +%s); b=$(date -u -d "$BOUNDARY" +%s)
echo "INFO  time to the chain boundary $BOUNDARY: $(( (b-now)/3600 )) h $(( ((b-now)%3600)/60 )) min"
[ "$now" -lt "$b" ] && ok "the boundary has not passed" || bad "the boundary has PASSED: a stamp can no longer precede it"
echo "NOTE  authority pins, the sender, the gate and the owner GO are NOT part of this preflight: sending stays HOLD"
[ "$fail" = 0 ] && echo "PREFLIGHT: CANDIDATE CONSISTENT (sending: HOLD, needs the owner GO)" || echo "PREFLIGHT: FAILED"
exit "$fail"
