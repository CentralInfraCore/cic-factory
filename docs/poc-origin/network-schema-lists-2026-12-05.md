<!-- SPDX-License-Identifier: CC-BY-NC-SA-4.0 -->
# A valódi hálózati séma listái — 2026-12-05

**Státusz: felmérés; döntések az 5. szakaszban (concept, implementáció külön).** Mérés: a publikus `cic-schema-registry` `main` (`bc87596`), a pinelt Engine
(`cic-primitive-engine` `109d3e2`, bináris `sha256:758b2147…`), CIC_Relay #295. Szintetikus kérésekkel; élő OCI nincs.

## 0. Helyesbítés

A korábbi jelentés („a valódi `NetworkSpaceOracleCloud` séma nem kulcsos listát tartalmaz, ezért a map egészben
elutasítja”) **téves volt**. A `network-space.v0.1.0-src2026.yaml` (`sha256:659b0d06…`) mindkét listája kulcsos:

| Lista | `collection_variant` | Elemmezők |
|---|---|---|
| `secondary_cidr_blocks` | `list` | `cidr` (**kulcs**), más nincs |
| `tags` | `list` | `key` (**kulcs**), `value` |

`objreqmap.Map` a sémát elfogadja. Az akadályok máshol vannak, és az egyik súlyosabb a korábban jelentettnél.

## 1. Mit mondanak a meglévő szerződések

