# Proof that the original M02 security invariant ("a commit signed by a key the trust policy does not authorise is rejected") did not weaken.
import os, shutil, subprocess, sys, tempfile
from pathlib import Path
R = Path(os.environ["R"]); PY = os.environ["PY"]
ORIG_TEST = "test_unauthorized_signer_key_is_rejected"       # the original M02 test, unchanged
NEW_TEST = "test_authorized_key_with_other_subject_is_rejected"  # the retargeted M02 test
ROGUE = "test_unauthorized_leaf_under_the_trusted_chain_is_rejected"  # new: valid chain + matching subject + unauthorised key
VR = "tools/signing-v4/verify_range.py"
SKIP_SIGNER = ("    policy, root_bytes, intermediate_bytes = select_bundle(bundles, signer_spki(message))\n    verify_signer(message, policy, root_bytes, intermediate_bytes)\n",
               "    policy, root_bytes, intermediate_bytes = select_bundle(bundles, signer_spki(message))\n    pass  # mutation: skip verify_signer\n")
NO_SELECT_AUTH = ("    hits = [b for b in bundles if any(s[\"spki_sha256\"] == spki for s in b[0][\"authorized_signers\"])]\n",
                  "    hits = bundles[:1]  # mutation: no authorisation in the selection\n")
NO_SIGNER_AUTH = ("        authorized = [s for s in policy[\"authorized_signers\"] if s[\"spki_sha256\"] == spki_digest]\n        if len(authorized) != 1:\n            raise VerificationError(f\"unauthorized signer key: {spki_digest}\")\n        if f\"CN={authorized[0]['subject_cn']}\" not in subject:\n            raise VerificationError(\"certificate subject does not match the authorized signer\")\n",
                  "        pass  # mutation: no authorisation, no subject check in verify_signer\n")
def run(tree, test):
    p = subprocess.run([PY, "-B", "tests/test_signing_v4.py", f"CICSigningV4Tests.{test}"], cwd=tree, capture_output=True, text=True)
    last = [l for l in (p.stdout + p.stderr).splitlines() if l.startswith(("OK", "FAILED"))]
    return "survives (test passes)" if p.returncode == 0 else "KILLED (test fails)"
def tree_with(edits, src=None):
    t = Path(tempfile.mkdtemp(prefix="m02-")); shutil.copytree(src or R, t / "t", ignore=shutil.ignore_patterns(".git", "__pycache__"))
    f = t / "t" / VR; s = f.read_text()
    for old, new in edits:
        assert s.count(old) == 1, old[:60]; s = s.replace(old, new)
    f.write_text(s); return t / "t"
rows = []
def row(label, tree):
    rows.append((label, run(tree, ORIG_TEST), run(tree, NEW_TEST), run(tree, ROGUE))); print(f"{label:<66} | orig test: {rows[-1][1]:<22} | retargeted: {rows[-1][2]:<22} | rogue-leaf test: {rows[-1][3]}", flush=True)
# 0. the code before this change (origin/main) with the ORIGINAL mutant
old = Path(tempfile.mkdtemp(prefix="m02old-")) / "t"
subprocess.run(["git", "-C", str(R), "worktree", "add", "-q", "--detach", str(old), "origin/main"], check=True)
f = old / VR; s = f.read_text(); a = "    verify_signer(message, policy, root_bytes, intermediate_bytes)\n"; assert s.count(a) == 1
f.write_text(s.replace(a, "    pass  # mutation: skip signer trust\n")); shutil.copyfile(R / "tests/test_signing_v4.py", old / "tests/test_signing_v4.py")  # the new test file against the OLD verifier
print("--- BEFORE this change (origin/main), original M02 mutant: the original test is what kills it")
print(f"{'before: skip signer trust (original M02)':<66} | orig test: {run(old, ORIG_TEST):<22} | rogue-leaf test (ported to the old code): {run(old, ROGUE)}")
subprocess.run(["git", "-C", str(R), "worktree", "remove", "--force", str(old)], check=True)
print("--- AFTER (this branch): unmodified code")
row("unmodified two-bundle code", R)
print("--- AFTER: single-layer mutants (each layer alone is redundant: defence in depth)")
row("skip verify_signer (the original M02 text)", tree_with([SKIP_SIGNER]))
row("no authorisation in select_bundle (always the first bundle)", tree_with([NO_SELECT_AUTH]))
row("no authorisation/subject check inside verify_signer", tree_with([NO_SIGNER_AUTH]))
print("--- AFTER: the invariant itself (BOTH key-authorisation layers removed): the rogue-leaf test must kill it")
row("JOINT: no key authorisation in select_bundle AND none in verify_signer", tree_with([NO_SELECT_AUTH, NO_SIGNER_AUTH]))
