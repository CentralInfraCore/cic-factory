# Közös release-admission szerződés: tervezet (Registry, Forms, Relay)

**Státusz:** **tervezet, review-ra**; nem elfogadott. Nincs implementáció, aláírás, commit, push. Cél: **ne keletkezzen három eltérő szemantikájú verifier**. A szerződés **közös szemantika**, nem közös futó szolgáltatás és nem közös nyelv vagy könyvtár. A production-integráció formája **külön döntés**.
Bemenet a review-hoz: a scratch referencia-verifier (`tests/release-status/verify_status.py`), a **21 vektor** (`vectors.yaml`, és szigorú JSON-ban `vectors.json`), a scratch séma (`release-status.schema.yaml`). **Ez nem production-integrációs bizonyíték.**
Minta: a CIC meglévő Go/Rust **differenciális modellje** (cic-primitive-engine `conformance/differential/`): azonos, szigorú JSON vektorok, nyelvenként saját futtató, csoportonként kimondott elvárás.

## 1. Mit kell közösen meghatározni

| # | Elem | Miért közös |
|---|---|---|
| 1 | **Kanonikus bemenet és ellenőrzési sorrend** | a determinisztikus eredménykódhoz |
| 2 | **Trust anchor és aláírói capability** | ugyanaz a bizalmi gyökér és ugyanaz a `release-status:issue` képesség, mindhárom fogyasztónál |
| 3 | **Frissességi és anti-rollback követelmény** | a head replay/fork/első befogadás ugyanúgy értelmezett |
| 4 | **Determinisztikus eredménykódok** | a kimenet nyelv- és komponens-független |
| 5 | **Közös pozitív és negatív conformance vektorok** | a három implementáció ugyanazt a korpuszt futtatja |

## 2. Bemenetek (kanonikus)

`artifact` (a fájl nyers bájtjai), `status_records[]`, `head` (vagy hiányzik), `trust_bundle` (trust anchor(ok), a `release-status:issue` képesség definíciója, `minimum_head_sequence`), `policy` (`max_age`), `state` (a befogadó magas vízjele: legnagyobb elfogadott head-sorszám és root), `now` (UTC), `time_evidence` (az aláírás időbizonyítéka, ha van). A **kanonikus forma** (tartalmi digest, rekord-digest, root) a **nyelvfüggetlen kanonizálás** kérdése: **nyitott**, a referencia placeholder-t használ.

## 3. Ellenőrzési sorrend és eredménykódok

**Invariáns:** a befogadás **kizárólag akkor sikeres, ha minden kötelező állítás ellenőrzése sikeres.** Az első hibakód determinisztikus kiválasztása **diagnosztikai szerződés**, nem helyettesíti a teljes ellenőrzési követelményt. A **logikai hibaprioritás nem azonos a függvényhívások sorrendjével** (az állítások független adatfüggőségei miatt): a referencia minden állítást külön értékel, és a diagnosztikai kód a legmagasabb prioritású sikertelen állítás kódja. A három állítás **külön dimenzió**: *hiteles* (A1), *friss* (A3), *alkalmazható* (A4); a **helyesség** a release-idejű kapuk (V-1..V-7, CI) feladata, a fogyasztó azt a státuszrekordon át használja.

| Lépés | Állítás | Eredménykódok | Referencia-verifier |
|---|---|---|---|
| **A1** | az artifact hiteles: a `build_hash` a `release:` előtti bájtokra; szerző- és ellenjegyzés-aláírás; **külső trust anchorig** épülő lánc; tanúsítvány-érvényesség az **időbizonyíték** szerint | `ARTIFACT_HASH_MISMATCH`, `SIGNATURE_INVALID`, `UNTRUSTED_ANCHOR`, `CERT_EXPIRED_AS_OF`, `UNVERIFIED_TIME` | **nincs megvalósítva** (az aláírás HOLD) |
| **A2** | a tartalmi és az artifact-identitás meghatározható | `CONTENT_DIGEST_UNDETERMINED` | nincs (a kanonizálás nyitott) |
| **A3** | a státuszhalmaz és a head érvényes és friss | `UNVERIFIED_FRESHNESS`, `INVALID_RECORD`, `INVALID_ISSUER`, `BAD_CHAIN`, `NOT_YET_VALID`, `STALE_EXPIRED`, `STALE_AGE`, `REPLAY`, `FORK`, `ROOT_MISMATCH` | **megvalósítva** (21 vektor) |
| **A4** | az alkalmazhatóság: tartalom-hatókörű státusz | `ADMIT`, `REFUSE:not-applicable`, `REFUSE:restricted`, `FAIL_CLOSED:<A3-kód>` | **megvalósítva** |

