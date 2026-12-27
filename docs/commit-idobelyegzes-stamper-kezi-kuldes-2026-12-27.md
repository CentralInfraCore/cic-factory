# Stamper egyszeri, kézi küldése: javított eljárás, GO-rekord, visszaellenőrzés, offline csomag (2026-12-27)

**Előkészítés. Semmi nem lett elküldve a valódi Stamper felé** (a teszteléshez helyi, kamu hatóságot használtam: `pki-time-evidence/negative-controls-2026-12-27.txt`).
Új program vagy általános rendszerfunkció nincs: négy shell-blokk (`bash <<'EOS'`), amelyek csak `curl`, `openssl`, `sha256sum`, `git` parancsokat hívnak.
Minden blokk `set -euo pipefail` alatt fut, **minden sikertelen ellenőrzés `STOP:` üzenettel és nem nulla kilépési kóddal végződik**.

## 0. Mit javítottam az előző változaton (a három reprodukált shell-hiba, mind le is mérve)

| # | Hiba | Hatás | Javítás |
|---|---|---|---|
| 1 | `( set -eu … ) 2>&1 \| tee verify.log` | a cső kilépési kódja a `tee`-é: a **bukott visszaellenőrzés is 0-val végződött** | nincs `tee`-cső; a napló fájlba megy, a kilépési kódot a blokk külön begyűjti és `die`-jal továbbítja |
| 2 | `[ a ] && [ b ]` `set -e` alatt | ha `a` hamis, a lista nem lép ki: az **időablak-ellenőrzés kimaradt** | minden ellenőrzés külön sor, `[ … ] \|\| die` |
| 3 | `curl … \| tee http_status` és a próba-nonce csak `echo` | a **curl hibája elveszett**, a nonce-eltérés nem buktatott | nincs cső; `\|\| rc=$?` begyűjtés + `die`; a nonce-egyezés `[ … = … ] \|\| die` |

Ugyanitt: a preflight és a küldés **egy blokk** (nem külön, megkerülhető lépések), `curl -q` + `env -i` (nincs `.curlrc`/környezetből örökölt újrapróbálás vagy átirányítás-követés),
a GO-rekord gépi ellenőrzése, a próba-szabály és az offline csomag digestlistája. Ha a tulajdonos a kimeneti kódját máshol dolgozza fel: az utolsó parancs kilépési kódja a mérvadó.

Tesztelt blokkok SHA-256-ja (a doksiban lévő szöveg bájtazonos a teszteltekkel): send `c44b798dcd3a83a92bbbe30e734d45255942cecbf2b22f84b294fc2a3898634f`, probe `2a2e5fefa1bfd6a04770ed80ce12a926d07f7a1008e0419d3d67a2ed319538c0`, verify `1c6bd21f59f53c3ddf4c5627ec5f6fab1da9eea970c93b47e9d04db0c722bf4f`, package `d4fe654ba44466f7121b7c7e2b80345feff741c0b7ea0eb84090ddfdc9a6c28d`.

## 1. A tulajdonosi GO-rekord (a blokkok gépileg ellenőrzik)

Sablon: `pki-time-evidence/go-record-stamper-TEMPLATE-2026-12-27.yaml`. A tulajdonos a `$HOME/pki-stamps/commit-evidence-2026-12-27/go-record.yaml` helyre másolja, és kitölti:
`approved: true`, `date`, `send_not_before`, `package_commit` (a csomagot tartalmazó commit teljes azonosítója). A preflight **soronként pontosan** ellenőrzi:
`approved: true`, `authority: Stamper`, `max_requests: 1`, **`request_sha256: 46c72d4d5b9ebfc2858593493aaba909540f8603441fea698f23834df9af6ebf`** (a teljes, 70 bájtos kérés-fájl SHA-256-ja),
`manifest_sha256: {3d3ee027…6e0a}`, és hogy a `package_commit` létezik, őse a HEAD-nek, **és a csomag azóta nem változott** (a HEAD más, csomagon kívüli commitokkal előrébb lehet).
A kérés-fájl bájtjai (`requests/request-stamper-2026-12-27.tsq`, nonce `0x9A5DA0AE24609D1B`) és a manifest változatlanok.

