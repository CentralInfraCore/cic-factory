# WP-4 — A hét döntési kérdés (teljes szöveg)

Állapot: 2026-12-01; **frissítve 2026-12-02** (lásd a lenti „Tulajdonosi döntések 2026-12-02” blokkot). A WP-4c–i implementációja az összevont review-ig HOLD. Minden kérdésnél: a kérdés, az opciók, egy
**mért** ellenpélda, a következmény és ajánlás. Lezárt = a tulajdonos 2026-11-30-i állásfoglalása; nyitott = döntés kell.

Pinek: Forms `main` `c183e76` (+ PR #175, #176), Engine `ba41861` (+ PR #71, #72), registry `3d493d5`, Relay #240 `9365c1c`.

| # | Kérdés | Állapot |
|---|---|---|
| 1 | Authored absence: reprezentáció és levezetési szabály | **lezárt 2026-12-02**: dokumentumszintű jelölő (`wp4-authored-absent-decision.md`); a defaultos mező esete fail-closed REFUSE |
| 2 | Belépési pont a kulcsolt lista anyagosításához | **lezárt** (külön belépési pont); a kimeneti kulcsforma **lezárt 2026-12-02**: ADR 0006 kanonikus útvonal |
| 3 | Provenance elnevezés | **lezárt** (`schema_default`) |
| 4 | A numerikus profil helye az anyagosítási útvonalon | **lezárt 2026-12-02**: külön PoC-validált típus, amelyet a `ParsePoC` állít elő |
| 5 | Capability forrása és admission | **részben lezárt** (három külön fogalom), a forrás nyitott (WP-1) |
| 6 | A séma `capability:` attribútuma és az Engine enum névütközése | **részben lezárt**, a registry-oldali lépés nyitott |
| 7 | Forms–Engine pin sorrend | **lezárt 2026-12-02**: második, explicit PoC Engine-pin; a történeti production-pin változatlan |

---

## 1. Authored absence

**Lezárt:** a presence, provenance, capability és coverage négy külön dimenzió; az `authored_absent` nem provenance-érték, nem
tiltás, nem törlési szándék, nem explicit `null` és nem `observed_absent`. Egy opcionális mező puszta kihagyása **nem**
alakítható automatikusan `authored_absent`-té.

**Nyitott:** (a) mi az az **explicit jelölő**, amellyel a szerző deklarált hiányt ír; (b) mi a kihagyott opcionális mező állapota.

**Mért háttér.** A két objektumban 9 opcionális, default nélküli config-mező van (network-space 6, subnet 3). A Forms
`MaterializeFlat` ma az ilyen, nem írt mezőt `omitted_optional`-lel utasítja el. Az `ExpectedKeys` a séma **összes** deklarált
felső szintű nevéből készül, a nem írt opcionálisakból is (`go/materialize.go`).

**Opciók**

| | Kihagyott opcionális mező | Deklarált hiány |
|---|---|---|
| A | „nem deklarált": nincs a kimenetben, nincs az `expected_keys`-ben | nincs; nem fejezhető ki |
| B | „nem deklarált" | explicit jelölő a dokumentumban (pl. `tags: {absent: true}` vagy külön szintaxis) → `authored_absent` presence-állapot |
| C | automatikusan `authored_absent` | — (**elvetve**) |

**Ellenpélda C-re (mért szerkezetből):** egy subnet-dokumentum nem írja a `tags`-et. C mellett ez „deklarált hiány" lenne, és a
Relay a megfigyelt címkéket eltérésként, törlendőként értelmezhetné. A szerző csak nem foglalkozott a címkékkel.

**Ellenpélda A-ra:** nincs mód kimondani, hogy „ennek a mezőnek szándékosan üresnek kell lennie", pedig ez a megfigyelési PoC egyik
állítása lehet.

**Következmény, amit az `expected_keys` miatt el kell dönteni:** az Engine `try_new` pontos halmazt követel. Ha a kihagyott
opcionális mező megengedett, az `expected_keys` nem származhat a séma összes nevéből: *kötelező + írt + defaultolt (+ explicit
hiány)* kell legyen. Ez a WP-4f ellenpróbájával (kivett elem nem adhat hamis teljességet) együtt módosítja a mostani levezetést.

**Ajánlás: B.** A kihagyás „nem deklarált", a deklarált hiány explicit jelölő. A jelölő szintaxisát a schema-szerzőkkel
(registry) kell egyeztetni, mert az Access-atom kulcskészletét érinti (`value`, `access`, `modify`, `inherit`, ...).

## 2. Belépési pont a kulcsolt lista anyagosításához

**Lezárt:** külön belépési pont; a `MaterializeFlat` történeti, fail-closed szerződése változatlan marad; a meglévő
könyvtári képességek (`PathOf` elemidentitás, `ApplyDefaults`, `CanonicalBytes`) újrahasznosítandók; párhuzamos szemantikai motor
nem engedélyezett.

**Mért háttér.** Mind a négy valódi séma lefordul, de a `MaterializeFlat` mindegyiket `not_flat` okkal elutasítja (`tags`,
`secondary_cidr_blocks`).

**Nyitott (2b): a kimeneti kulcs formája.** Az Engine `MaterializedObject` lapos map: mezőnév → mező. Egy lista-elem mezőjének
kulcsa lehet:

| Opció | Kulcs | Megjegyzés |
|---|---|---|
| a | az ADR 0006 kanonikus útvonal: `$.tags[{key="env"}].value` | pontosan az Engine protocol 2 megfigyelési útvonalának alakja; a Forms `FormatPath` ugyanezt adja (mért roundtrip) |
| b | `tags/env/value` vagy más, saját kódolás | új kódolás, új hibalehetőség (ütközés) |

**Ellenpélda b-re:** két kulcsérték, `a/b` és `a`,`b`, ütközhet; az a kódolás nem bizonyított ütközésmentesnek. Az a) opciónál az
ütközésmentességet a `cic-elemid/1` vektorok már fedik (56 → 57 a 60-ból egyezik).

