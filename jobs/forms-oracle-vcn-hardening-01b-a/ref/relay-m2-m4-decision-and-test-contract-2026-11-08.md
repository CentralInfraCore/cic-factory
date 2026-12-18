# CIC Relay — M2–M4: döntési és tesztelési szerződés (döntés-előkészítés)

Dátum: 2026-11-08. Státusz: **döntés-előkészítés, nem döntés, nem implementáció.** Alap: `relay-dev-trust-store-audit-2026-11-08.md` (mérések és források ugyanott).
Olvasott állapot: `CIC_Relay` `main@f5f4704`; `CIC_Schemas` `main@27925c5`. Az M1 külön PR (commit `dead8c4`, helyi, nincs pusholva).
WASM-release, public repó és production-integráció: HOLD.

## 1. Cél és elv

Az elv, amelyet a tulajdonos rögzített: **a Relay bizalmi határa legyen azonos a kriptográfiai ellenőrzés határával.** A mérföldkő bizonyítása: egy nem hitelesített vagy nem jogosult komponens sem közvetlenül, sem kerülőúton nem jut végrehajtási jogosultsághoz. Ehhez nem három hibát kell javítani, hanem **minden végrehajtási jogosultságot adó felületet** felsorolni, és mindegyikre negatív tesztet írni.

Kódok a döntéseknél: **[S]** forrásból eldönthető tény; **[O]** a tulajdonos választása; **[M]** mérés kell.

## 2. A végrehajtási jogosultságot adó felületek leltára

| # | Felület | Mit ad | Állapot |
|---|---|---|---|
| S1 | modulbetöltés `loadModule` (`bootstrap.go:486`) | WASM-kód a cabinetben | **mért** (P4): aláíratlan/hibás-PEM modul betölt |
| S2 | cic-flow képesség (`sign`/`actuate`) | Vault OCI-kulcs, egress | **olvasott**: második kapu (CICSourceCA), a teszt-gyökér nem éri el |
| S3 | `POST /v1/schema/compile` | a Relay Vault-kulcsával aláírt artefaktum | **mért** a lánc darabjai (P-A, P-B, P5); a végpont hitelesítés nélküli (olvasott) |
| S4 | `/set`, `/v1/schemas/pipeline`, `/v1/repo/ci`, `/v1/proof/verify` | workflow-futtatás, repo-klón és CI, bizonyíték-ellenőrzés | **nincs végigkövetve** |
| S5 | a git host függvények a WASM-moduloknak | repó-műveletek a whitelistelt repókon | **nincs végigkövetve**: nem tudom, hogy minden modul megkapja-e, vagy csak az aláírt |
| S6 | operátor-token (`CIC_OPERATOR_SECRET`, `main.go:491-506`) | infra-repo bootstrap token | **nincs végigkövetve** |

**Ténymegállapítás a HTTP-rétegről (olvasott):** a szerver sima `ListenAndServe` (`main.go:45`, nincs TLS), a kezelő lánc csak sebesség- és párhuzamosság-korlát (`middleware.go:81`), és a `cmd/relay` nem-teszt kódjában **nincs bejövő hitelesítési primitív** (az `Authorization` csak kimenő, a cic-flow host függvényben). Ez minden végpontra igaz a grep szerint; az S4 végpontjainak tényleges hatását nem követtem végig, ezért **nem állítom, hogy kihasználhatók**.

**Előfeltétel a szerződés lezárásához:** az S4–S6 végigkövetése, különben a „kerülőút nélkül" állítás nem bizonyítható.

## 3. M2 — modulbetöltés

**Mért ma (P4, P4b):** nincs `.pem` → betölt; „not a pem" `.pem` → betölt; a lánc elutasítása az **egyetlen** fail-closed ág (`bootstrap.go:555`); `TrustStoreLoaded=false` → kihagyva, betölt (`:544`).

| Döntés | Kód | Javaslat |
|---|---|---|
| D-M2-1 aláíratlan modul `prod`-ban | [O] | tiltott: `err != nil`, nincs betöltés |
| D-M2-2 aláíratlan modul `dev`-ben | [O] | csak explicit, kapcsolóval (pl. `CIC_ALLOW_UNSIGNED_MODULES=1`), **nulla host-képességgel**; a kapcsoló nem öröklődik `prod`-ba |
| D-M2-3 hibás vagy nem parse-olható PEM | [S] | mindig elutasítás: egy jelenlévő, de hibás aláírás nem egyenlő a hiányzóval |
| D-M2-4 `TrustStoreLoaded=false` `prod`-ban | [O] | hiba induláskor, nem csendes kihagyás |
| D-M2-5 mit kap egy aláíratlan `dev` modul az S5 host függvényekből | [S] | előbb az S5 végigkövetése |

