<!-- SPDX-License-Identifier: CC-BY-NC-SA-4.0 -->
# IC-D3: számpontosság a lépéskimeneten — mérés és célzott javaslat (2026-12-04)

A mérés: **mért** (`CIC_Relay` `main` = `a4f4225`). A javaslat: **concept**, kód nem készült, a döntés a tulajdonosé.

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

## 2. Meglévő numerikus szerződés

| Hol | Szabály |
|---|---|
| `cic-poc-numeric/1` (`cic-primitive-engine`, `docs/ELEMENT-IDENTITY.md`, `docs/EVAL-CLI.md`) | az **eredeti tokenen**, átalakítás előtt: egész a maga egyetlen írásmódjában, ±(2^53−1) között; minden más (`1.0`, `1e2`, nagyobb egész, tizedes) elutasítás |
| CI Merkle DAG profil (`CIC_Relay` `docs/hu/CI-MERKLE-DAG-CONTRACT.md` 3.) | ugyanez a számkör, lebegőpontos érték nincs |

## 3. Javaslat: a meglévő profil mint belépési feltétel az összeállításhoz

| # | Szabály |
|---|---|
| N-1 | Ha egy lépés kimenetét összetett bemenet hivatkozza, a host a modul **nyers** válaszának minden számtokenjét a `cic-poc-numeric/1` szerint ellenőrzi dekódolás előtt. Sértés: az összeállítás nem indul (IC-5), nevesített hibakóddal |
| N-2 | A `caller` tag forrásául szolgáló eredeti inputra ugyanez: a tokenellenőrzés ott történik, ahol a nyers kérés még megvan. Dekódolt `map` felől az írásmód már nem ellenőrizhető; ha a belépési pont nem ad nyers bájtot, a `caller` tag számot nem tartalmazhat |
| N-3 | A verifier a megőrzött (már kanonikus) bájtokon ugyanazt a profilt követeli. Ez **nem** bizonyítja az eredeti tokent: az N-1/N-2 betartása a host állítása |
| N-4 | Összetett bemenet nélküli lépések viselkedése és a meglévő digestek nem változnak |

Nem javaslom a literálok megőrzését (`json.Number` a kanonizálóban): ez új kanonikus számalakot adna (`1.0` és `1` két digest), ami új numerikus profil volna.

## 4. Ami nyitva marad

- Az összeállításon kívüli lépések ma is csendben veszíthetnek pontosságot, és két eltérő modulválasz azonos digestet adhat. Ennek lezárása (általános elutasítás) meglévő futásokat érinthet: külön döntés és külön felmérés.
- Hogy a valódi Oracle `observe` válasza tartalmaz-e a profilon kívüli számot (például tizedest az `effective_config`-ban), valódi vagy hiteles mintaválaszon kell mérni. Ha igen, az N-1 azt a megfigyelést elutasítja.
- A bemeneti oldal mérése valódi kérésen.

## 5. Döntendő

| # | Kérdés | Javaslat |
|---|---|---|
| N-D1 | N-1–N-4 az összeállítás implementációjának feltétele? | igen |
| N-D2 | az összeállításon kívüli veszteség kezelése most? | nem; külön tétel, felméréssel |
