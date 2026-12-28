<!-- SPDX-License-Identifier: CC-BY-NC-SA-4.0 -->
# IC-D3: számpontosság a lépéskimeneten — mérés és célzott javaslat (2026-12-04)

A mérés: **mért** (`CIC_Relay` `main` = `a4f4225`). Az N-D1 és N-D2 a tulajdonos által eldöntve (2026-12-04, 5. szakasz); az implementáció **még nem készült el**.

## 1. Mérés

Valódi `Setx` futás (`cabinet`), a WASM host a tesztben helyettesítve: a modul a megadott literált adja vissza `{"n":…}` alakban. A kiírt érték a lépéskimenet kanonikus alakja, amelyen az `output_digest` áll. A próbateszt ideiglenes volt, nincs a repóban.

| A modul válasza | Kanonikus kimenet | Veszteség |
|---|---|---|
| `9007199254740991` | `9007199254740991` | nincs |
| `9007199254740992` | `9007199254740992` | nincs |
| `9007199254740993` | `9007199254740992` | **igen** |
| `12345678901234567890` | `12345678901234567000` | **igen** |
| `0.1000000000000000055511151231257827` | `0.1` | **igen** |
| `1.0` | `1` | az írásmód vész el |
| `-0` | `-0` | nincs |

A `…992` és a `…993` válasz **azonos `output_digest`-et** ad. Az információ a digestelés előtt vész el (`core/cabinet/service.go`, `json.Unmarshal` `interface{}`-be), ezért a helyes digest nem igazolja az adatmegőrzést.

A bemeneti oldalon a vizsgált HTTP-kezelők ugyanígy dekódolnak (`cmd/relay/pipeline_handler.go` és társai). Ez **kódolvasás**, kérésen át nem mértem.

Nem érinti: az ORIGIN-1 megőrzött nyers szolgáltatói válaszát, amely bájtra marad.

## 1/b. Az Oracle-modul válasza és a profil (`cic-module-oracle-cloud` `a59e0fc`)

| Vizsgálat | Eredmény |
|---|---|
| a modul tesztmintái (25 szolgáltatói válasz- és megfigyelésfájl) | **0 számtoken**; ezek szerkesztett minták (`…example` azonosítók), nem rögzített valódi válaszok |
| `schemas/core/vcn.json`, `subnet.json` | deklarált numerikus mező nincs |
| nyitott objektumok (`definedTags`, `securityAttributes`; `instance`: `shapeConfig`, `sourceDetails`, `launchOptions` és mások) | a séma nem zárja ki a számot |
| `Observe` (`module/provider.go`) | a `state` a szolgáltató válasza `json.RawMessage` tagokként, az `effective_config` ennek vetülete: a számtoken a modul kimenetéig változatlanul jut el (**kódolvasás**) |

**Következtetés:** a VCN és subnet megfigyelésre a rendelkezésre álló anyag nem mutat ütközést a profillal, de ezt valódi válasz nem igazolja. Az `instance` kindra nem állítok kompatibilitást; ismereteim szerint a `shapeConfig` tört számokat hordozhat, ezt itt nem ellenőriztem. A méréshez valódi, hitelesen rögzített válasz kell: élő olvasás a tulajdonos hozzáférésével, a megőrzött nyers válasz számtokenjeinek vizsgálatával.

## 2. Meglévő numerikus szerződés

| Hol | Szabály |
|---|---|
| `cic-poc-numeric/1` (`cic-primitive-engine`, `docs/ELEMENT-IDENTITY.md`, `docs/EVAL-CLI.md`) | az **eredeti tokenen**, átalakítás előtt: egész a maga egyetlen írásmódjában, ±(2^53−1) között; minden más (`1.0`, `1e2`, nagyobb egész, tizedes) elutasítás |
| CI Merkle DAG profil (`CIC_Relay` `docs/hu/CI-MERKLE-DAG-CONTRACT.md` 3.) | ugyanez a számkör, lebegőpontos érték nincs |

## 3. Javaslat: a meglévő profil mint belépési feltétel az összeállításhoz

| # | Szabály |
|---|---|
| N-1 | Az összeállításhoz és onnan a kiértékelésig vezető **teljes releváns adatúton** a host minden **nyers** számtokent a `cic-poc-numeric/1` szerint ellenőriz dekódolás előtt: a hivatkozott lépés kimenetén, minden korábbi lépés kimenetén, amelyből az a futásban származik, az eredeti inputon, és a kötő lépés kimenetén. Sértés: a lépés vagy az összeállítás nem halad tovább (IC-5), nevesített hibakóddal |
| N-2 | A `caller` tag forrásául szolgáló eredeti inputra ugyanez: a tokenellenőrzés ott történik, ahol a nyers kérés még megvan. Dekódolt `map` felől az írásmód már nem ellenőrizhető; ha a belépési pont nem ad nyers bájtot, a `caller` tag számot nem tartalmazhat |
| N-3 | A verifier a megőrzött (már kanonikus) bájtokon ugyanazt a profilt követeli. Ez **külön állítás** az eredeti tokenek ellenőrzésétől: az utóbbit a verifier nem mondja ki, ha nincs hozzá nyers forrásbájt. Nyers bizonyíték nélkül az N-1/N-2 betartása a hostba vetett bizalom része |
| N-4 | Összetett bemenet nélküli lépések viselkedése és a meglévő digestek nem változnak. Az érintett adatútjukra erősebb bizonyítási állítás nem tehető |

Nem javaslom a literálok megőrzését (`json.Number` a kanonizálóban): ez új kanonikus számalakot adna (`1.0` és `1` két digest), ami új numerikus profil volna.

## 4. Ami nyitva marad

- Az összeállításon kívüli lépések ma is csendben veszíthetnek pontosságot, és két eltérő modulválasz azonos digestet adhat. Ennek lezárása (általános elutasítás) meglévő futásokat érinthet: külön döntés és külön felmérés.
- A valódi Oracle-válasz kompatibilitása **nincs lezárva** (1/b. szakasz): valódi szolgáltatói válaszon nem mértem.
- A bemeneti oldal mérése valódi kérésen.

## 5. Tulajdonosi döntések (2026-12-04)

Átírt, a munkamenetben kapott nyilatkozat; nincs aláírva.

> N-D1: GO a meglévő cic-poc-numeric/1 profil alkalmazására az eredeti tokeneken.
>
> A teljes, összeállításhoz vezető releváns adatúton meg kell akadályozni a korábbi információvesztést.
>
> A kanonizált bájtok ellenőrzése és az eredeti tokenek ellenőrzése külön állítás. A verifier ne állítsa az utóbbit, ha nincs hozzá nyers bizonyítéka.
>
> Mérd meg a valódi Oracle-válasz kompatibilitását is.
>
> N-D2: az általános numerikus feldolgozás javítása külön munkacsomag, dokumentált nyitott leletként. A meglévő workflow-k és digestek általános megváltoztatása most nem cél.

Új numerikus profil nem készül.

## 6. Nyitott lelet (N-D2, külön munkacsomag)

**NUM-OPEN-1:** az összeállítást nem használó lépésadatúton a számok dekódolása veszteséges (`float64`), két eltérő modulválasz azonos `output_digest`-et adhat. Állapot: nyitott, mért az 1. szakasz szerint; a bemeneti oldal kéréssel még nem mért.
