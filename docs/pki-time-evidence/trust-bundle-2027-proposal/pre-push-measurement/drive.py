# TEST SCAFFOLDING for the full pre-push measurement: isolated clones, local bare remotes, no network, host clock untouched.
import os, shutil, subprocess, sys, calendar, time
from pathlib import Path
O = Path(os.environ["O"]); T = O / "pp" / "run"; SRC = Path(os.environ["SRC"])
FEATURE = os.environ["FEATURE_SHA"]; MAIN = "5eb0a283c24df72f3d2c98053cb64083585ec464"
shutil.rmtree(T, ignore_errors=True); T.mkdir(parents=True)
def sh(cmd, cwd=None, env=None, ok=True):
    p = subprocess.run(cmd, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if ok and p.returncode: raise SystemExit(f"FAILED: {' '.join(cmd)}\n{p.stdout[-800:]}")
    return p
def clone(name, rev):
    d = T / name; sh(["git", "clone", "-q", str(SRC), str(d)]); sh(["git", "checkout", "-q", "--detach", rev], d)
    sh(["git", "config", "user.name", "Gábor Z Sinkó"], d); sh(["git", "config", "user.email", "sinkog@centralinfracore.hu"], d)
    sh(["bash", "tools/init-hooks.sh"], d); return d
old = clone("old", MAIN); new = clone("new", FEATURE)
# one real 2027-signed v4 commit (real Vault key, signed by the clone's own commit-msg hook), on top of the 2026 main tip
sig = clone("signer", FEATURE); sh(["git", "checkout", "-q", "--detach", MAIN], sig)
(sig / "docs-probe-2027.txt").write_text("synthetic payload signed with the 2027 key\n"); sh(["git", "add", "docs-probe-2027.txt"], sig)
sh(["git", "commit", "-q", "-m", "probe: commit signed with the 2027 key"], sig)
C27 = sh(["git", "rev-parse", "HEAD"], sig).stdout.strip()
(sig / "docs-probe-unsigned.txt").write_text("unsigned\n"); sh(["git", "add", "docs-probe-unsigned.txt"], sig)
sh(["git", "-c", "core.hooksPath=/dev/null", "commit", "-q", "--no-verify", "-m", "probe: unsigned"], sig)
CUN = sh(["git", "rev-parse", "HEAD"], sig).stdout.strip()
for d in (old, new):
    sh(["git", "fetch", "-q", str(sig), C27, CUN], d)
BASE = "a30a8cc6713b743028cf5b526c7db46f4befccb6"
def epoch(s): return str(calendar.timegm(time.strptime(s, "%Y-%m-%d")))
res = []; n = [0]
def scenario(label, clone_dir, preload, refspec, expect, attime=None, tweak=None):
    n[0] += 1
    work = clone(f"w{n[0]}", FEATURE if clone_dir is new else MAIN)   # fresh isolated clone per scenario
    for r in (C27, CUN): sh(["git", "fetch", "-q", str(sig), r], work)
    if tweak: tweak(work)
    bare = T / f"r{n[0]}.git"; sh(["git", "init", "--bare", "-q", str(bare)])
    sh(["git", "remote", "remove", "origin"], work, ok=False); sh(["git", "remote", "add", "origin", f"file://{bare}"], work)
    env = os.environ.copy(); env["CIC_V4_TEST_ALLOW_FILE_REMOTE"] = "1"
    if preload: sh(["git", "push", "-q", "--no-verify", "origin", f"{preload}:refs/heads/main"], work, env=env)
    before = sh(["git", "--git-dir", str(bare), "for-each-ref"]).stdout
    if attime:
        env["PATH"] = f"{O}/pp/clockbin:{env['PATH']}"; env["TEST_ATTIME_EPOCH"] = epoch(attime)
    p = sh(["git", "push", "origin", refspec], work, env=env, ok=False)
    after = sh(["git", "--git-dir", str(bare), "for-each-ref"]).stdout
    got = "ACCEPT" if p.returncode == 0 else "REJECT"
    state = "remote advanced" if after != before else "remote unchanged"
    lines = [l for l in p.stdout.splitlines() if "pre-push" in l and "provenance" not in l]
    note = (lines[-1] if lines else p.stdout.strip().splitlines()[-1])[:150]
    ok = "PASS" if got == expect and ((got == "REJECT") == (state == "remote unchanged")) else "FAIL**"
    res.append((label, expect, got, state, ok, note)); print(f"{label:<74} {expect:<7} {got:<7} {state:<17} {ok:<7} {note}", flush=True)
for variant, d in (("OLD(main)", old), ("NEW(feature)", new)):
    print(f"\n=== {variant}")
    scenario(f"{variant} R1 2026 chain, now: real 2026 history, new ref", d, BASE, f"{MAIN}:refs/heads/r1", "ACCEPT")
    scenario(f"{variant} R2 2026 chain, after expiry (2027-01-02): same push", d, BASE, f"{MAIN}:refs/heads/r2", "REJECT", attime="2027-01-02")
    scenario(f"{variant} R3 2027 chain, now: 2027-signed commit, fast-forward", d, MAIN, f"{C27}:refs/heads/main", "ACCEPT" if variant.startswith("NEW") else "REJECT")
for label, kw in (
    ("R4 2027 chain, after 2026 expiry (2027-01-02): fast-forward", dict(attime="2027-01-02", expect="ACCEPT")),
    ("R5 2027 chain, after its own expiry (2028-01-02): fast-forward", dict(attime="2028-01-02", expect="REJECT")),
    ("R6 2027 chain, before its start (2026-12-01): fast-forward", dict(attime="2026-12-01", expect="REJECT"))):
    scenario(f"NEW(feature) {label}", new, MAIN, f"{C27}:refs/heads/main", **kw)
scenario("NEW(feature) R7 2026 history + 2027 commit together, now (new ref)", new, BASE, f"{C27}:refs/heads/r7", "ACCEPT")
scenario("NEW(feature) R8 2026 commits fast-forward after expiry (2027-01-02)", new, BASE, f"{MAIN}:refs/heads/main", "REJECT", attime="2027-01-02")
scenario("NEW(feature) R9 unsigned commit, now", new, MAIN, f"{CUN}:refs/heads/main", "REJECT")
def rm27(w): shutil.rmtree(w / "trust/cic-2027")
def amb(w):
    import json
    j27 = json.loads((w / "trust/cic-2027/trust.json").read_text()); p = w / "trust/cic-2026/trust.json"; j = json.loads(p.read_text())
    j["authorized_signers"].append(j27["authorized_signers"][0]); p.write_text(json.dumps(j))
def tamper(w): p = w / "trust/cic-2027/root.pem"; p.write_bytes(p.read_bytes() + b"\n")
def stray(w): (w / "trust/stray.txt").write_text("x\n")
scenario("NEW(feature) R10 cic-2027 bundle removed: 2027 commit", new, MAIN, f"{C27}:refs/heads/main", "REJECT", tweak=rm27)
scenario("NEW(feature) R11 2027 key also authorised by the 2026 bundle (ambiguous)", new, MAIN, f"{C27}:refs/heads/main", "REJECT", tweak=amb)
scenario("NEW(feature) R12 cic-2027 root.pem changed after pinning", new, MAIN, f"{C27}:refs/heads/main", "REJECT", tweak=tamper)
scenario("NEW(feature) R13 stray file in trust/", new, MAIN, f"{C27}:refs/heads/main", "REJECT", tweak=stray)
print("\nFAIL** count:", sum(1 for r in res if r[4] != "PASS"), "of", len(res))