## 2. Küldés (preflight + claim + egy kérés, egyetlen blokk)

A `ELKULDOM=igen` a tulajdonos kifejezett szava; nélküle megáll. Az előfeltételek a blokkon belül, a küldés előtt, **kikerülhetetlenül** futnak: GO-rekord, tiszta csomag, kérés- és manifest-digest, `SHA256SUMS`,
a csomag-preflight (`CANDIDATE CONSISTENT` **és** 0 kilépési kód), ≥12 óra a határidőig, trust-környezet üres, a Stamper oldalai/tanúsítványa = pinek, a preflight legfeljebb 120 s-cel a küldés előtt, claim (`mkdir`): második küldés nincs.
A válasz bájtjai változatlanul, csak olvasható fájlban maradnak; a küldési/fogadási idő, a HTTP-állapot, a curl kilépési kód és a digestlista (`SHA256SUMS.reply`) azonnal rögzül.

```bash
ELKULDOM=igen bash <<'EOS'
# === SEND: the one manual Stamper request over the manifest digest ===
# usage:  ELKULDOM=igen bash <<'EOS' ... EOS      (only after the owner's GO record is in place: $EV/go-record.yaml)
set -euo pipefail
LOGF=/dev/null
die() { echo "STOP: $*" | tee -a "$LOGF" >&2; exit 1; }
say() { echo "$*" | tee -a "$LOGF"; }
WD=$HOME/sync/claude_factory/CIC/workdir
PKG=$WD/docs/pki-time-evidence
EV=$HOME/pki-stamps/commit-evidence-2026-12-27
D=$EV/stamper
URL=https://timestamp.stamper.itconsult.co.uk/stamp-tsa
MAN_SHA=3d3ee0274365cfaede85d7a5ed3e8e01b7d6d838584da62f3b325ac2c3ae6e0a
DEADLINE='2026-12-31 13:22:39'
CA=$PKG/tsa-anchors/stamper-ca.pem
TSA=$PKG/tsa-anchors/stamper-tsa.pem
CURL_SAFE=(env -i PATH=/usr/bin:/bin LC_ALL=C HOME=/nonexistent curl -q --proto '=https' --tlsv1.2 --retry 0 --max-redirs 0)
REQ_SHA=46c72d4d5b9ebfc2858593493aaba909540f8603441fea698f23834df9af6ebf
# --- PREFLIGHT: the send cannot start without it; every failed check ends the script with a non-zero exit code ---
preflight() {   # $1 = owner GO record, $2 = request file, $3 = expected SHA-256 of the WHOLE request file
  local go=$1 req=$2 want=$3 pc nb out f u T
  [ -z "$(env | grep -E '^(SSL_CERT|OPENSSL_CONF|CURL_CA|REQUESTS_CA)' || true)" ] || die "trust-related environment variable set"
  [ -f "$go" ] || die "no GO record: $go"
  for l in "approved: true" "authority: Stamper" "max_requests: 1" "request_sha256: $want" "manifest_sha256: $MAN_SHA"; do
    grep -qxF "$l" "$go" || die "the GO record lacks the exact line: $l"
  done
  pc=$(sed -n 's/^package_commit: //p' "$go"); [[ "$pc" =~ ^[0-9a-f]{40}$ ]] || die "package_commit is not a full commit id"
  git -C "$WD" cat-file -e "$pc^{commit}" || die "package_commit is unknown"
  git -C "$WD" merge-base --is-ancestor "$pc" HEAD || die "package_commit is not an ancestor of HEAD"
  git -C "$WD" diff --quiet "$pc" HEAD -- docs/pki-time-evidence 'docs/commit-idobelyegzes-*' || die "the package changed since the GO commit"
  nb=$(sed -n 's/^send_not_before: //p' "$go"); [ -n "$nb" ] || die "send_not_before missing in the GO record"
  [ "$(date -u +%s)" -ge "$(date -u -d "$nb" +%s)" ] || die "before send_not_before"
  [ -z "$(git -C "$WD" status --porcelain -- docs/pki-time-evidence docs/commit-idobelyegzes-*)" ] || die "the package is not clean"
  [ "$(sha256sum "$req" | cut -d' ' -f1)" = "$want" ] || die "request digest differs from the GO"
  [ "$(sha256sum "$PKG/commit-evidence-manifest-CANDIDATE-2026-12-27.jsonl" | cut -d' ' -f1)" = "$MAN_SHA" ] || die "manifest digest differs from the GO"
  ( cd "$PKG" && sha256sum -c SHA256SUMS >/dev/null ) || die "SHA256SUMS does not hold"
  out=$( cd "$PKG" && ./preflight-timestamp-candidate.sh 2>/dev/null ) || die "package preflight exited non-zero"
  printf '%s\n' "$out" | grep -qF "CANDIDATE CONSISTENT" || die "package preflight is not CONSISTENT"
  [ $(( $(date -u +%s) + 43200 )) -lt "$(date -u -d "$DEADLINE" +%s)" ] || die "less than 12 hours to the deadline"
  T=$(mktemp -d)
  while read -r f u; do
    "${CURL_SAFE[@]}" -fsS --max-time 40 -o "$T/$f" "$u" < /dev/null || { rm -rf "$T"; die "download failed: $u"; }
  done <<'LIST'
stamper-home.html https://stamper.itconsult.co.uk/
stamper-terms.html https://stamper.itconsult.co.uk/terms.html
stamper-stamp-tsa.html https://stamper.itconsult.co.uk/stamp-tsa.html
stamper-ca.pem https://stamper.itconsult.co.uk/keys/stamper-ca.pem
LIST
  ( cd "$T" && sha256sum -c "$PKG/stamper-pins.sha256" >/dev/null ) || { rm -rf "$T"; die "a Stamper page or certificate differs from its pin"; }
  rm -rf "$T"
  PF_EPOCH=$(date -u +%s)
  say "PREFLIGHT OK $(date -u +%FT%TZ) request=$want commit=$pc"
}
umask 077; mkdir -p "$EV"
LOGF=$EV/send-$(date -u +%s).log
[ "${ELKULDOM:-}" = igen ] || die "no explicit send word (ELKULDOM=igen)"
preflight "$EV/go-record.yaml" "$PKG/requests/request-stamper-2026-12-27.tsq" "$REQ_SHA"
# the probe rule: a probe that exists but did not fully succeed blocks the real request; a GO that requires a probe needs its OK
if grep -qxF 'probe: required' "$EV/go-record.yaml"; then [ -f "$EV/probe/PROBE_OK" ] || die "the GO requires a successful probe"; fi
if [ -e "$EV/probe" ]; then
  [ ! -e "$EV/probe/PROBE_FAILED" ] || die "the probe failed: the real request must not start"
  [ -f "$EV/probe/PROBE_OK" ] || die "the probe is incomplete: the real request must not start"
fi
[ $(( $(date -u +%s) - PF_EPOCH )) -lt 120 ] || die "the preflight is older than 120 s: repeat"
mkdir "$D" || die "this request was already used (claim exists): no second send"
cp "$PKG/requests/request-stamper-2026-12-27.tsq" "$D/request.tsq"
[ "$(sha256sum "$D/request.tsq" | cut -d' ' -f1)" = "$REQ_SHA" ] || die "request copy digest"
cp "$EV/go-record.yaml" "$D/go-record.yaml"
chmod 444 "$D/request.tsq" "$D/go-record.yaml"
: > "$D/response.tsr"; : > "$D/response.headers"
date -u +%s > "$D/sent_epoch"; date -u +%FT%TZ > "$D/sent_utc"
rc=0
"${CURL_SAFE[@]}" -sS --max-time 90 -H "Content-Type: application/timestamp-query" --data-binary @"$D/request.tsq" \
  -D "$D/response.headers" -o "$D/response.tsr" -w '%{http_code}' "$URL" > "$D/http_status" || rc=$?
date -u +%s > "$D/received_epoch"; date -u +%FT%TZ > "$D/received_utc"
echo "$rc" > "$D/curl_exit"
( cd "$D" && sha256sum request.tsq go-record.yaml response.tsr response.headers http_status curl_exit sent_epoch sent_utc received_epoch received_utc > SHA256SUMS.reply )
chmod 444 "$D"/*
[ "$rc" -eq 0 ] || die "curl failed ($rc): the request is spent, the remains are kept, no resend"
[ "$(cat "$D/http_status")" = 200 ] || die "HTTP status $(cat "$D/http_status"), not 200: the request is spent, the reply is kept, no resend"
say "SENT, reply kept byte for byte in $D (next: the verify block)"
EOS
```

