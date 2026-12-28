<!-- SPDX-License-Identifier: CC-BY-NC-SA-4.0 -->
# ORIGIN-2 előkészítés, elvárt release és mezőmegfeleltetés — 2026-12-05

**Státusz: felmérés; a javaslatok tulajdonosi döntése megszületett (2026-12-05, 7. szakasz).** Egyetlen futtatott mérés van (1. szakasz), a többi statikus olvasás. A jegyzék, az újraszámolás és a megfeleltetés **még nincs implementálva** (concept).

| Repó | Commit |
|---|---|
| CIC_Relay `main` | `1573236` (verifier 7: `feature/schema-release-admission` `6deb0c7`, nincs a `main`-en) |
| cic-primitive-forms `main` (#180 benne) | `f128017` |
| cic-schema-registry publikus `main` | `c595080` |
| cic-module-oracle-cloud (a Relay pinje) | `a59e0fc` |

## 1. Mérés: a Forms újraszámol az aláírt registry-sémából

Ideiglenes Go teszt a Forms `f128017` fáján (nincs commitolva), a publikált `providers/oracle-cloud/network/network-space/network-space.v0.1.0-src2026.yaml` **teljes aláírt fájljával** (`sha256:659b0d06bd244e9a564ef5f1ba9aa9da459f944bb35e137b0765739b8977ead7`).

| Lépés | Eredmény |
|---|---|
| `CompileSchema`, grammar pin `cic-primitives-73ae469-6a188078` | sikeres: `cic:network` / `NetworkSpaceOracleCloud` / `v0.1.0`, base `cic:network:NetworkSpace@v0.1.0`; 1 ki nem értékelt contract (a CIDR-minta) |
| `MaterializeKeyed`, dokumentum `cidr_block`, `dns_label`, a Forms fixture access-kulcsaival | objektum két szerzői mezővel, `output_digest` `sha256:b167…3533` |
| `ReceiptKeyedFixture` (release- és engine-mezők helykitöltők) | receipt előáll |

Következmény: a receipt `schema_digest` mezője a séma nyers fájlbájtjainak digestje, tehát **ugyanazokra a bájtokra** mutat, amelyeket a verifier 7 release-ként elfogad. A grammar pin a Forms szerint ideiglenes kompatibilitási profil, a séma `validatedBy` mezője `cic-primitives v0.2.0`-t mond: ez a kettő nem azonos állítás.

## 2. ORIGIN-2: bemenetek és hitelesítésük

D1 szerint a verifier determinisztikusan újraszámol; receipt-aláírás nincs.

| Újraszámolási bemenet | Ki hitelesíti ma |
|---|---|
| szerzői dokumentum (intent) | semmi; a meglévő `CICRELSIGv1` / `artifact:sign` út alkalmas rá, de nincs bekötve |
| séma (teljes fájl) | verifier 7: elfogadott release (nem „elvárt”) |
| access-kulcsok, grammar pin | a hívó |
| capability-térkép | a hívó |
| release-mezők (`primitive_*`, `grammar_*`) | a hívó; a receiptben állítás |
| Forms implementáció identitása | a hívó (`EngineIdentity`) |

Amit a verifiernek újra kell számolnia: objektum-projekció, `output_digest`, `schema_digest`, `input_digest`, receipt-bájtok, element evidence; mind bájtra egyezzen a kötési rekord linkjeivel. Függőség: a Forms Go modul (`gopkg.in/yaml.v3`-on kívül futásidejű függése nincs) bekerül a Relay verifierbe, pinelt commiton.

## 3. Elfogadott release és elvárt release

A receipt `schema_digest` mezője a kapott sémabájtokból számolódik, ezért az újraszámolás **nem** mondja meg, hogy ezt a sémát kellett-e használni. A szerzői dokumentum nem nevez meg sémát (a mezői a séma mezői). Az elvárást tehát annak kell hordoznia, amit a szerző aláír.

**Javaslat (O2-D1):** a meglévő `CICRELSIGv1` / `artifact:sign` aláírás artifactja egy zárt **materializációs bemeneti jegyzék** legyen:

| Mező | Tartalom |
|---|---|
| `authored_document_digest` | a szerzői dokumentum bájtjai |
| `schema_digest`, `schema_name`, `schema_version` | az **elvárt** release teljes fájlja |
| `grammar_pin`, `access_keys`, `capabilities` | a Forms további bemenetei |
| `release` | a receipt `primitive_*` és `grammar_*` mezői |
| `forms` | a Forms implementáció identitása és pinelt commitja |

Ebből két külön claim adódik:

| Claim | Feltétel |
|---|---|
| `schema_release_admission` (változatlan) | az értékelt sémabájtok elfogadott release |
| elvárt séma (a `forms_materialization` része) | értékelt sémabájtok digestje = jegyzék `schema_digest` = újraszámolt receipt `schema_digest` |

Nem új pin és nem új aláírási formátum: az operátor továbbra is a trust bundle-t pineli, az aláírás a meglévő. **Új viszont az aláírt artifact tartalmi formája**, ezért döntés kell.

Elvetett alternatíva: csak a szerzői dokumentum aláírása. Akkor a sémaválasztás a hívóé marad, és a teljes acceptance egy hiteles, de nem a feladathoz tartozó sémával is teljesülne.

## 4. `snake_case` séma és `camelCase` Oracle-mezők

Nem névkonverziós hiba: a kanonikus séma és a szolgáltatói API között megfeleltetés kell.

| Meglévő elem | Mit ad | Kanonikus → szolgáltatói megfeleltetés? |
|---|---|---|
| `cic-object-request-map/1` (`pkg/objreqmap`) | objektum + séma → intent és plan, a **séma** neveivel | nem |
| lefedettségi szabályok (`pkg/observation`, operátor pineli) | megfigyelt mezők, **szolgáltatói** nevekkel | nem |
| realization context (`pkg/realization`) | provider, régió, host, scope | nem; mezőkről nem szól |
| modul `correspondence.go` + `correspondence/vcn.json` | 3 szabály (`bool-from-nonempty`, `bool-invert`, `rename`), állapot → `effective_config`, **szolgáltatói** nevek között; a modul bájtjaiba fordítva | nem |
| registry `ProviderCorrespondence` | gépileg olvasható megfeleltetés (`direct`, `transform`, `derived`, `composition`, …) | igen, de **csak storage-ra**, validátor és fogyasztó nélkül; a #134/thead17 döntés szerint dokumentációs konvenció |
| aláírt `NetworkSpaceOracleCloud` séma `description` | `cidr_block` ↔ `cidrBlocks[0]`, `dns_label` ↔ `dnsLabel`, … | aláírt, de próza |

**A híd itt szakad meg:** `objreqmap` a plan útvonalakat sémanevekkel adja (`$.cidr_block`), a `derivedRequest` a lefedettséget szolgáltatói nevek alatt keresi, és lefedettségi elutasítással áll meg (a kódból olvasva; aláírt hálózati sémával végigfuttatva nem mértem).

A PoC-hoz a `direct` nem elég: a kötelező `cidr_block` a lista **első eleme** (`composition`).

**Javaslat (M-D1):** a hálózati térhez `ProviderCorrespondence` készüljön gépi, zárt részhalmazzal (`direct`, `first-element`; minden más elutasítás), registry release-ként aláírva, hogy a meglévő ORIGIN-3 admisszió fogadja el, és a 3. szakasz jegyzéke nevezze meg a digestjét. A Relay oldalon ez a megfeleltetés új kontraktus-azonosítót kap (`cic-object-request-map/2`), a kötési rekord linkje pedig a megfeleltetés digestjét. Ára: a #134 döntés újranyitása a hálózati objektumra, és registry release.

Ami nem javasolt: aláírt sémák átnevezése, automatikus névkonverzió, a megfeleltetés Go-kódba égetése.

## 5. Döntési pontok (a döntés: 7. szakasz)

| # | Döntés | Javaslat |
|---|---|---|
| O2-D1 | materializációs bemeneti jegyzék mint `artifact:sign` artifact | igen |
| O2-D2 | ki jogosult `artifact:sign` szerepben jegyzéket aláírni a PoC-ban | szintetikus kulcs és bundle; valódi aláíró tulajdonosi HOLD |
| O2-D3 | Forms Go modul függőségként a verifierben, pinelt commiton | igen |
| M-D1 | hálózati `ProviderCorrespondence` aláírt release-ként, zárt gépi részhalmazzal | igen; #134 szűk újranyitása |

## 6. Javasolt sorrend

1. O2-D1 és O2-D3 után: jegyzék-forma és független Python referencia-vektorok; Forms-újraszámolás a verifierben szintetikus sémával (a mai kötési fixture alakja).
2. M-D1 után: megfeleltetés-kontraktus, vektorok, `objreqmap/2`.
3. Együtt: aláírt hálózati séma + jegyzék + megfeleltetés + valódi Engine és Oracle modul a `wp4-acceptance` kapuban.

Az 1. pont a 2. nélkül is haladhat. Időbecslést a 2. pontra nem adok, amíg M-D1 nincs eldöntve.

## 7. Tulajdonosi döntések (2026-12-05)

| # | Döntés | Normatív feltétel |
|---|---|---|
| O2-D1 | **igen** | az `artifact:sign` alatt aláírt materializációs bemeneti jegyzék zárt, verziózott, determinisztikusan értelmezhető szerződés, minden újraszámolási bemenet identitásával; az aláíró jogosultsága kifejezetten kiterjed ilyen artifact jóváhagyására |
| O2-D2 | **igen** | szintetikus aláíró és trust bundle a PoC-ban; valódi aláíró tulajdonosi HOLD |
| O2-D3 | **igen** | a Forms Go modul pinelt függőség a verifierben; az implementáció identitását a **ténylegesen használt** implementációhoz kell kötni, a jegyzék állítása nem elég; független referencia-vektorok is kellenek |
| M-D1 | **igen** | hálózati `ProviderCorrespondence` aláírt release-ként, a #134 döntés **kizárólag erre a hatókörre** újranyitva; műveletek: `direct`, `first-element` |

A megfeleltetésre normatív: nevezze meg a forrás- és célreprezentáció identitását; csak az explicit támogatott műveleteket engedje; hiányzó, többértelmű vagy ütköző megfeleltetésnél utasítson el; a `first-element` üres listára, sorrendre és további elemekre vonatkozó jelentése pontosan definiált; az aláírt mapping digestjét a materializációs jegyzék **és** a kiértékelési kötés is köti. A `cic-object-request-map/2` új szerződésazonosító; a `/1` jelentése változatlan. Általános transzformációs nyelv nem készül.

Végrehajtási keret: az ORIGIN-2 implementációja a mapping munkaszáltól függetlenül indul; kötelező claim csak saját bizonyítéka alapján lehet `ESTABLISHED`, a `full_acceptance` követelményei nem lazíthatók; a végleges acceptance a meglévő `wp4-acceptance` kapuba kerül; a szintetikus és a tényleges bizalmi policyval mért eredmény külön kezelendő. Éles kulccsal történő release-aláírás, élő OCI, Root CA elfogadása, T3 és Replay HOLD.
