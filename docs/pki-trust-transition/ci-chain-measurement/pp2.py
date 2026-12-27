# TEST SCAFFOLDING: full local pre-push (real installed hooks, local bare remotes) for the three prepared repositories, old and new code.
import os, shutil, subprocess, sys, calendar, time
from pathlib import Path
O = Path(os.environ["O"]); T = O / "ci" / "pp"; shutil.rmtree(T, ignore_errors=True); T.mkdir(parents=True)
B = Path.home() / "sync/git.partners/CentralInfraResearch"
REPOS = {  # dir, origin/main sha, feature head
 "research-core": (B/"research-core-2027", "8c1ebc169e5e1158a8c5802705955c194d8de154", "2a4d77f5aee1ba4cb72b2ef73ab0ef547de6d819"),
 ".github": (B/"dotgithub-2027", "18e9b0dc3d6f84fed80dcd04d6426845160673a3", "8448eee2f6d474db295c4705135f6fa5ca9c70f5"),
 "merkle-ci": (B/"merkle-ci-2027", "5eb0a283c24df72f3d2c98053cb64083585ec464", "94c7fcb8de481df17477d893001ff2fd4a6661b7"),
}
def sh(c, cwd=None, env=None, ok=True):
    p = subprocess.run(c, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if ok and p.returncode: raise SystemExit(f"FAILED {' '.join(c)}\n{p.stdout[-600:]}")
    return p
n = [0]; bad = [0]
def case(label, name, which, mode, expect, attime=None):
    src, main, head = REPOS[name]; n[0] += 1
    d = T / f"c{n[0]}"; sh(["git", "clone", "-q", str(src), str(d)]); rev = head if which == "NEW" else main
    sh(["git", "checkout", "-q", "--detach", rev], d); sh(["git", "config", "user.name", "Gábor Z Sinkó"], d); sh(["git", "config", "user.email", "sinkog@centralinfracore.hu"], d)
    sh(["git", "fetch", "-q", str(src), head], d); sh(["bash", "tools/init-hooks.sh"], d)
    bare = T / f"r{n[0]}.git"; sh(["git", "init", "--bare", "-q", str(bare)]); sh(["git", "remote", "remove", "origin"], d, ok=False); sh(["git", "remote", "add", "origin", f"file://{bare}"], d)
    env = os.environ.copy(); env["CIC_V4_TEST_ALLOW_FILE_REMOTE"] = "1"
    sh(["git", "push", "-q", "--no-verify", "origin", f"{main}:refs/heads/main"], d, env=env)          # setup only
    if attime: env["PATH"] = f"{O}/pp/clockbin:{env['PATH']}"; env["TEST_ATTIME_EPOCH"] = str(calendar.timegm(time.strptime(attime, "%Y-%m-%d")))
    ref = "refs/heads/feature" if mode == "new-ref" else "refs/heads/main"
    before = sh(["git", "--git-dir", str(bare), "for-each-ref"]).stdout
    p = sh(["git", "push", "origin", f"{head}:{ref}"], d, env=env, ok=False)
    after = sh(["git", "--git-dir", str(bare), "for-each-ref"]).stdout
    got = "ACCEPT" if p.returncode == 0 else "REJECT"; st = "advanced" if after != before else "unchanged"
    line = [l for l in p.stdout.splitlines() if "pre-push" in l and "provenance" not in l]; note = (line[-1] if line else "")[:110]
    ok = "ok" if got == expect and ((got == "REJECT") == (st == "unchanged")) else "UNEXPECTED**"; bad[0] += ok != "ok"
    print(f"{name:<14}{which:<4} {label:<58} expect {expect:<7} got {got:<7} remote {st:<10} {ok:<12} {note}", flush=True)
for name in REPOS:
    case("FF update of an existing branch, now", name, "NEW", "update", "ACCEPT")
    case("FF update of an existing branch, after 2026 expiry (2027-01-02)", name, "NEW", "update", "ACCEPT", "2027-01-02")
    case("NEW branch (baseline-relative history), now", name, "NEW", "new-ref", "ACCEPT")
    case("NEW branch (baseline-relative history), after 2026 expiry", name, "NEW", "new-ref", "REJECT", "2027-01-02")
    case("FF update, the OLD hook code of the same repository, now", name, "OLD", "update", "REJECT")
print("\nUNEXPECTED:", bad[0], "of", n[0])