**Negatív tesztek (mind: `loadModule` hibát ad, a modul nincs a cabinetben, hacsak másképp jelölt):**
- M2-T1 `prod`, nincs `.pem`; M2-T2 `prod`, „not a pem"; M2-T3 `prod`, parse-hiba (érvényes PEM, hibás DER); M2-T4 `prod`, üres trust store.
- M2-T5 `prod`, lánc idegen gyökérre (elutasítás, ma is így van); M2-T6 lejárt tanúsítvány; M2-T7 hibás EKU.
- M2-T8 `dev`, nincs kapcsoló, nincs `.pem` → elutasítás; M2-T9 `dev`, kapcsolóval → betölt, és **nincs** cic-flow és git host képessége (D-M2-5-től függ).
- **Egy teszt, amely tud buknia:** a mostani viselkedésre (P4) a teszt **pirosat** kell adjon a javítás előtt.

## 4. M3 — a schema source assertion aláírásának ellenőrzése

**Mért ma:** `source_assertion` nélkül `asserted=true` mindent elutasító verifier mellett (P-A); a `metadata.sign` csak nem üres, kulcs nélküli nyilvános cert elég (P-B).

**A CIC-Schemas oldal (olvasott, most először):**
- a `sign` egy **Vault transit aláírás** a `base64(sha256(canonical_json({name, version, checksum, build_timestamp})))` felett (`tools/schemalib/artifact.py:69-90`, `tools/infra.py:167`), kanonizálás: Python `json.dumps(sort_keys=True, separators=(",", ":"))`;
- a Vault hívás: `prehashed: true`, `hash_algorithm: sha2-256` (`tools/releaselib/vault_service.py:77-78`), marshaling megadva nincs (a Vault ECDSA alapja ASN.1);
- a fejlesztői tanúsítvány a `createdBy.certificate` mezőben, az `issuer_certificate` mellette.

| Döntés | Kód | Javaslat |
|---|---|---|
| D-M3-1 `source_assertion` kötelező | [O] | igen `prod`-ban; a stub-átjárás csak explicit `dev` kapcsolóval |
| D-M3-2 a `sign` ellenőrzése a cert nyilvános kulcsával a fenti payloadon | [S] | igen. **Feltevés, nem ellenőrzött:** a tanúsítvány nyilvános kulcsa azonos a `vault_key_name` transit kulcs nyilvános kulcsával |
| D-M3-3 `build_timestamp` kötelező és köthető (a Go kód ma `name`, `version`, `checksum`, `sign`-t kér, a timestampet nem) | [S] | kötelező; a friss-ességi korlát (max. kor) külön döntés [O] |
| D-M3-4 a Go-oldali kanonizálás egyezése a Pythonéval | [M] | **mérés kell**: közös vektorok mindkét nyelven (a Forms-os parity-minta szerint), különben egy jó aláírás elutasítódik vagy egy rossz átmegy |
| D-M3-5 a `vault:v1:` előtag kezelése, ismeretlen verzió | [S] | ismeretlen előtag vagy verzió: elutasítás |

**Negatív tesztek:** M3-T1 nincs assertion (`prod`) → elutasítás; M3-T2 hamis `sign`; M3-T3 a `name`, `version`, `checksum`, `build_timestamp` mindegyikének egy bájtnyi módosítása → elutasítás; M3-T4 helyes aláírás idegen kulccsal; M3-T5 nyilvános cert privát kulcs nélkül (a P-B fordítottja: ma átmegy, a javítás után elutasít); M3-T6 `vault:v2:` előtag; M3-T7 a Python által adott valódi vektor elfogadva (D-M3-4 mérése).

## 5. M4 — a `/v1/schema/compile` végpont

**Mért/olvasott ma:** hitelesítés nélküli; a stub-ág a `schema` és `version` mezőt formázatlanul egy YAML-sztringbe fűzi (`schemacompile.go:217`); a Vault-kulcs ugyanaz, mint a ProofTrace recorderé (`main.go:629`); a compose a 8080-at a hostra publikálja (`docker-compose.yml:194`).

| Döntés | Kód | Javaslat |
|---|---|---|
| D-M4-1 hitelesítés módja | [O] | mTLS vagy token, vagy a `prod` alapértelmezetten csak loopback/unix socket mögötti hívás; a döntés az üzemeltetési modellből jön |
| D-M4-2 jogosultság: ki, melyik sémát fordíthatja | [O] | a hitelesített identitásból levezetve; a CIC-Schemas fejlesztői cert tulajdonosa és a `createdBy` kapcsolata nyitott |
| D-M4-3 bemenet-validáció: `schema` és `version` formátuma a `Sprintf` előtt | [S] | szigorú minta, hosszkorlát, tiltott vezérlő- és újsor-karakter |
| D-M4-4 az artefaktum-aláíró kulcs külön legyen a recorderétől (M5) | [O] | igen |
| D-M4-5 a compose alapértelmezett kötése | [O] | `127.0.0.1:8080:8080`, nyilvános kötés explicit döntés |

**Negatív tesztek:** M4-T1 hitelesítő adat nélkül → 401; M4-T2 érvénytelen adat → 401; M4-T3 hitelesített, de nem jogosult → 403; M4-T4 `schema` újsorral → 400, a signer **nincs** hívva; M4-T5 túl hosszú `version` → 400; M4-T6 hitelesítve és érvényesen → 200; M4-T7 az alapértelmezett compose nem köt nem-loopback interfészre.