**Ajánlás: a)**, vagyis az útvonal a kulcs, és az `expected_keys` elemei is útvonalak.

## 3. Provenance elnevezés

**Lezárt:** a kódban élő `schema_default` marad. A `default-injected` a művelet leírása, nem enum-érték. Az érték eredete három
érték: `authored`, `schema_default`, `derived`. A `derived` a két PoC-séma intent-oldalán nem fordul elő.

## 4. A numerikus profil helye az anyagosítási útvonalon

**Mért:** a profil két helyen ellenőrizhető, és a kettő nem egyenértékű. (i) **Token-szinten** (`ParsePoC` / `parse_poc`): ez
látja az eredeti szöveget, és elutasítja a `-0`-t, a `+1`-et, a `1e0`-t, a `1.0`-t. (ii) **Érték-szinten**
(`CheckNumericProfile` egy csomópont-fán): ez csak a `±(2^53−1)` tartományt és a nem hordozott számokat látja; a `-0` már `0`, a
`+1` már `1` (veszteséges).

**Opciók**

| | Hely | Gyengeség |
|---|---|---|
| a | az anyagosítás paramétere: „a profil be van kapcsolva", a hívó felel azért, hogy a dokumentumot `ParsePoC`-cal olvasta | a hívó elfelejtheti; a token-szintű ellenőrzés kimaradhat, és a `-0` / `+1` átmegy |
| b | az anyagosítás csak „profilozott dokumentumot" fogad (külön típus, amelyet csak `ParsePoC` állít elő) | több API-felület |
| c | külön admission-lépés a Forms előtt | kétlépéses, a két lépés közti dokumentumot nem kötjük |

**Ellenpélda a-ra:** egy hívó `Parse`-szal olvas, majd `CheckNumericProfile`-t hív: `+1` és `-0` átmegy, miközben az Engine
`profile_ok` ugyanazt a tokent elutasítja → Forms és Engine eltér, és ezt semmi nem jelzi.

**Ajánlás: b.** A fail-closed forma: az anyagosítás nem fogad profil nélkül beolvasott dokumentumot a PoC-úton.

## 5. Capability forrása és admission

**Lezárt:** három külön fogalom: (1) *séma-capability* (`tagging`, `ipv6`, ... funkcionális képesség), (2) *provider
capability state* (`implemented` / `not_implemented` / `deprecated`), (3) *capability admission* (az állítás eredete,
hitelessége, alkalmazhatósága). Az Engine enumját nem bővítjük. A hívói map nem lehet tetszőleges, igazolatlan állítás.

**Mért:** a `MaterializeFlat` a capability-t hívói mapként kapja, és a kód maga mondja ki, hogy a digest nem állítja, hogy a hívó
jogosult az értékre.

**Nyitott:** *honnan* jön a hitelesített capability-adat, és ki hitelesíti.

| | Forrás | Függés |
|---|---|---|
| a | a provider-binding artifact (Vault CA által ellenjegyzett), amely a pontos séma artifact-identitásához és a provider-hez kötött | WP-1 trust és registry admission |
| b | a registry-ben a séma mellett pinelt capability-fájl | séma-release változás |
| c | hívói map | **elvetve** |

**Ellenpélda c-re:** egy hívó `not_implemented`-et ír egy mezőre, amelyet a provider valójában támogat; a Forms ezt tárolja, a
digest rögzíti, és az Engine a mezőt „nem kezelendőnek" látja, miközben ez senki hiteles állítása.

**Következmény:** a *hitelesített* `not_implemented` és az *ellenőrizetlen* capability külön állapot; az utóbbi admission
REFUSE. Ajánlás: **a)**, de a megvalósítás a WP-1-től függ, ezért a WP-4h a sorrendben utolsó.

## 6. A séma `capability:` és az Engine enum névütközése

**Mért:** a registry-sémák `capability:` attribútuma (`tagging`, `ipv6`, `dns_label`, `secondary_cidr`, `dns_toggles`)
funkcionális jelölő; az Engine `capability` enumja `implemented`/`not_implemented`/`deprecated`.

**Opciók:** (a) csak dokumentálni a különbséget a Formsban és az Engine-ben; (b) a registry attribútumot átnevezni (pl.
`feature`).

