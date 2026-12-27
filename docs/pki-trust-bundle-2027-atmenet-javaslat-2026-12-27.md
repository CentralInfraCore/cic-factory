# Bizalmi konfiguráció: a 2027-es kulcs átmeneti bevezetése: feltárás, javasolt diff, kontrollok (2026-12-27)

**Állapot: javaslat. Semmilyen bizalmi konfigurációt nem módosítottam** (sem a trust bundle-t, sem a verifiert, sem pint). A javasolt diff és a bundle csak a `docs/pki-time-evidence/trust-bundle-2027-proposal/` alatt van. A választott modell (tulajdonos): **a 2027-es kulcs az új aláírások alapja, a 2026-os lánc megmarad a történeti ellenőrzéshez** (átmenet, nem csere).

## 1. A ténylegesen végrehajtott lánc (a `git push` kudarcát okozó pre-push)

A pre-push **nem** a `~/sync/git.partners/CentralInfraCore/hooks` alól jön (ott csak `commit-msg` és `commit-msg.v1` van, nincs pre-push; ezt mértem). Azokban a repókban fut, amelyekbe a CIC v4 aláírási hookok telepítve vannak (`merkle-ci` család). A hívási lánc, a telepített klónban (`.git/config.worktree` `core.hooksPath` → `.git/cic-signing-v4-hooks/`):