## 6. A felület-leltár tesztje (a „kerülőút nélkül" állítás alapja)

**Útvonal-osztályozó teszt:** a `newMux` minden útvonalához tartozzon egy kötelező osztályozás (`public` / `authenticated` / `authorized:<szerep>`), és a teszt **bukjon**, ha egy új útvonal nincs a táblában vagy a besorolása nem egyezik a tényleges védelemmel. Ma ez a teszt `/set`, `/v1/*` esetén pirosat adna, ami a leltár fő eredménye is.

## 7. Javasolt sorrend (kis, ellenőrizhető PR-ok)

| PR | Tartalom | Előfeltétel |
|---|---|---|
| PR-0 | **M1** (a CA eltávolítása és őrteszt), kész | review |
| PR-1 | útvonal-osztályozó teszt (csak teszt, a ma ismert állapotot rögzíti, pirossal jelölve a nyitottakat) | S4 végigkövetése |
| PR-2 | M4: hitelesítés, bemenet-validáció, compose-kötés | D-M4-1, 2, 5 |
| PR-3 | M3: aláírás-ellenőrzés + közös Python/Go vektorok | D-M3-1…5, a D-M3-4 mérése |
| PR-4 | M2: `prod` fail-closed, `dev` explicit kapcsoló | D-M2-1…5, S5 |
| PR-5 | M5: külön aláíró kulcs | D-M4-4 |
| PR-6 | M6: explicit `CIC_TRUST_MODE`, üres `prod` store hiba | döntés |

Indoklás a sorrendre: az M4 a hálózatról elérhető, hitelesítés nélküli felület, ezért megelőzi az M3-at; az M2 betöltési útja operátori hozzáférést igényel, ezért a kisebb azonnali kockázat, de a `prod` bevezetése előtt kötelező.

## 8. Amit ez nem állít

Nem állítom, hogy az S4–S6 felületek kihasználhatók vagy védettek. Nem állítom, hogy az M3 feltevése (a cert kulcsa = a transit kulcs) igaz. Nem állítom, hogy a javasolt sorrend az egyetlen helyes. A döntések a tulajdonosé.

## 9. Frissítés (2026-11-08, az M1 mergelése után, `main@1619a48`)

**M1 lezárva:** a #124 (`1619a48`), #125 (`5d5c62b`) és #126 (`59a049b`) mergelve; a `main` push-CI `verify` és `manifest-check` futása a `1619a48`-ra sikeres (futások `42530747255`, `42530747024`, a `headSha` egyezik). Az M1 review PASS.

**S5 nyomkövetése (olvasott, nem mért): a `git` host modul NINCS modulonként kapuzva.**
- `main.go:668-670`: a `git` és a `cic-flow` host modul egyszer, a közös wazero runtime-on regisztrálódik.
- A `cic-flow` függvényei a hívó guest `mod.Name()` nevéből oldják fel a függőségeiket (`cic_flow_registry.go`, hiányzó bejegyzés → elutasítás). A `git` függvényei (`clone`, `fetch`, `checkout`, `commit`, `push`, `status`; `git_host_funcs.go:38-68`) **nem**: a `mod` paramétert csak a memória olvasására használják, a hívást a `RepoID` alapján a `RepoRegistry` whitelist-je korlátozza (csak env-ből regisztrált repók: `CIC_INFRA_REPO_PATH`, `CIC_GIT_SOURCE_LOCAL_PATH`).
- **Következmény:** egy betöltött guest, amely importálja a `git.*` függvényeket, a regisztrált repókon hívhatja őket, **függetlenül a provenance-ától**. Az M2 miatt (aláíratlan modul betölt) ez azt jelenti, hogy az aláíratlan modul és a repó-műveletek között ma nincs modul-szintű kapu; az egyetlen korlát a repo-whitelist.
- **Nem tudom (nem olvastam végig):** hogy a `push` `Remote` és `Refspec` mezőjét (guest-adta sztring) az `ExecGitOps` validálja-e, és hogy a `clone` hova írhat.
- Ez a D-M2-5 válasza: a „mit kap egy aláíratlan dev modul" kérdésre ma **a teljes git host felületet**, a `cic-flow`-t nem.

**Sorrend, két vélemény rögzítve.** A reviewer az M2-t tartja az első prioritásnak (a modulbetöltés fail-closed működése az assertion- és compile-kapuk előtt). Az én javaslatom az M4 volt az elsők között, mert a compile végpont hálózatról, hitelesítés nélkül érhető el, az M2 betöltési útja pedig (aláíratlan modul betöltése) a mért állapotban fájlrendszer-hozzáférést, azaz operátori helyzetet igényel. A két érv nem zárja ki egymást; a döntés a tulajdonosé. Az S5 leletem az M2 mellett szól: az aláíratlan modul és a repó-műveletek között nincs kapu.