**Ellenpélda b-re:** a registry-sémák aláírt release-fájlok; az átnevezés új séma-release-t és újraaláírást igényel, ami a
korábban rögzített release/aláírás HOLD alá esik.

**Ajánlás: a)** most; az átnevezés külön, a registry tulajdonosával egyeztetett lépés.

## 7. Forms–Engine pin sorrend

**Mért:** a Forms Engine-pinje `a6a06806…` (`testdata/p5/engine-pin.txt`), ami nem az Engine #70 feje. A numerikus korpusz
(#72) és az elemidentitás-vektorok (#175) az Engine **nem merge-elt** ágaira pinelnek.

| | Opció | Kockázat |
|---|---|---|
| a | a Forms production-pin migrációja az Engine #69/#70 merge után | a PoC addig nem fut a Forms termelési pinjén |
| b | migráció most a PR-fejre | merge-elatlan commitra pinelt production-pin; az ág mozoghat |
| c | **második, explicit PoC-pin** a vektorfájlokhoz (ez történt a `.pin` fájlokkal), a production-pin érintetlen | két pin karbantartása |

**Ajánlás: c)** a production-pin migráció (HOLD) nélkül; a `.pin` fájlok már ezt a mintát követik (repo, commit, path, sha256).

---

## 8. Új, az előző körből: ADR 0007 hatókör

A `PATH_EMPTY_NAME` és `PATH_SYNTAX` mostantól `path_of` fázisban is előfordul (Forms #175). A `corpus/codes.yaml` szabálya szerint
egy `stable` kód minden felsorolt fázisához kell negatív corpus-eset; ezt a corpus-ellenőrző mérten kikényszeríti
(`PHASE_UNUSED`). A célzott pontosítás tehát nem csak szöveg: `codes.yaml` + ADR 0007 táblázat + legalább egy corpus-eset, és az
ADR 0005 szerint a synthetic fa kulcsmezőire a gate megkötéseket tesz. Ajánlás: külön PR; addig a kódok használata a #175-ben
tesztekkel (vektorok és unit-tesztek) fedett, de a regisztrációja nem.

---

## Tulajdonosi döntések 2026-12-02 (rögzítés)

Forrás: a tulajdonos 2026-12-02-i irányító üzenete; a döntések a fenti kérdéseknél „Ajánlás” néven szereplő
javaslatokat **nem** írják felül, hanem lezárják. Az eredeti szöveg a történeti állapotot őrzi.

| # | Döntés |
|---|---|
| 2b | **Pontosítva 2026-12-02-án (1b):** az ADR 0006 az identitás-, megfigyelés-, ítélet- és evidence-útvonalak normatív nyelvtana, **nem** a materializált objektum kötelező tárolási kulcsa. Az objektum felső szintű mezőneveket és strukturált lista-értékeket használ; az elem-szintű provenance a receiptben marad. (Az eredeti „az `expected_keys` elemei is útvonalak” megfogalmazást ez felváltja: az `expected_keys` felső szintű nevek, az elem-/mezőszintű teljességet az `ExpectedPaths` adja.) |
| 4 | A numerikus profil külön, PoC-validált típuson él, amelyet kizárólag a `ParsePoC` állít elő. A `Parse` szerződése változatlan. |
| 7 | Második, explicit PoC Engine-pin (a `.pin` fájlok mintája); a történeti production-pin érintetlen, a migráció HOLD. |
| 1 | **Lezárt.** Dokumentumszintű `authored_absent` jelölő, nem a ManagedEntity mezője; a részletek és az ellenpróbák: `wp4-authored-absent-decision.md`. |
| ADR 0007 | Külön PR a `codes.yaml`, az ADR 0007 táblázat, a negatív corpus-eset és a runner/gate követelményeivel. |

| 1b | **Objektum-alak: lista-értékű.** A lista egy mező, értéke a rekordok sorozata az elem-identity útvonal bájtsorrendjében. Az Engine-ítélet mért: CONFORMANT (a levél-kulcsos alak DRIFT/NOT_COMPARABLE volt). |
| receipt | A receipt bővítése GO, a történeti szerződés megőrzésével: motor-formájú receipt + elem-evidence, objektumhoz és receipthez kötve; másik objektum receiptje elutasítandó. Részletek és határ: `wp4-engine-receipt-boundary-finding.md`. |
| ExpectedKeys | A függetlenség az új alakban is kötelező; ellenpróba mező-, elem-, elemmező-, receipt- és kötési szinten. |
| üres lista | Az explicit üres lista reprezentációja GO (mező üres sorozattal). Az Engine azonos értékelése külön finding (`wp4-empty-vs-omitted-list-finding.md`), az Engine szerződését nem módosítjuk automatikusan. |
| L2 | A Forms→Engine L2 acceptance külön, SHA-pinelt cross-repo CI-kaput kap (`l2-engine`), ahol a `CIC_ENGINE_BIN` hiánya FAIL. |

Nyitott marad: #5 (capability forrása, WP-1-től függ), #6 (registry-oldali lépés).