**A referencia tényleges A3-elsőbbsége** (a szerződés felülvizsgálandó választása): (1) hiányzó head → `UNVERIFIED_FRESHNESS`; (2) rekord- és lánc-hibák (`INVALID_RECORD`, `INVALID_ISSUER`, `BAD_CHAIN`); (3) `NOT_YET_VALID`; (4) `STALE_EXPIRED`; (5) `STALE_AGE`; (6) `REPLAY`/`FORK`, vagy első befogadásnál a minimum-sorszám; (7) `ROOT_MISMATCH`. **Nyitott:** a lánc-hibák a frissesség előtt álljanak-e (a referencia szerint igen).

## 4. A scope-határ (kimondva)

A referencia-verifier **csak az A3 és A4 lépést fedi**; az **A1 (hitelesség, trust anchor, időbizonyíték) és az A2 (kanonizálás) nincs megvalósítva**, az aláírás-ellenőrzés a vektorokban nincs. A három konkrét fogyasztó (Registry, Forms, Relay) production-integrációja **nem igazolt**.

## 5. A 21 vektor fedettsége a szerződés ellen

| Lépés / követelmény | Vektorok | Hiány |
|---|---|---|
| A4 tartalom-hatókör (az újraaláírás nem oldja fel) | V01, V02, V03, V18, V19, V20, V21 | — |
| A3 frissesség (kor, lejárat, jövő) | V05, V06, V17 | a határérték (`valid_until == now`, `age == max_age`, skew-határ) |
| A3 anti-rollback | V07 (replay), V08 (fork), V18, V19 | — |
| A3 első befogadás | V09, V10 | a `sequence == minimum` határeset |
| A3 lánc, issuer, visszatartott rekord | V11, V12, V13, V14 | duplikált sorszám; más séma rekordjai; ismeretlen `kind`/státusz |
| Rekord-érvényesség | V15, V16 | — |
| **A1 hitelesség, trust anchor, aláírás, időbizonyíték** | **nincs** | **teljes hiány** |
| **A2 kanonikus digest** | **nincs** | **teljes hiány** |
| Elsőbbség (több hiba egyszerre) | **nincs** | **hiány**: kell vektor a determinisztikus sorrend rögzítésére |
| A státusz-rekord és a head **aláírása** | **nincs** | **hiány** |

**Következmény:** a 21 vektor jó **kiindulási alap** az A3/A4-hez, de a közös szerződéshez az **A1, A2, az elsőbbség és a határértékek vektorai** még hiányoznak. Ezeket a szerződés elfogadása után, a kanonizálás eldöntésével lehet megírni.

## 6. A vektorformátum és a fogyasztók

- **Formátum:** szigorú JSON (a differenciális minta szerint: nincs YAML-olvasó-függés), vektoronként `id`, `description`, bemenetek, `expect_head`, `expect_admit`. Mért: a `vectors.json` a scenario-táblával azonos (teszt), és a referencia-verifier a JSON-ból is minden elvárást reprodukál (28 teszt PASS).
- **Fogyasztók és nyelvek (javaslat, nem döntés):** Registry (Python) a befogadási úton; Forms (Go) a pin-ellenőrzésnél; Relay (Go) a modul/séma betöltésnél. A **vektorokat vendorolni kell** a fogyasztókba (a `vcn-v1` minta: manifesttel védett másolat), és minden fogyasztó CI-je ugyanazt a korpuszt futtatja. **Differenciális gate:** a futtatók eredménye vektoronként egyezzen.
- **Nem szükséges:** új szolgáltatás, közös nyelv, közös könyvtár. A **szerződés** a közös, nem a megvalósítás.

## 7. Döntések, amelyek a tulajdonosra várnak

1. A hat szerződéses elem (1. fejezet) és a lépés-sorrend elfogadása (A1..A4), a lánc-hibák és a frissesség elsőbbsége.
2. A **trust bundle** formája és terjesztése (a head első befogadásának minimuma ezen múlik).
3. A `release-status:issue` képesség formája (tanúsítvány-attribútum vagy aláírt jogosultsági jegyzék).
4. A kanonikus forma nyelvfüggetlen kanonizálása (a digestek és a root alapja).
5. Az időbizonyíték formája és hatósága (A1).
6. A production-integráció formája fogyasztónként (függvény/könyvtár/vendorolt korpusz + CI gate): **külön döntés**.

## 8. Amit ez a dokumentum nem tesz

Nem ír implementációt a Forms-ba vagy a Relay-be, nem módosít repót, nem állítja, hogy a referencia-verifier eredménye production-bizonyíték, és nem dönt a trust bundle vagy a kanonizálás formájáról.


---

## 9. Frissítés (negyedik kör, 2026-11-27): bizalmi gyökér, vektorok, trust bundle

### 9.1 Az A1–A4 felosztás megtartva, kiegészítve a bundle-állítással

A közös szemantikai felosztás: **A1 Authenticity** (külső trust anchor, aláírás, aláírói jogosultság), **A2 Identity** (kanonizálás, content és artifact digest), **A3 Freshness** (head, replay és rollback védelem), **A4 Applicability** (ReleaseStatus, korlátozás, elfogadhatóság). A referencia-modell egy **nulladik állítást** is kimond: a **trust bundle** maga elfogadható-e. Állítások (prioritás szerint): `bundle` > `authenticity` > `identity` > `freshness` > `applicability`.