| Forrás | Szabály |
|---|---|
| Primitives (`schemas/atomic/shape.yaml`; `proposals/atom-grammar` §2.3) | `list` = kulcsos lista, minden listának van kulcsa; `set` = kulcs nélküli skalárok. A `list` alapértelmezésben rendezetlen (`ordered: false`); a hálózati séma nem jelöl rendezettséget |
| Forms | elemazonosság szerint rendezett kulcsos lista; a szerzői hiány (`authored_absent`) és a kifejezett üres lista külön eset (referencia-vektorok: Relay #294) |
| Engine | az elemek az intent és a megfigyelt oldal azonosság-uniója; verdikt csak a terv elem-útvonalaira keletkezik; ismételt azonosság elutasított (`PATH_DUPLICATE_IDENTITY`) |

## 2. Mérés: az Engine a pinelt binárissal

### 2.1 Csak kulcsmezőből álló lista, üres elem-terv (a mai `objreqmap` kimenete a `secondary_cidr_blocks`-ra)

| Eset | Verdikt | `fields` |
|---|---|---|
| egyező | `CONFORMANT` | üres |
| a szolgáltatónál plusz elem | **`CONFORMANT`** | üres |
| hiányzó elem | **`CONFORMANT`** | üres |
| a lista meg sem figyelt | **`CONFORMANT`** | üres |

Ez **hamis megfelelőség**: a lista tagsága sehol nincs összehasonlítva.

A Relay-oldalon a kötési rekord kérése egyetlen lista megfigyelt oldalát sem vezeti le. A CIC_Relay `main` (`e285917`) ezért
a csak kulcsmezős vagy üres intentű listát tartalmazó tervnél kérést adott ki, amely nem hordozta a listát. Éles használat
nincs (a kötés csak szintetikus bemenettel futott). A Relay #295 az ilyen tervet elutasítja (`BOUND_COVERAGE_MISMATCH`), a
megfeleltetés a listás objektumot egészben (`OBJREQ_FIELD_UNMAPPED`).

### 2.2 Értékmezős lista

| Eset | Verdikt |
|---|---|
| átrendezett elemek | `CONFORMANT` |
| plusz elem a szolgáltatónál; üres intent mellett is | `DRIFT` |
| hiányzó elem (`absent` coverage) | `DRIFT` |
| üres intent, üres vagy hiányzó megfigyelt oldal, elem nélkül | `CONFORMANT`, akkor is, ha a lista meg sem figyelt |
| ismételt kulcs | elutasítás |

### 2.3 A kulcsmező maga elem-levélként a tervben

| Eset | Verdikt |
|---|---|
| egyező | `CONFORMANT` |
| plusz elem | `DRIFT` |
| hiányzó elem (`observed` vagy `absent` coverage) | `DRIFT` |
| elem coverage-bejegyzés nélkül | `INCOMPLETE` |
| üres intent, a lista meg sem figyelt, nincs elem | `CONFORMANT` |

A meglévő Engine-szerződés tehát **mesterséges kulcs és Engine-változtatás nélkül** kifejezi a tagságot: a séma saját
kulcsmezője kerül a terv elem-levelei közé. Egyetlen rés marad: az elem nélküli eset, ahol a verdikt nem tudja, hogy a
listát megfigyelték-e. Ezt a kérés levezetőjének kell zárnia: lista csak `observed` coverage-dzsel vehet részt, különben
nincs kérés.

## 3. Ami a valódi séma feldolgozásához hiányzik

| # | Hiány | Hol |
|---|---|---|
| H1 | listatagság a tervben (kulcs-levél) | `objreqmap`: új szerződésazonosító vagy a `/2` bővítése |
| H2 | lista-coverage és a lista megfigyelt oldalának levezetése; elemenkénti coverage-útvonalak | `boundrecord`, `observation` |
| H3 | `cidrBlocks` → `cidr_block` (`first-element`) **és** `secondary_cidr_blocks` (a további elemek `cidr` kulcsú rekordokként) | megfeleltetés: új, kifejezett művelet |
| H4 | `freeformTags` (map) → `tags` (`key`/`value` rekordok); a `definedTags` névteres, nem feltétlenül string értékű | megfeleltetés: új, kifejezett művelet; a `definedTags` sorsa döntés |
| H5 | a többi skalár (`ipv6_enabled` …) coverage-szabálya és típusa a megfigyelési fajtában | `observation` szabályok, modul |
| H6 | aláírt megfeleltetés-release a valódi sémához | éles aláírás HOLD; mérés szintetikus aláíróval, a valódi séma bájtjaival lehetséges |
| H7 | a teljes valódi objektum végigvitele Forms → map → Engine → verifier | integrációs mérés H1–H5 után |

A `cidrBlocks[0]` elsődleges volta a registry megfeleltetés-fájljának állítása; a szolgáltatói garanciát ez a felmérés nem
ellenőrizte. A `first-element` egymagában a teljes CIDR-konfigurációt nem igazolja: H3 mindkét felét együtt kell mérni, és
a két mező együtt fedje a listát (üres `cidrBlocks` elutasítás; ismételt blokk elutasítás).

## 4. Döntést igénylő pontok (a javaslatok; a döntés az 5. szakasz)

| # | Döntés | Javaslat |
|---|---|---|
| L-D1 | listatagság: kulcs-levél a tervben (Relay), vagy tagsági verdikt az Engine-ben (új verdikt-szerződés) | kulcs-levél a Relay-ben, `observed` lista-coverage előfeltétellel. Az Engine üres elem-tervre adott `CONFORMANT`-ja külön issue az Engine repóban: elutasítás vagy dokumentált előfeltétel |
| L-D2 | a lista-támogatás szerződésazonosítója | `cic-object-request-map/3` és `cic-provider-correspondence/2`; a `/1` és `/2` jelentése változatlan |
| L-D3 | `rest-records` (a lista 1. elemtől, `cidr` kulcsú rekordokként; ismételt vagy nem string elem elutasított) és `map-records` (string értékű map `key`/`value` rekordokként) | mindkettő elfogadása zárt, normatív műveletként; nem általános transzformáció |
| L-D4 | `definedTags` | a PoC-ban nincs leképezve, és a `tags` összehasonlítás **csak** a `freeformTags`-re vonatkozik, ezt a claim nevezze meg; ha ez mezőelhagyásnak számít, akkor a `definedTags`-et tartalmazó válasz elutasítása |

Becslés H1–H5, H7: 8–16 óra; H4 a `definedTags` döntésétől függ.

## 5. Döntések (tulajdonos, 2026-12-05)

| # | Döntés |
|---|---|
| L-D1 | **IGEN.** Saját kulcsmező mint elem-levél, kötelező lista-coverage mellett. A meg nem figyelt lista nem azonos a megfigyelt üres listával. Az Engine saját szerződéses kérdése külön javítandó; nyilvános issue egyelőre HOLD |
| L-D2 | **IGEN.** `cic-object-request-map/3` és `cic-provider-correspondence/2`; a korábbi szerződések jelentése változatlan |
| L-D3 | **IGEN.** `rest-records` és `map-records`, zárt normatív műveletként. A `first-element` és a `rest-records` együtt fedje a teljes CIDR-listát; az ismétlődés ellenőrzése a teljes forráslistára vonatkozik |
| L-D4 | **A `definedTags` egyszerű kihagyása NEM elfogadott**: a publikált `NetworkSpaceOracleCloud` séma a `tags` mezőt `freeformTags` + `definedTags` megfeleltetésként írja le. A PoC-ban a `freeformTags` támogatott, ha a `definedTags` igazoltan üres; nem üres vagy nem megfelelően megfigyelt `definedTags` esetén fail-closed. A teljes névteres tagtámogatás későbbi feladat |

A javítás ellenőrzéséhez kötelező Relay-acceptance esetek:

| Intent | Megfigyelt lista | Elvárt |
|---|---|---|
| azonos elemek | azonos elemek | `CONFORMANT` |
| azonos elemek | eltérő sorrend | `CONFORMANT` |
| lista | többletelem | `DRIFT` |
| lista | hiányzó elem | `DRIFT` |
| üres lista | megfigyelt üres lista | `CONFORMANT` |
| üres lista | nem megfigyelt lista | elutasítás |
| lista | ismételt elemazonosság | elutasítás |

A teljes acceptance a valódi publikált hálózati sémával is mérendő; a szintetikus bizalmi környezet és a valódi
release-admisszió különbsége explicit marad. PR-D1 implementációja párhuzamosan folytatható. Éles aláírás, élő OCI,
Root CA, T3 és Replay **HOLD**.

