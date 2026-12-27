# TEST SCAFFOLDING: step-for-step local emulation of the CI signature-integrity-v4 chain with the exact pins. No network, host clock untouched.
import os, shutil, subprocess, sys, json, calendar, time
from pathlib import Path
O = Path(os.environ["O"]); W = O / "ci" / "w"; shutil.rmtree(W, ignore_errors=True); W.mkdir(parents=True)
B = Path.home() / "sync/git.partners/CentralInfraResearch"
R1 = "2a4d77f5aee1ba4cb72b2ef73ab0ef547de6d819"; OLDPIN = "837a113783e7ee05eb3e4488601f8662c7f4850f"
SUBJ = {  # name: (dir, repository, base, head)
 "research-core PR": (B/"research-core-2027", "CentralInfraResearch/research-core", "8c1ebc169e5e1158a8c5802705955c194d8de154", R1),
 ".github PR":       (B/"dotgithub-2027", "CentralInfraResearch/.github", "18e9b0dc3d6f84fed80dcd04d6426845160673a3", "8448eee2f6d474db295c4705135f6fa5ca9c70f5"),
 "merkle-ci PR":     (B/"merkle-ci-2027", "CentralInfraResearch/merkle-ci", "5eb0a283c24df72f3d2c98053cb64083585ec464", "94c7fcb8de481df17477d893001ff2fd4a6661b7"),
}
def sh(cmd, cwd=None, env=None):
    return subprocess.run(cmd, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
def checkout(src, rev, name):
    d = W / name; sh(["git", "clone", "-q", str(src), str(d)]); r = sh(["git", "checkout", "-q", "--detach", rev], d)
    assert r.returncode == 0, r.stdout; return d
rows = []
def report(label, expect, got_rc, note=""):
    got = "PASS" if got_rc == 0 else "FAIL"; ok = "as expected" if got == expect else "UNEXPECTED**"
    rows.append((label, expect, got, ok)); print(f"{label:<88} expect {expect:<4} got {got:<4} {ok:<13} {note[:120]}", flush=True)
def trusted_gates(core, label):
    t = sh([sys.executable, "-B", "tests/test_signing_v4.py"], core); m = sh([sys.executable, "-B", "tools/signing-v4/mutations.py"], core)
    n = [l for l in t.stdout.splitlines() if l.startswith("Ran ")]; 
    try: d = json.loads(m.stdout); surv = [k for k, v in d.items() if v["status"] == "SURVIVED"]; kil = sum(1 for v in d.values() if v["status"] == "KILLED")
    except Exception: surv, kil = ["unparsable"], 0
    report(f"{label}: trusted verifier regression tests ({n[0] if n else '?'})", "PASS", t.returncode)
    report(f"{label}: trusted verifier mutation suite ({kil} killed, survivors={surv})", "PASS", m.returncode or (1 if surv else 0))
def workflow_verify(label, subject_name, core, trust_rel, expect, attime=None, head=None, subj_override=None):
    src, repo, base, h = SUBJ[subject_name]; h = head or h
    sd = checkout(subj_override or src, h, f"s{len(rows)}")
    declared = json.loads((sd / "tools/signing-v4/repository.json").read_text())["repository"]
    if declared != repo: report(label + " [identity]", expect, 1, f"declared {declared} != {repo}"); return
    env = os.environ.copy()
    if attime: env["PATH"] = f"{O}/pp/clockbin:{env['PATH']}"; env["TEST_ATTIME_EPOCH"] = str(calendar.timegm(time.strptime(attime, "%Y-%m-%d")))
    p = sh([sys.executable, "-B", str(core / "tools/signing-v4/verify_range.py"), "--repo", str(sd), "--base", base, "--head", h, "--trust-dir", str(core / trust_rel)], W, env)
    report(label, expect, p.returncode, (p.stdout.strip().splitlines() or [""])[-1])
new_core = checkout(B/"research-core-2027", R1, "core-new"); old_core = checkout("https://github.com/CentralInfraResearch/research-core.git", OLDPIN, "core-old")
print("=== A. the OLD chain (reusable workflow 0ee8a6de -> research-core 837a113, --trust-dir trusted-core/trust/cic-2026)")
trusted_gates(old_core, "old pin")
for n in SUBJ: workflow_verify(f"OLD pin verifies the {n} (2027-signed commits)", n, old_core, "trust/cic-2026", "FAIL")
print("=== B. the NEW chain (reusable workflow 37609dc -> research-core 2a4d77f, --trust-dir trusted-core/trust)")
trusted_gates(new_core, "new pin")
for n in SUBJ: workflow_verify(f"NEW pin verifies the {n}", n, new_core, "trust", "PASS")
print("=== C. controls on the new chain")
SUBJ["merkle-ci PR"] = (SUBJ["merkle-ci PR"][0], SUBJ["merkle-ci PR"][1], "a30a8cc6713b743028cf5b526c7db46f4befccb6", SUBJ["merkle-ci PR"][3])
workflow_verify("NEW pin, 2026-era history (a30a8cc..5eb0a28), now", "merkle-ci PR", new_core, "trust", "PASS", head="5eb0a283c24df72f3d2c98053cb64083585ec464")
workflow_verify("NEW pin, 2026-era history (a30a8cc..5eb0a28), after the 2026 expiry (2027-01-02)", "merkle-ci PR", new_core, "trust", "FAIL", head="5eb0a283c24df72f3d2c98053cb64083585ec464", attime="2027-01-02")
SUBJ["merkle-ci PR"] = (SUBJ["merkle-ci PR"][0], SUBJ["merkle-ci PR"][1], "5eb0a283c24df72f3d2c98053cb64083585ec464", "94c7fcb8de481df17477d893001ff2fd4a6661b7")
workflow_verify("NEW pin, merkle-ci PR (2027-signed), after the 2026 expiry (2027-01-02)", "merkle-ci PR", new_core, "trust", "PASS", attime="2027-01-02")
workflow_verify("NEW pin, merkle-ci PR (2027-signed), after the 2027 expiry (2028-01-02)", "merkle-ci PR", new_core, "trust", "FAIL", attime="2028-01-02")
workflow_verify("NEW pin, merkle-ci PR, before the 2027 chain starts (2026-12-01)", "merkle-ci PR", new_core, "trust", "FAIL", attime="2026-12-01")
print("\nUNEXPECTED count:", sum(1 for r in rows if r[3] != "as expected"), "of", len(rows))
