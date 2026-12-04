<!-- SPDX-License-Identifier: CC-BY-NC-SA-4.0 -->
# Forms–Oracle eredetkötés: szerződésfelmérés — 2026-12-04

**Státusz: felmérés.** Statikus olvasás a lenti commitokon; a felmérés kedvéért kód nem futott, a korábbi CI-eredményeket nem reprodukáltam. Nem javasol új szabványt, aláírási mechanizmust vagy implementációs ágat; a döntéseket a 8. szakasz sorolja.

| Repó | Ág | Commit |
|---|---|---|
| CIC_Relay | `main` | `26a3e94` |
| cic-primitive-forms | `main` | `c183e76` |
| cic-primitive-forms | `feature/wp4cd-materialize-keyed` (#180, draft) | `ef034e4` |
| cic-primitive-engine | `main` | `27377f8` |
| cic-primitives | `main` | `411ce80` |
| cic-schema-registry | `main` | `9560122` |
| cic-module-oracle-cloud | `keep/o1-module-pin-6f59c5e` (a Relay pinje) | `6f59c5e` |
| cic-module-oracle-cloud | `devel` | `9ba8acc` |

Oszlopok minden táblában: **szerződés** (dokumentált), **kód**, **integrált** (a `main`-es WP4 útvonalon hívódik), **bizonyíték**.

## 0. A fő leletek

1. A `main`-es WP4 acceptance **kézzel írt** receiptet, element evidence-t, objektum-digestet, sémát és Oracle-választ kap (`cmd/relay/e2e_bind_test.go`, `bindInput`): az objektum-digest `sha256:111…`, a receipt két mezős JSON, minden láncszem `verifiers` bejegyzése `{"id":"test"}`. A lánc kötése valódi, a bemenetek eredete nem. Ez a dokumentált állítási határon belül van.
2. Forms-oldalon a kulcsos receipt és az element evidence **nincs a `main`-en**: a #175 → #176 → #180 draft veremben él. A `main`-en csak a lapos, fixture-release-es receipt van.
3. Receipt-kibocsátó hitelesítésére **egyik felmért repóban sincs mechanizmus**: a receiptnek nincs aláírásmezője, a trust bundle szerepkörei között nincs receipt-kibocsátó.
4. A release-admisszióhoz van Go aláírás-ellenőrző (`CryptoVerifier`), de **nincs hívója**, és nem azt a formátumot ellenőrzi, amelyben a registry kiadásai aláírtak.
5. A rögzített `cic-flow.send` válasz digestje és a kötési rekord megfigyelése között **nincs kapcsolat**, és a nyers válaszbájtok nem kerülnek a bizonyítéktárba.

## 1. Forms receipt és `output_digest`

| Elem | Szerződés | Kód | Integrált | Bizonyíték |
|---|---|---|---|---|
| receipt (15 mező, egy `materialization` kulcs, aláírásmező nincs) | Engine `docs/RECEIPT-SCHEMA.md` | verifier: Engine Rust és Go; termelő: Forms `ReceiptFlatFixture` | nem | Forms `p5-closeout.json`: `flat-receipt-fixture` = fixture-only |
| `output_digest` = `sha256:` + a projekció kanonikus bájtjai | Forms P5 | Forms `go/materialize.go`, kulcsosban `materialize_keyed.go` | **a Relay nem számolja újra** (`pkg/boundrecord`: a Forms szavára veszi) | Forms differenciál és Engine-harness |
| `schema_digest` = a pinelt sémafájl nyers bájtjainak sha256-ja | Engine D1.3 | Forms `schemaidentity.go` | a Relay **nem veti össze** a receipt `schema_digest`-jét a sémabájtokkal | Forms P5-3 |
| kulcsos objektum, element evidence, 8 `evidence_*` ok | cic-factory `feature/poc-context-preservation`: `docs/wp4/bound-request-record-contract-draft.md` (nincs a `main`-en) | Forms #180: `MaterializeKeyed`, `ReceiptKeyedFixture`, `VerifyKeyedReceipt` | nem | a #180 leírása szerint zöld, benne `l2-engine` az Engine `109d3e2` ellen |
| production receipt (valódi release-ből) | Forms P5: „HOLD (question L)” | nincs | nem | `p5-closeout.json`: `authentic-release-origin` = not_proved |

Az Engine receipt-verifier a saját dokumentuma szerint **konzisztenciát** igazol: a `grammar_*`, `primitive_*`, `schema_*`, `engine_*` mezők állítások.

**Olcsó, ma is hiányzó kapcsolatok** (új mechanizmus nélkül): `sha256(projekció) == receipt.output_digest` és `sha256(sémabájtok) == receipt.schema_digest`. A jelenlegi fixture mindkettőn elbukna, a projekciója pedig nem a Forms alakja (hiányzik a `capability` mező).

## 2. A kibocsátó identitása és jogosultsága

| Mechanizmus | Mit ad | Receipt-kibocsátóra |
|---|---|---|
| `pkg/trustbundle` (operátor által pinelt bundle, anti-rollback) | szerepkörök: `module:sign`, `profile:sign`, `recorder:attest`, `verifier:attest`, `release-status:issue`; kulcsonként legfeljebb egy | nincs ilyen szerep |
| `pkg/releaseadmission` saját `Bundle`-je | ezeken felül `artifact:sign`, `artifact:countersign` | artifactot aláíróra szól, receiptre nem |
| Forms trust modell (`docs/P5-TRUST-MODEL-PLAN.md`) | terv a release-aláírók policy-jára; T1–T8 tulajdonosi döntés | a receipt kibocsátóját nem tárgyalja |
| receipt | nincs aláírásmező („a signature, if one is ever wanted, is a separate envelope”) | — |

**Megállapítás a 3. tulajdonosi döntéshez:** a meglévő szerződések receipt-kibocsátót önmagukban nem hitelesítenek. Két irány van, mindkettő döntést igényel:

- **A. Újraszámolás aláírt bemenetből.** A receipt a sémából, a szerzői dokumentumból, a capability-térképből és a release-adatokból determinisztikusan előáll. Ha a **szerzői dokumentum** (az intent) a meglévő `artifact:sign` úton hitelesített artifact, a verifier újraszámolja a receiptet, és a receipthez nem kell külön kibocsátó. Nyitott: a capability-térkép és a release-rekord eredete; a verifiernek Forms-implementáció kell (Go-ban megvan a #180-ban).
- **B. Receipt-attestáció.** Külön boríték és új szerepkör a trust bundle-ben. Ez új aláírási tartomány.

Az A a meglévő eszközöket használja. A B csak akkor indokolt, ha az A bizonyíthatóan elégtelen, például ha a receiptet a szerzőtől különböző félnek kell vállalnia.

## 3. Séma release-admisszió: mi hiányzik az aláírás-ellenőrzéshez

| Elem | Állapot |
|---|---|
| A1–A4 szemantika, referenciavektorok | `pkg/releaseadmission`, tesztelt könyvtár; **nincs importálója** a Relayben |
| aláírás-ellenőrzés | `crypto.go` `CryptoVerifier`: ECDSA P-256 / Ed25519 a `CICRELSIGv1` bájtok felett, a kulcsazonosító = SPKI digest. A csomag fejléce és a Relay `poc-origin-binding.md` még „aláírás-ellenőrzés nélkül”-t mond: **elavult** |
| `CICRELSIGv1` aláírás termelője | a felmért repókban nem találtam |
| a registry kiadásainak formátuma | más: `release.sign` és `cic_countersign.sign` a `build_hash` felett, X.509 tanúsítvánnyal. Python ellenőrző: `cic-schema-registry/tools/registrylib/verify.py` (a fájlban hordozott rootig láncol; lejárat és visszavonás kifejezetten hatókörön kívül; a szerzői lánc nincs ellenőrizve). Go ellenőrző a Relayben nincs |
| külső bizalmi horgony | `cic-primitives` `verify-release --trust-root` tud pinelt rootot; a Forms felmérés szerint horgony **nincs kiválasztva** |
| tanúsítványlánc a `releaseadmission`-ben | a `Chain` utolsó elemének tagsága a bundle horgonyaiban; X.509 láncellenőrzés a csomagban nincs, a `CertNotAfter` az aláírás-struktúra mezője. A jogosultságot a kulcsazonosító bundle-beli szerepe adja |
| kanonikus alak | `CanonicalDigest`: a fejléc szerint a referencia ideiglenes alakja, nem normatív |
| a WP4 sémája | inline teszt-YAML; a registryben van aláírt és ellenjegyzett Oracle hálózati kiadás (`providers/oracle-cloud/network/network-space/network-space.v0.1.0-src2026.yaml`), a WP4 út nem használja |
| idő | a meglévő láncok 2026-12-31-én lejárnak; a független időbizonyítéknak előtte kell elkészülnie (Forms trust terv C1, T3) |

## 4. Oracle host-interakció és a nyers válaszbájtok

| Elem | Állapot |
|---|---|
| `cic-flow.send` | `pkg/hostsign`: a host ellenőrzi a realization contextet és az operátori policyt (művelet, host, metódus, erőforrás, binding digest, útvonal), aláír, hív, **rekordot ír** |
| a rekord | `method`, `host`, `path_sha256`, kérés- és `response_body_sha256`, `status`, policy/profil digestek, intent; a láncba kötött (`CICHOSTINTv1`). **Válaszfejléc nincs benne** |
| nyers válaszbájtok | a vendégnek mennek (`body_base64`); a `pkg/hostsign` **nem teszi a bizonyítéktárba** |
| kötési rekord `observation` | a modul `result` JSON-jának digestje (`state`, `effective_config`, `provider_metadata`), a lépés bemenetéből; **interakció-hivatkozást nem hordoz** |
| `o1verify` | az interakciós rekordokat és a lista-digestet ellenőrzi; a `response_body_sha256`-ot semmivel nem veti össze |
| a modul | a Relay pinje (`6f59c5e`, `keep/o1-module-pin-6f59c5e`) `cic-flow.send`-del figyel meg; a `devel` (`9ba8acc`) még nem, a migráció a #54/#56 nyitott PR-okban van |

## 5. Ellenőrizhető-e a nyers válasz → megfigyelés átalakítás

A pinelt modul `Observe` függvénye:

| A megfigyelés mezője | Forrás | A verifier ellenőrizheti? |
|---|---|---|
| `state` | a válasz törzsének JSON-olvasata | **igen**, ha a törzs megvan: szigorú olvasat és tagonkénti egyezés. Figyelni kell: a modul `encoding/json` olvasata ismételt kulcsot csendben felülír |
| `effective_config` | modul-szerződés szerinti vetítés és származtatások | csak a modul szabályainak újrafuttatásával. A Relay lefedettsége és a kérés megfigyelt oldala a `state`-ből képződik (`pkg/boundrecord/request.go`) |
| `provider_metadata.resource_id` | a **kérés** bindingjának visszhangja | nem szolgáltatói állítás; az azonosság a `state.id` és `state.compartmentId` egyezésén nyugszik (`pkg/realization`) |
| `etag`, `opc-request-id` | allowlistelt válaszfejléc | nem: fejléc nincs a rekordban |
| `observed_at` | a modul órája | nem |

## 6. ORIGIN-1–4: követelmény – megvalósítás – bizonyíték

| Követelmény | Már létezik | Hiányzó kapcsolat | Bizonyíték ma |
|---|---|---|---|
| **ORIGIN-1**: a megfigyelés a jogosított, rögzített válaszra mutat | rögzített és láncolt interakció, scope- és célellenőrzés; megfigyelés-admisszió és lefedettség | (a) a törzs a bizonyítéktárba; (b) interakció-hivatkozás a kötési rekordban; (c) verifier: törzs-digest = rekord, `state` = törzs, művelet/cél = a pinelt scope; (d) a modul-migráció a modul fő ágán | mindkét fél külön tesztelt; együtt **nincs** |
| **ORIGIN-2**: a receipt kibocsátója felhatalmazott, a verifier ellenőrzi | trust bundle mechanizmus; receipt-konzisztencia verifier; Forms újraszámolás draftban | irány-döntés (2. szakasz A vagy B); Forms #175–#180 `main`-re; production receipt; `output_digest` és `schema_digest` újraszámolása a Relay oldalon | nincs |
| **ORIGIN-3**: a séma admittált kiadás (blokkoló: aláírás-ellenőrzés) | A1–A4 szemantika; `CryptoVerifier`; aláírt registry-kiadások; Python verifier-ek | egy aláírási formátum kiválasztása és a híd; pinelt külső horgony; szerepkörök a bundle-ben; időszabály; bekötés a verifierbe | könyvtárszintű tesztek; integrált **nincs** |
| **ORIGIN-4**: a nem ellenőrizhető állítás külön megnevezve | `o1verify` külön `EvidenceVerdict` és `Acceptance`; a kötési rekord verifier-azonosítókat hordoz | gépi lista a meg nem szerzett eredet-állításokról (receipt-kibocsátó, séma-admisszió, válasz-eredet, fejlécek, megfigyelési idő) | nincs |

## 7. Amit korábbi dokumentumban pontosítani kell

- `CIC_Relay` `docs/hu/concept/poc-origin-binding.md` és a `pkg/releaseadmission` fejléce: az aláírás-ellenőrző kód létezik; a hiány a termelő, a formátum-híd, a horgony és a bekötés.
- A bound request record szerződése, amelyre a Relay kódja hivatkozik, nincs a cic-factory `main` ágán.

## 8. Tulajdonosi döntések az implementáció előtt

| # | Döntés | Javaslat |
|---|---|---|
| D1 | receipt-eredet: A (újraszámolás aláírt intentből) vagy B (receipt-attestáció) | A |
| D2 | melyik aláírási formátumot ellenőrzi a séma-admisszió: a registry meglévő `release`/`cic_countersign` blokkjait, vagy `CICRELSIGv1` sidecart | a meglévő registry-formátum, a `verify-release` szabályaival, Go-ban |
| D3 | pinelt külső horgony, ki írhatja alá és ellenjegyezheti (Forms T1, T2), időszabály (T3–T4) | **T3 határidős: 2026-12-31 13:22 UTC előtt** |
| D4 | a Forms draft verem (#175, #176, #180) befogadásának sorrendje | először ez, mert az ORIGIN-2 és a kulcsos objektum erre épül |
| D5 | a modul `cic-flow.send` migrációjának helye (#54/#56) és a pin sorsa | merge a `devel`-re, utána pin-emelés a Relayben |
| D6 | a nyers törzs megőrzése: a host teszi a bizonyítéktárba; méretkorlát és megőrzési idő | host teszi be; a vendég ne |

Javasolt sorrend, ha a döntések megvannak: ORIGIN-1 (a Relayen belül zárható), párhuzamosan D3/T3; utána ORIGIN-3; végül ORIGIN-2 a Forms verem után. Az ORIGIN-4 listája minden lépéssel rövidül, ezért érdemes elsőként bevezetni.
