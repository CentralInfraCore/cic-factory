import importlib.util, json, shutil, subprocess, sys, hashlib, tempfile
from pathlib import Path
S = "chk/tools/signing-v4/verify_range.py"   # the ORIGINAL file with the proposed patch applied
spec = importlib.util.spec_from_file_location("vr", S); vr = importlib.util.module_from_spec(spec); spec.loader.exec_module(vr)
T = Path("trust"); M26 = Path("msg-0a21cf3.txt").read_text(); M27 = Path("msg-a1ca698.txt").read_text()

def spki(msg):
    c = vr.certificate_from_message(msg)
    p = subprocess.run(["openssl","x509","-noout","-pubkey"],input=c,capture_output=True).stdout
    d = subprocess.run(["openssl","pkey","-pubin","-outform","DER"],input=p,capture_output=True).stdout
    return hashlib.sha256(d).hexdigest()

def current(msg, tdir):                      # unchanged functions of the same file: ONE bundle
    pol, r, i = vr.read_trust(Path(tdir)); vr.verify_signer(msg, pol, r, i)

def proposed(msg, base):                     # PROPOSED code path, as patched
    bundles = vr.read_trust_set(Path(base))
    pol, r, i = vr.select_bundle(bundles, vr.signer_spki(msg)); vr.verify_signer(msg, pol, r, i)

res = []
def run(name, fn, expect_ok):
    try: fn(); ok = True; note = "accepted"
    except Exception as e: ok = False; note = str(e)[:110]
    res.append((name, "PASS" if ok == expect_ok else "FAIL**", "accepted" if ok else "rejected", note))

run("P1 today's code, 2026 commit, bundle cic-2026",        lambda: current(M26, T/"cic-2026"), True)
run("N1 today's code, 2027 commit, bundle cic-2026 (the observed push rejection)", lambda: current(M27, T/"cic-2026"), False)
run("P2 proposed selector, 2026 commit",                    lambda: proposed(M26, T), True)
run("P3 proposed selector, 2027 commit",                    lambda: proposed(M27, T), True)
# negatives on temp copies
def tmpcopy():
    t = Path(tempfile.mkdtemp(prefix="tp-")); shutil.copytree(T, t/"trust"); return t/"trust"
b = tmpcopy(); shutil.rmtree(b/"cic-2027"); run("N2 only the 2026 bundle present, 2027 commit", lambda: proposed(M27, b), False)
b = tmpcopy(); shutil.rmtree(b/"cic-2026"); run("N3 only the 2027 bundle present, 2026 commit (historical)", lambda: proposed(M26, b), False)
b = tmpcopy(); j = json.loads((b/"cic-2026/trust.json").read_text()); j["authorized_signers"].append(json.loads((b/"cic-2027/trust.json").read_text())["authorized_signers"][0]); (b/"cic-2026/trust.json").write_text(json.dumps(j))
run("N4 2027 key added to the 2026 bundle (wrong chain)",   lambda: proposed(M27, b), False)
b = tmpcopy(); j = json.loads((b/"cic-2027/trust.json").read_text()); j["root_sha256"] = "0"*64; (b/"cic-2027/trust.json").write_text(json.dumps(j))
run("N5 2027 root digest altered",                           lambda: proposed(M27, b), False)
b = tmpcopy(); (b/"cic-2027/developer-ca.pem").write_bytes((b/"cic-2027/developer-ca.pem").read_bytes()+b"\n")
run("N6 2027 intermediate file altered after pinning",       lambda: proposed(M27, b), False)
b = tmpcopy(); (b/"cic-2027/root.pem").write_bytes((b/"cic-2026/root.pem").read_bytes()); j = json.loads((b/"cic-2027/trust.json").read_text()); j["root_sha256"] = hashlib.sha256((b/"cic-2026/root.pem").read_bytes()).hexdigest(); (b/"cic-2027/trust.json").write_text(json.dumps(j))
run("N7 2027 bundle pointing at the 2026 root (digest re-pinned)", lambda: proposed(M27, b), False)
b = tmpcopy(); j = json.loads((b/"cic-2026/trust.json").read_text()); j["authorized_signers"][0]["spki_sha256"] = json.loads((b/"cic-2027/trust.json").read_text())["authorized_signers"][0]["spki_sha256"]; (b/"cic-2026/trust.json").write_text(json.dumps(j))
run("N8 same key authorised by two bundles (ambiguous)",     lambda: proposed(M27, b), False)
bad = M27.replace("MIIC", "MIID", 1)
run("N9 tampered embedded certificate",                      lambda: proposed(bad, T), False)
for r in res: print(f"{r[0]:<78} {r[1]:<7} {r[2]:<9} {r[3] if r[2]=='rejected' else ''}")
print("FAIL** count:", sum(1 for r in res if r[1] != "PASS"))