- Nincs újrapróbálás, átirányítás-követés, tömörítés; a `curl -q` + `env -i` kizárja a `~/.curlrc` és a környezet hatását. Nem-200 vagy curl-hiba esetén a kérés **elégett**, a maradvány megmarad, **új GO nélkül nincs újabb kérés**.

## 3. Opcionális próba (CSAK külön tulajdonosi GO-val; most nincs engedélyezve)

Sablon: `go-record-stamper-probe-TEMPLATE-2026-12-27.yaml` (a próba-kérés SHA-256-ja `956ba0f7e89013ffef493e213e70c47ad8ba97832306cc8b6c9eae36cbdf6c64`, 32 véletlen bájt, azonos kérés-alak). A próba **nem** a manifest digestjét küldi.
**Sikertelen próba (nem 200, nem elfogadott, nonce nem tér vissza, nem verifikálódik, vagy félbemaradt) után a valódi küldés megtagadja a futást** (`PROBE_FAILED`/hiányzó `PROBE_OK`); ha a GO `probe: required`, sikeres próba nélkül sincs küldés.

```bash
ELKULDOM_PROBE=igen bash <<'EOS'
# === PROBE (optional, only with its OWN owner GO: $EV/go-record-probe.yaml): 32 random bytes, same request shape ===
# usage:  ELKULDOM_PROBE=igen bash <<'EOS' ... EOS
set -euo pipefail
LOGF=/dev/null
die() { echo "STOP: $*" | tee -a "$LOGF" >&2; exit 1; }
say() { echo "$*" | tee -a "$LOGF"; }
WD=$HOME/sync/claude_factory/CIC/workdir
PKG=$WD/docs/pki-time-evidence
EV=$HOME/pki-stamps/commit-evidence-2026-12-27
D=$EV/stamper
URL=https://timestamp.stamper.itconsult.co.uk/stamp-tsa
MAN_SHA=3d3ee0274365cfaede85d7a5ed3e8e01b7d6d838584da62f3b325ac2c3ae6e0a
DEADLINE='2026-12-31 13:22:39'
CA=$PKG/tsa-anchors/stamper-ca.pem
TSA=$PKG/tsa-anchors/stamper-tsa.pem
CURL_SAFE=(env -i PATH=/usr/bin:/bin LC_ALL=C HOME=/nonexistent curl -q --proto '=https' --tlsv1.2 --retry 0 --max-redirs 0)
PROBE_SHA=956ba0f7e89013ffef493e213e70c47ad8ba97832306cc8b6c9eae36cbdf6c64
# --- PREFLIGHT: the send cannot start without it; every failed check ends the script with a non-zero exit code ---
preflight() {   # $1 = owner GO record, $2 = request file, $3 = expected SHA-256 of the WHOLE request file
  local go=$1 req=$2 want=$3 pc nb out f u T
  [ -z "$(env | grep -E '^(SSL_CERT|OPENSSL_CONF|CURL_CA|REQUESTS_CA)' || true)" ] || die "trust-related environment variable set"
  [ -f "$go" ] || die "no GO record: $go"
  for l in "approved: true" "authority: Stamper" "max_requests: 1" "request_sha256: $want" "manifest_sha256: $MAN_SHA"; do
    grep -qxF "$l" "$go" || die "the GO record lacks the exact line: $l"
  done
  pc=$(sed -n 's/^package_commit: //p' "$go"); [[ "$pc" =~ ^[0-9a-f]{40}$ ]] || die "package_commit is not a full commit id"
  git -C "$WD" cat-file -e "$pc^{commit}" || die "package_commit is unknown"
  git -C "$WD" merge-base --is-ancestor "$pc" HEAD || die "package_commit is not an ancestor of HEAD"
  git -C "$WD" diff --quiet "$pc" HEAD -- docs/pki-time-evidence 'docs/commit-idobelyegzes-*' || die "the package changed since the GO commit"
  nb=$(sed -n 's/^send_not_before: //p' "$go"); [ -n "$nb" ] || die "send_not_before missing in the GO record"
  [ "$(date -u +%s)" -ge "$(date -u -d "$nb" +%s)" ] || die "before send_not_before"
  [ -z "$(git -C "$WD" status --porcelain -- docs/pki-time-evidence docs/commit-idobelyegzes-*)" ] || die "the package is not clean"
  [ "$(sha256sum "$req" | cut -d' ' -f1)" = "$want" ] || die "request digest differs from the GO"
  [ "$(sha256sum "$PKG/commit-evidence-manifest-CANDIDATE-2026-12-27.jsonl" | cut -d' ' -f1)" = "$MAN_SHA" ] || die "manifest digest differs from the GO"
  ( cd "$PKG" && sha256sum -c SHA256SUMS >/dev/null ) || die "SHA256SUMS does not hold"
  out=$( cd "$PKG" && ./preflight-timestamp-candidate.sh 2>/dev/null ) || die "package preflight exited non-zero"
  printf '%s\n' "$out" | grep -qF "CANDIDATE CONSISTENT" || die "package preflight is not CONSISTENT"
  [ $(( $(date -u +%s) + 43200 )) -lt "$(date -u -d "$DEADLINE" +%s)" ] || die "less than 12 hours to the deadline"
  T=$(mktemp -d)
  while read -r f u; do
    "${CURL_SAFE[@]}" -fsS --max-time 40 -o "$T/$f" "$u" < /dev/null || { rm -rf "$T"; die "download failed: $u"; }
  done <<'LIST'
stamper-home.html https://stamper.itconsult.co.uk/
stamper-terms.html https://stamper.itconsult.co.uk/terms.html
stamper-stamp-tsa.html https://stamper.itconsult.co.uk/stamp-tsa.html
stamper-ca.pem https://stamper.itconsult.co.uk/keys/stamper-ca.pem
LIST
  ( cd "$T" && sha256sum -c "$PKG/stamper-pins.sha256" >/dev/null ) || { rm -rf "$T"; die "a Stamper page or certificate differs from its pin"; }
  rm -rf "$T"
  PF_EPOCH=$(date -u +%s)
  say "PREFLIGHT OK $(date -u +%FT%TZ) request=$want commit=$pc"
}
umask 077; mkdir -p "$EV"
LOGF=$EV/probe-$(date -u +%s).log
[ "${ELKULDOM_PROBE:-}" = igen ] || die "no explicit probe word (ELKULDOM_PROBE=igen)"
PREQ=$PKG/requests/probe-stamper-2026-12-27.tsq
preflight "$EV/go-record-probe.yaml" "$PREQ" "$PROBE_SHA"
P=$EV/probe
mkdir "$P" || die "the probe was already used (claim exists)"
trap 'rc=$?; if [ "$rc" -ne 0 ]; then : > "$P/PROBE_FAILED"; fi' EXIT
cp "$PREQ" "$P/probe.tsq"; cp "$PKG/requests/probe-random-2026-12-27.bin" "$P/random.bin"; cp "$EV/go-record-probe.yaml" "$P/go-record-probe.yaml"
: > "$P/probe.tsr"; : > "$P/probe.headers"
date -u +%s > "$P/sent_epoch"
rc=0
"${CURL_SAFE[@]}" -sS --max-time 90 -H "Content-Type: application/timestamp-query" --data-binary @"$P/probe.tsq" \
  -D "$P/probe.headers" -o "$P/probe.tsr" -w '%{http_code}' "$URL" > "$P/http_status" || rc=$?
date -u +%s > "$P/received_epoch"
[ "$rc" -eq 0 ] || die "curl failed ($rc)"
[ "$(cat "$P/http_status")" = 200 ] || die "HTTP status $(cat "$P/http_status")"
openssl ts -reply -in "$P/probe.tsr" -text > "$P/reply.txt" || die "the probe reply does not parse"
grep -q '^Status: Granted' "$P/reply.txt" || die "the probe was not granted"
GT=$(sed -n 's/^Time stamp: //p' "$P/reply.txt"); [ -n "$GT" ] || die "no genTime in the probe reply"
AT=$(date -u -d "${GT% GMT}" +%s)
NQ=$(openssl ts -query -in "$P/probe.tsq" -text | sed -n 's/^Nonce: //p'); NR=$(sed -n 's/^Nonce: //p' "$P/reply.txt")
[ -n "$NQ" ] && [ "$NQ" = "$NR" ] || die "nonce not echoed (request '$NQ', reply '$NR')"
openssl ts -verify -queryfile "$P/probe.tsq" -in "$P/probe.tsr" -CAfile "$CA" -untrusted "$TSA" -attime "$AT" > /dev/null || die "the probe does not verify"
S=$(cat "$P/sent_epoch"); R=$(cat "$P/received_epoch")
[ "$AT" -ge $((S-300)) ] || die "probe genTime before the window"
[ "$AT" -le $((R+300)) ] || die "probe genTime after the window"
trap - EXIT
: > "$P/PROBE_OK"
say "PROBE OK genTime=$GT nonce=$NR"
EOS
```