1. `.git/cic-signing-v4-hooks/pre-push`: `tools/check-hook-provenance.sh` (a telepített hookok digestje = telepítéskori digest; eltérés → a push megtagadva), majd `exec python3 -I tools/signing-v4/pre_push.py`.
2. `tools/signing-v4/pre_push.py:177`: `verifier.verify_commits(ROOT, commits, SIGNING.parent.parent / "trust" / "cic-2026")`. **Egyetlen, bedrótozott bundle-könyvtárat ad át.**
3. `tools/signing-v4/verify_range.py`: `read_trust()` (60–79. sor): `trust.json` + `root.pem` + `developer-ca.pem`; a két PEM SHA-256-ját a `trust.json` pinneli; `authorized_signers[]` = a megengedett kulcsok SPKI-digestje + subject CN. `verify_signer()` (99–121. sor): a commitba ágyazott tanúsítvány SPKI-ja **pontosan egy** bejegyzéssel egyezzen, a subject CN egyezzen, majd `openssl verify -purpose any -no-CApath -no-CAstore -CAfile root.pem -untrusted developer-ca.pem` (nincs `-attime`: a lejárat a gép órájához kötött).
4. `verify_one()` ugyanezen commitra futtatja a repó `tools/verify-signatures.sh --range <c>^!` ellenőrzését (v4 manifest kötés). Az **nem hordoz bizalmi pint**, csak a kulcsot köti a manifesthez (a fájl saját megjegyzése: „It binds the key; whether that key is trusted is a separate question").

**A konkrét bizalmi fájl:** `trust/cic-2026/trust.json` (a merkle-ci klónban; azonos nevű példányok a `/tmp/cir-research-p1/source-repositories/*` alatt a `semantic-state`, `verifiable-state-transitions`, `semantic-primitives`, `merkle-ci` repókban; az `activation-baselines.json` 7 CentralInfraResearch repót nevez). Tartalma:

- `root_sha256` `34f18d78…c8a4` (= `rootCA2026.pem`), `intermediate_sha256` `bed8da4a…3665` (Developer CA 2026),
- `authorized_signers`: `Gabor Zoltan Sinko`, SPKI `da48ac55…1893` (a 2026-os kulcs). **A 2027-es kulcs (`3f02dbaf…8c50`) nincs benne**, ezért a pre-push helyesen utasít el (fail-closed, nem hiba).

**Fontos lelet, amit a „csak a SPKI-t kell hozzáadni" gondolat kihagyna:** a 2027-es lánc **új gyökérre és új Developer CA-ra** épül (`rootCA2027`, `CICDeveloperCA2027`, azonos subject, új kulcs, `notBefore` 2026-12-24). A régi `root.pem`/`developer-ca.pem` alatt a 2027-es tanúsítvány nem verifikálódik (mérve: N7). Egy bundle csak egy gyökeret és egy intermediate-et tud, tehát az átmenethez **egy második bundle** kell, nem egy második SPKI-sor.

**Nem találtam meg** a `8e7e98765211c1e06216bcb91974f15cdf687035` commitot és az azt tartalmazó repót a gépen (a `/tmp/claude-1000/s/…/scratchpad/merkle-ci` klón `919a8d4`-en áll, nem tartalmazza). A fenti lánc a telepített hookból követhető, nem abból a pushból.

## 2. A javasolt változás (nem alkalmazva)

Fájlok: `docs/pki-time-evidence/trust-bundle-2027-proposal/`

- `merkle-ci-trust-2027.PROPOSED.patch`: `tools/signing-v4/verify_range.py` (+`signer_spki`, `read_trust_set`, `select_bundle`; `verify_commits` bundle-t választ **commitonként** a SPKI alapján), `pre_push.py` (az egyetlen bundle helyett a `trust/` gyökeret adja át), és az új `trust/cic-2027/` fájlok.
- `cic-2027/{trust.json,root.pem,developer-ca.pem}`: `root.pem` = `rootCA2027.short.pem` (sha `d4549b53…dada`), `developer-ca.pem` = `CICDeveloperCA2027.short.pem` (sha `4d423049…a630`), signer SPKI `3f02dbaf…8c50`, CN `Gabor Zoltan Sinko`. A `trust/cic-2026/` **változatlan marad** (történeti ellenőrzés).
- Szabály: **pontosan egy** bundle engedélyezhet egy kulcsot; a kiválasztott bundle **saját** gyökerével és intermediate-jével ellenőrzünk. Nincs időkikerülés, nincs automatikus rotáció, nincs új aláírásformátum; a v4 manifest ellenőrzés változatlan.

Alkalmazáskor szükséges még (nem tettem meg): a `source-provenance.json` / `check-hook-provenance.sh` pinjeinek frissítése, ha a `pre_push.py`/`verify_range.py` digestjét pinneli; a hook újratelepítése; ugyanez a változás a többi, ugyanezt a verifiert használó repóban (a 7 repó közös bundle-példánya miatt egyszerre, tulajdonosi döntéssel).

## 3. Kontrollok (a javított fájlon, a tényleges függvényekkel; `controls-result-2026-12-27.txt`)

Nincs hálózat, a gép órája érintetlen. A bundle-ek a javított `verify_range.py` tényleges `read_trust_set`/`select_bundle`/`signer_spki`/`verify_signer` függvényeit használják, valódi, korábbi aláírt commitüzenetekkel (2026: `0a21cf3`, 2027: `a1ca6988…`).

| Kontroll | Eredmény |
|---|---|
| P1 mai kód, 2026-os commit, `cic-2026` | elfogadva |
| **N1** mai kód, 2027-es commit, `cic-2026` (a megfigyelt push-elutasítás) | **elutasítva**: `unauthorized signer key: 3f02…` |
| P2 javasolt kód, 2026-os commit | elfogadva |
| P3 javasolt kód, 2027-es commit | elfogadva |
| N2 csak a 2026-os bundle van, 2027-es commit | elutasítva (0 bundle egyezik) |
| N3 csak a 2027-es bundle van, 2026-os (történeti) commit | elutasítva (0 bundle egyezik): a 2026-os bundle kell a történeti ellenőrzéshez |
| N4/N8 a 2027-es kulcs két bundle-ben is engedélyezve | elutasítva (nem egyértelmű) |
| N5 a 2027 gyökér-digest módosítva | elutasítva (`trust root digest mismatch`) |
| N6 a 2027 intermediate fájl módosítva a pin után | elutasítva (`intermediate CA digest mismatch`) |
| N7 a 2027 bundle a **2026-os gyökérre** mutat (digest újrapinelve) | elutasítva (`openssl verify` bukik): a láncot nem lehet a másik gyökérrel igazolni |
| N9 megrongált beágyazott tanúsítvány | elutasítva |

12 kontroll, 0 eltérés az elvárttól. (Megjegyzés: az N4 és az N8 ugyanazt az egyértelműség-szabályt bizonyítja; a lánc-szintű védelmet az N7 mutatja.)

## 4. Következményes lelet: a 2026-os lánc lejárata utáni történeti ellenőrzés

Mérve (N10, `openssl verify -attime`, rögzített idő): egy 2026-os commit tanúsítványa **2026-12-27-én OK, 2027-01-02-án `certificate has expired` (a gyökér 2026-12-31-én lejár)**. A pre-push `verify_signer`-e nem ad `-attime`-ot, ezért **2026-12-31 13:22 UTC után minden olyan push elbukik, amely a 2026-os aláírású, még nem a távoli ágon lévő commitot visz** (új ág, rebase után, stb.). Ezt a bundle-bővítés **nem** oldja meg, és a lejárat-ellenőrzés megkerülése tilos. A rendezett út az időbizonyítékhoz kötött történeti ellenőrzés (a Stamper-bélyeg genTime-ja, `pki-time-evidence/`): ez külön tervezési és tulajdonosi döntés, **nem része ennek a javaslatnak**. Rendelkezésre álló kezelés addig: a 2026-os commitok pusholása még 2026-12-31 13:22 UTC előtt.

## 5. A többi ellenőrző felmérése (olvasás, nincs módosítás)

| Ellenőrző | Hol van a bizalmi pin | Lejárat | 2027 átmenet |
|---|---|---|---|
| **cic-schema-registry** `registrylib/verify.py:194` `verify_release_signature` | a láncot a **fájlba ágyazott** gyökérig ellenőrzi (`_verify_chain_to_root`, `authority.root_certificate`); **nincs külső pin** | nem olvassa az órát (mérve: 2027-01-02-re rögzített órával 89 OK + 1 `UNSUPPORTED_ENVELOPE`) | a kulcscsere nem akasztja meg; a bizalom a beágyazott gyökértől függ, pin nélkül (lásd `backlog-registry-verifier-lejarat-2026-12-27.md`) |
| **cic-primitives** `tools/compiler.py` `verify-release` (`--trust-root`, 1180–1190. sor) | a hívó adja a pin-elt gyökeret (`rootCA2026.pem`) | a gép órája (mérve: 2027-01-02-án a 2026-os tanúsítvány bukik) | a 2027-es kiadásokhoz a `--trust-root` a 2027-es gyökér; a 2026-os kiadásokhoz időbizonyíték kell |
| **Relay `pkg/registryrelease`** (`policy.go`, `verify.go:177`) | operátor által pinelt policy: `anchors[]`, `intermediates[]`, `signers[]` ablakkal (`not_before`/`not_after`), `revocations[]` | a láncot a **megadott időre** ellenőrzi (`CurrentTime: now`), jogosultsági ablakkal | **már támogatja** az átmenetet: egy policy-ban két anchor és két signer-ablak; a policy digestjét az operátor pineli, tehát a változás tulajdonosi pin-csere |
| **Relay modul-admission** (`pkg/trustbundle`, `pkg/releaseadmission`) | a bundle nem hitelesíti önmagát; az operátor SHA-256 pinje | `BUNDLE_STALE`/`EXPIRED` (kor-ellenőrzés) | a tanúsítványlánc ≠ artifact-aláírás (#162); a modul-aláírókulcsok külön kezelendők; nem a commit-aláíró pin |
| `tools/verify-signatures.sh` (factory) | nincs pin; csak kulcs↔manifest kötés | n/a | nincs teendő |

Következtetés: **egyedül a `merkle-ci` család pre-push bundle-je akad el a 2027-es kulcson**; a Relay policy-motorja az átmenetet már tudja (operátori pinnel), a registry láncot ellenőriz, de a fájlba ágyazott gyökérig, külső pin nélkül, a primitives pedig a hívó pinjére épül.

## 6. Nem tettem / HOLD

Bizalmi konfiguráció, pin, trust bundle módosítása; hook újratelepítés; push; tanúsítványkiadás; a lejárat-ellenőrzés bármilyen megkerülése; automatikus rotáció; új aláírásformátum; valódi OCI-művelet; külső TSA-küldés.
