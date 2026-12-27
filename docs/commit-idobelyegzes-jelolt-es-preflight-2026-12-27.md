# Időbélyegzési jelölt és küldési preflight (2026-12-27)

**Külső TSA-kérés: HOLD. Nem küldtem semmit, nem használtam kulcsot, nem léptem kapcsolatba hatósággal.**
Nincs automatikus rotáció, új verifikációs architektúra vagy új aláírásformátum. Aláírt történet nem módosult.

## 1. A korpusz pontos határai

| | |
|---|---|
| Szervezet | `github.com/CentralInfraCore`, **mind a 41 repó** (`gh repo list CentralInfraCore --limit 200`, 2026-12-27; archivált és privát is) |
| Hogyan | friss `gh repo clone … -- --bare` (2026-12-27 ~09:2x UTC), `refs/heads/*` + `refs/tags/*` (minden ág, minden tag) |
| Ref-pin | `corpus-refs-2026-12-27.txt` (978 sor: repónként alapág + minden ág/tag SHA), SHA-256 `160bbc8ddb89d717461eccac11acb80a6db9e6a0f5cfc455646e0a29ed98950e` |
| **Nem** része | `refs/pull/*` (le nem zárt/elvetett PR-fejek), push nélküli helyi commitok (pl. a workdir 7 helyi commitja, a theads-naplók), helyi worktree-k, a szervezeten kívüli forkok, a GitHub-on már törölt objektumok |
| Összes commit-rekord | 8413 (repó, commit) pár, **5541 egyedi SHA** (a közös történetű repók — cic-factory/core, registry és a privát fork — ugyanazt a SHA-t többször hordozzák) |
| Állapotok | 6259 aláírt (mind matematikailag érvényes), 1284 aláíratlan merge, 870 nem-merge aláírás-metaadat nélkül |
| Mérőeszköz | cic-factory-core `tools/verify-signatures.sh` @ `6edef71a8`, `GIT_DIR=<bare>`, `--range --all`; az aláírás-matematika a `cryptography` könyvtárral (mind a blokkokra), 297-en `openssl`-lal keresztellenőrizve |

**Hatókör-szabály (a jelölt):** a 2026-12-31-én lejáró tanúsítványt hordozó aláírt commitok:
`5ef739dc91cf…` (13:22:59Z) és `97053f438da7…` (14:23:11Z, közvetlenül a "CIC Root CA" adta ki; **láncát nem mértem**,
ezért a szigorúbb 13:22:39Z határt használom). **Kívül:** `38c34caa442c…` (lejárt 2026-10-05, 1799 rekord), `2d2bacaf1656…`
(lejárt 2025-09-05, 140), `fe0237c7417d…` (2027-03-19, 1 rekord) — ezekre a mai bélyeg a lejárat *utáni* létezést
bizonyítaná, a lánc korábbi érvényességét nem; külön döntés (D2).

## 2. A jelölt

`commit-evidence-manifest-CANDIDATE-2026-12-27.jsonl` — **3694 sor** (egyedi commit SHA), 2 073 368 bájt,
**SHA-256 `3d3ee0274365cfaede85d7a5ed3e8e01b7d6d838584da62f3b325ac2c3ae6e0a`** (az **első időbélyegzési egység**).
Leíró: `corpus-descriptor-2026-12-27.json`; összegzés: `SHA256SUMS` (a leíró digestjét a `SHA256SUMS` tartalmazza). Egy sor: commit, fa, állított committer-idő, repók, alapágon-e, aláírás-blokkok száma,
rögzített digest, aláírás, tanúsítvány-ujjlenyomat, matematika, `tree_digest_binding` és **`verdict`** (`BOUND` / `UNBOUND_V1_DIGEST` / `UNBOUND_V4_BINDING`). Kanonikus (rendezett kulcsok,
rendezés: idő, SHA). Időtartomány: 2025-08-12 … 2026-12-27.

- A bélyeg a más ágon/tagen lévő commitokra is csak "létezett így"-et mond, a tartalmuk elfogadására nem (az alapágon-e jelző a végleges manifestből kikerült; a refs-fájl pinel).
- Tanúsítvány: `5ef739dc…` 3684 sor, `97053f43…` 10 sor.

## 3. Integritási eltérések — a négy jelölve, és **kiderült, hogy nem csak négy van**