## 4. Teljes RFC 3161 visszaellenőrzés (offline)

Lefedi: a megőrzött válasz bájtjainak változatlanságát (digestlista), a message imprintet (a kérés és a manifest szerint), a nonce-ot (külön egyezés-ellenőrzéssel), a TSA aláírását (`cms`), az aláíró azonosságát a pinnel,
a bizalmi láncot csak a pinelt rootig, a genTime-ot a küldés–fogadás ablakban (±300 s) és a határidő előtt. Visszavonás: a Stamper tanúsítványai nem neveznek CRL-t/OCSP-t (rögzített korlát): a verdikt nem állítja, hogy a kulcs nem lett visszavonva.

```bash
bash <<'EOS'
# === VERIFY: the full offline RFC 3161 check of the kept reply; exit code 0 only if every check passed ===
set -euo pipefail
LOGF=/dev/null
die() { echo "STOP: $*" | tee -a "$LOGF" >&2; exit 1; }
say() { echo "$*" | tee -a "$LOGF"; }
WD=$HOME/sync/claude_factory/CIC/workdir
PKG=$WD/docs/pki-time-evidence
EV=$HOME/pki-stamps/commit-evidence-2026-12-27
D=$EV/stamper
URL=https://timestamp.stamper.itconsult.co.uk/stamp-tsa
MAN_SHA=3d3ee0274365cfaede85d7a5ed3e8e01b7d6d838584da62f3b325ac2c3ae6e0a
DEADLINE='2026-12-31 13:22:39'
CA=$PKG/tsa-anchors/stamper-ca.pem
TSA=$PKG/tsa-anchors/stamper-tsa.pem
CURL_SAFE=(env -i PATH=/usr/bin:/bin LC_ALL=C HOME=/nonexistent curl -q --proto '=https' --tlsv1.2 --retry 0 --max-redirs 0)
STATE=$D
[ -d "$D" ] || die "no evidence directory"
LOG=$D/verify.log
set +e
(
  set -euo pipefail
  [ -z "$(env | grep -E '^(SSL_CERT|OPENSSL_CONF)' || true)" ] || die "trust-related environment variable set"
  cd "$D"
  sha256sum -c SHA256SUMS.reply                                   # the reply bytes are unchanged since they were saved
  [ "$(cat curl_exit)" = 0 ] || die "curl exit not 0"
  [ "$(cat http_status)" = 200 ] || die "HTTP status not 200"
  [ "$(sha256sum request.tsq | cut -d' ' -f1)" = "$(sed -n 's/^request_sha256: //p' go-record.yaml)" ] || die "request differs from the GO record"
  openssl ts -reply -in response.tsr -text > reply.txt || die "the reply does not parse"
  grep -q '^Status: Granted' reply.txt || die "not granted"
  GT=$(sed -n 's/^Time stamp: //p' reply.txt); [ -n "$GT" ] || die "no genTime"
  AT=$(date -u -d "${GT% GMT}" +%s); echo "genTime=$GT"
  CH=(-CAfile "$CA" -untrusted "$TSA" -attime "$AT")
  openssl ts -verify -queryfile request.tsq -in response.tsr "${CH[@]}" || die "token does not answer the request (imprint, nonce, signature or chain)"
  openssl ts -verify -digest "$MAN_SHA" -in response.tsr "${CH[@]}" || die "message imprint is not the manifest digest"
  NQ=$(openssl ts -query -in request.tsq -text | sed -n 's/^Nonce: //p'); NR=$(sed -n 's/^Nonce: //p' reply.txt)
  [ -n "$NQ" ] || die "the request has no nonce"
  [ "$NQ" = "$NR" ] || die "nonce differs (request $NQ, reply $NR)"
  openssl ts -reply -in response.tsr -token_out -out token.der || die "token extraction"
  openssl cms -verify -inform DER -in token.der -binary -no-CApath -no-CAstore -CAfile "$CA" -purpose timestampsign -attime "$AT" -signer signer.pem -out tstinfo.der || die "TSA signature or its chain"
  [ "$(openssl x509 -in signer.pem -noout -fingerprint -sha256)" = "$(openssl x509 -in "$TSA" -noout -fingerprint -sha256)" ] || die "the signer is not the pinned TSA certificate"
  openssl verify -no-CApath -no-CAstore -purpose timestampsign -CAfile "$CA" -attime "$AT" signer.pem || die "signer certificate does not chain to the pinned root"
  S=$(cat sent_epoch); R=$(cat received_epoch)
  [ "$AT" -ge $((S-300)) ] || die "genTime is before the send window"
  [ "$AT" -le $((R+300)) ] || die "genTime is after the receive window"
  [ "$AT" -lt "$(date -u -d "$DEADLINE" +%s)" ] || die "genTime is not before the deadline $DEADLINE"
  echo "STAMP OK genTime=$GT"
) > "$LOG" 2>&1
rc=$?
set -e
cat "$LOG"
[ "$rc" -eq 0 ] || die "verification failed (exit $rc); the log is $LOG"
EOS
```