### 9.2 Trust bundle: önálló, verziózott bizalmi konfigurációs artifact (tervezet)

| Tartalom | Feladat |
|---|---|
| Bundle identity | verzió és digest |
| Trust anchors | elfogadott gyökértanúsítványok |
| Authority bindings | elfogadott aláírói szerepek |
| Capability assignments | ki milyen állítást adhat ki (`artifact:sign`, `artifact:countersign`, `release-status:issue`, `trust-rotation`) |
| Accepted profiles | elfogadott szerződésverziók |
| Initial checkpoint | az első befogadás minimális hitelesített állapota (`min_head_sequence`) |
| Rotation policy | a trust anchor cseréjének szabályai |

**A trust bundle nem hitelesítheti saját magát** a benne található gyökértanúsítvánnyal. A legfelső bizalmi állítás az **operátor által kontrollált trust domainből** érkezik: az operátor a bundle **digestjét rögzíti** (`pinned_bundle_digest`) és a **minimális bundle-verziót** (`minimum_bundle_version`). Eredmények: `BUNDLE_NOT_PINNED` (a bemutatott bundle nem az operátor által rögzített), `BUNDLE_STALE` (a verzió a minimum alatt). A modul-manifestek és az ABI-profilok befogadása (O-1) később ugyanezt a bizalmi gyökeret használhatja.

### 9.3 A célzott ellenpróbák: lefedés (a referencia-modellen, **nem production**)

Az A1 aláírásokat a modell **absztraktan** kezeli (`signs`, `sig_ok`, lánc-azonosítók): a szemantikát rögzíti, nem valós kriptográfiát ellenőriz.

| Tesztterület | Ellenpróba | Vektor | Állapot |
|---|---|---|---|
| Trust anchor | a saját beágyazott root nem elegendő | AD02 | modellen PASS |
| Aláírás | módosított tartalom, nem ellenőrizhető aláírásérték, hiányzó ellenjegyzés | AD03, AD04, AD06, AD16 | modellen PASS |
| Capability | nem jogosult aláíró; a bundle (nem a rekord) adja a kibocsátói jogot | AD05, AD07 | modellen PASS |
| Content identity | azonos tartalom, eltérő artifact; eltérő tartalom nem esik össze | AD08, AD09, AD10 | modellen PASS |
| Canonicalization | reprezentációs eltérés (flow/block stílus) azonos identitás; nem értelmezhető tartalom | AD11, AD12 | modellen PASS (placeholder kanonizálás) |
| Hibaprioritás | több egyidejű hiba determinisztikus eredménye, minden állítás értékelve | AD13, AD14, AD15 | modellen PASS |
| Időhatárok | `valid_until == now`, +1 s, `age == max_age`, +1 s, skew-határ | AD17–AD22 | modellen PASS |
| Tanúsítvány-idő | nem lejárt; lejárt időbizonyíték nélkül `UNVERIFIED_TIME`; bizonyíték lejárat előtt/után | AD23–AD26 | modellen PASS |
| Bootstrap | elavult első bundle; nem rögzített (önhitelesítő) bundle; első befogadás a minimummal és alatta; replay | AD27–AD31 | modellen PASS |
| Lánc és hatókör | duplikált sorszám; más séma rekordjai nem korlátozzák | AD32, AD33 | modellen PASS |
| Trust rotation | jogosulatlan anchor-csere; érvénytelen aláírás; rossz digest; downgrade; üres anchor-halmaz | RT02–RT07 (RT01 elfogadott) | modellen PASS |

**Mérés:** 33 admission és 7 rotation vektor + a korábbi 21 státusz-vektor; **73 teszt PASS**; a javított mutációs harnessel (alap előbb lefut, csak futó, bukó teszt számít kill-nek) **14/14 (státusz) és 20/20 (admission) mutáns megölve**.

### 9.4 Amit a modell nem fed (kimondva)

Valós aláírás- és tanúsítvány-ellenőrzés; normatív kanonizálás; a trust bundle és a státusz/head **wire formátuma**; a trust bundle terjesztése és frissítése (egy elavult bundle mellett a visszajátszás nem zárható ki teljesen: az operátor `minimum_bundle_version`-je a védelem); a történeti időbizonyíték **konkrét szolgáltatója**. A szolgáltató kiválasztása **nem előfeltétele** a többi admission-funkciónak: időbizonyíték nélkül a verifier az adott történeti állításra **`UNVERIFIED_TIME`** eredményt ad (AD24).

### 9.5 Nem három production-verifier

Ne induljon a Registryben, a Formsban és a Relay-ben három eltérő szemantikájú production-verifier fejlesztése. A közös vektorkorpusz és a közös szemantika a szerződés; a production-integráció formája fogyasztónként **külön döntés**.