| `tree_digest_binding` | egyedi commit |
|---|---|
| `OK` (digest = saját fa) | 3534 |
| `DIGEST_MISMATCH` | **159** |
| `V4_BINDING_MISMATCH` (v4 manifest, a digest nem erre a commitra illik) | 1 — **külön hibajegy: CentralInfraCore/CIC_Relay#344** (`13af7b80…`, csak a `cir01/p4-go-mutants-report` ágon) |

- A korábban leírt **négy** (`655cf31`, `abe9d46`, `ccb5992`, `d9be9aa`, cic-factory) mind a 159 között van, és
  `known_finding = V1_MANIFEST_MISMATCH_2026-12-27` jelölést kapott. A "négy" tehát az `origin/main` utolsó-400-as
  ablakának lelete volt; **a teljes korpuszban 160 egyedi commit érintett**.
- Megoszlás (repó szerint, rekordok): cic-primitive-forms 119, CIC_Relay 15, cic-factory 10, cic-primitives 5,
  cic-object-model 3, cic-module-oracle-cloud 2, cic-schema-registry 2 (+ privát fork 2), base-repo 1. Szinte mind a
  manifest-előtti (v1, tar-digest) korszakból (2026-06…2026-11); a többségnek több aláírás-blokk van az üzenetében
  (újraaláírás/üzenet-módosítás nyoma), de ezt csak megfigyelésnek tekintem, **az okot nem határoztam meg**.
- Mindegyiknél az aláírás matematikailag érvényes; a *tartalomhoz kötés* nem bizonyított. A bélyeg ezt **nem pótolja**.
- **Külön egységek (nem az első):** 2. egység — már lejárt tanúsítványok (`38c34caa…`, `2d2bacaf…`): 367 egyedi commit, SHA-256 `f2720638dddd7db71213784a3dd873b3c68983f6275c9876f7f3bc1a99ab1bf3`; 3. egység — később lejáró (`fe0237c7…`): 1 commit, `d035aef2fba52d99132a7ddc3a5a8bba8dbe8e273da83909e06edc673d60de47`. A 2. egység bélyege csak a bélyeg utáni létezést igazolná, a lánc korábbi érvényességét nem; döntés: D2.
- Az eltérő commitok (mind a 160) **a manifestben maradnak**, külön verdiktel (kihagyásuk elrejtené őket), jelöléssel. Az aláírt történet érintetlen.
- A repók között nincs ellentmondás (ugyanaz a SHA mindenhol ugyanazt a minősítést kapta).

## 4. Küldési preflight

`preflight-timestamp-candidate.sh` — csak olvas, nem küld, nem használ kulcsot. Eredmény: `preflight-result-2026-12-27.txt`
→ **CANDIDATE CONSISTENT**: a manifest- és refs-digest egyezik a leíróval és a `SHA256SUMS`-szal; 3694 egyedi SHA, rendezett;
minden aláírás-matematika érvényes; a négy ismert lelet jelölve; a helyben épített RFC 3161 kérés pontosan a manifest
digestjét hordozza (eldobva). Negatív kontroll: egy bájttal módosított manifestre a preflight elbukik. Határidőig
(2026-12-31 13:22:39Z) a mérés pillanatában 99 óra 41 perc volt hátra.

**A pinek, a nonce-kezelés, a küldési és visszaellenőrzési kapu és a tárolási terv véglegesítve:** `commit-idobelyegzes-kapu-es-tarolas-2026-12-27.md`,
pinek: `pki-time-evidence/tsa-pins-2026-12-27.json`. **Még hiányzik a küldéshez:** a tényleges küldő (új rendszerfunkció — HOLD),
tulajdonosi GO hatóságonként, a Stamper policy-oldal-digestje (nincs pinelve), a tárolási helyek kijelölése. Ajánlott ablak: 2026-12-29-ig.

## 5. Korlátok

- A bélyeg a manifest létezését igazolja a bélyeg idejére; nem igazolja a commit tartalmát, a kulcs jogosultságát,
  és a 160 eltérő commit digest–fa kötését sem.
- A manifest egy pillanatfelvétel (a repók mozognak); új commit a mérés után nincs benne.
- A 97053f43 lánc határideje és az ahhoz tartozó root nem mért.