## 5. Offline csomag, teljes digestlistával

Tartalom: manifest + leíró + ref-pin, a kérés, a válasz (és fejlécei, értelmezése, tokenje), a tanúsítványok (pinelt CA/TSA + a kinyert aláíró), a policy-pinek és -pillanatképek, a GO-rekord, a küldési időadatok, az ellenőrzési és küldési naplók (a preflight kimenetével), a csomag commitja,
és **`PACKAGE-SHA256SUMS` a teljes csomagra** (összeállításkor ellenőrizve, az offline másolaton visszaolvasva). A harmadik, független példány helye tulajdonosi döntés (D5).

```bash
OFF=/az/offline/adathordozó/útvonala bash <<'EOS'
# === PACKAGE: the offline evidence package with a digest list over all of it, copied and read back ===
# usage:  OFF=/path/to/offline/medium bash <<'EOS' ... EOS
set -euo pipefail
LOGF=/dev/null
die() { echo "STOP: $*" | tee -a "$LOGF" >&2; exit 1; }
say() { echo "$*" | tee -a "$LOGF"; }
WD=$HOME/sync/claude_factory/CIC/workdir
PKG=$WD/docs/pki-time-evidence
EV=$HOME/pki-stamps/commit-evidence-2026-12-27
D=$EV/stamper
URL=https://timestamp.stamper.itconsult.co.uk/stamp-tsa
MAN_SHA=3d3ee0274365cfaede85d7a5ed3e8e01b7d6d838584da62f3b325ac2c3ae6e0a
DEADLINE='2026-12-31 13:22:39'
CA=$PKG/tsa-anchors/stamper-ca.pem
TSA=$PKG/tsa-anchors/stamper-tsa.pem
CURL_SAFE=(env -i PATH=/usr/bin:/bin LC_ALL=C HOME=/nonexistent curl -q --proto '=https' --tlsv1.2 --retry 0 --max-redirs 0)
[ -n "${OFF:-}" ] && [ -d "$OFF" ] || die "OFF (the offline medium path) is not set or not a directory"
[ "$(tail -n1 "$D/verify.log")" != "" ] && tail -n1 "$D/verify.log" | grep -q '^STAMP OK' || die "no successful verification log"
PK=$EV/offline-package; [ ! -e "$PK" ] || die "the package already exists"
umask 077; mkdir -p "$PK"/{manifest,request,reply,certificates,policy,go,logs,timing}
cp "$PKG/commit-evidence-manifest-CANDIDATE-2026-12-27.jsonl" "$PKG/corpus-descriptor-2026-12-27.json" "$PKG/corpus-refs-2026-12-27.txt" "$PK/manifest/"
cp "$D/request.tsq" "$PK/request/"; cp "$D/response.tsr" "$D/response.headers" "$D/reply.txt" "$D/token.der" "$D/tstinfo.der" "$PK/reply/"
cp "$PKG/tsa-anchors/stamper-ca.pem" "$PKG/tsa-anchors/stamper-tsa.pem" "$D/signer.pem" "$PK/certificates/"
cp "$PKG/tsa-pins-2026-12-27.json" "$PKG/stamper-pins.sha256" "$PKG"/policy-snapshots/stamper-*.html "$PK/policy/"
cp "$D/go-record.yaml" "$PK/go/"; [ ! -f "$EV/go-record-probe.yaml" ] || cp "$EV/go-record-probe.yaml" "$PK/go/"
cp "$D/sent_epoch" "$D/sent_utc" "$D/received_epoch" "$D/received_utc" "$D/http_status" "$D/curl_exit" "$PK/timing/"
cp "$D/verify.log" "$D/SHA256SUMS.reply" "$PK/logs/"; cp "$EV"/send-*.log "$PK/logs/"; [ ! -d "$EV/probe" ] || cp -r "$EV/probe" "$PK/logs/probe"
sed -n 's/^package_commit: //p' "$D/go-record.yaml" > "$PK/package_commit.txt"
( cd "$PK" && find . -type f ! -name PACKAGE-SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > PACKAGE-SHA256SUMS && sha256sum -c PACKAGE-SHA256SUMS > /dev/null ) || die "the digest list over the package does not hold"
chmod -R a-w "$PK"
cp -a "$PK" "$OFF/" || die "copy to the offline medium failed"
( cd "$OFF/offline-package" && sha256sum -c PACKAGE-SHA256SUMS ) || die "read-back of the offline copy failed"
echo "PACKAGE OK: $(wc -l < "$PK/PACKAGE-SHA256SUMS") files, digest list PACKAGE-SHA256SUMS, offline copy read back"
EOS
```

## 6. A teszt: mit bizonyít (részletek: `negative-controls-2026-12-27.txt`)

28 negatív kontroll, mind **elutasítás nem nulla kilépési kóddal**, valódi hatóság nélkül (helyi, kamu TSA + kamu pinek): hibás digest (GO és kérés-bájt), sikertelen preflight (pin-eltérés, szennyezett csomag, `approved: false`, hiányzó GO, hiányzó küldő-szó, <12 óra, korai `send_not_before`, hamis csomag-commit, a csomag változása a GO után),
hibás időablak (előtte/utána/határidő után, konzisztens digestlistával), sikertelen verifier (érvénytelen válasz, hibás aláíró, nem-200, átirányítás, megváltoztatott válaszbájt), ismételt küldés (a hatóság felé **0 új kérés**), `.curlrc`-örökség (kontroll: sima curl 6 kérést küld, a blokk 1-et),
és a próba-szabály (sikertelen/érvénytelen/félkész próba után a valódi kérés nem indul, 0 új kérés). Pozitív kontroll: a teljes folyamat (küldés → verifikáció → csomag + digestlista + visszaolvasás) sikerül.

## 7. FreeTSA: HOLD (változatlan)

A FreeTSA policy-oldal tartalmi értékelése és a HOLD indoka: `commit-idobelyegzes-vegso-preflight-2026-12-27.md` 3. pont és az előző változat 6. pontja alapján: a pontosság-garancia gyengülése (periodikus óraellenőrzés, "nem garancia minden bélyegre") lényegi, hátrányos; újrapinelés csak tulajdonosi döntéssel.
