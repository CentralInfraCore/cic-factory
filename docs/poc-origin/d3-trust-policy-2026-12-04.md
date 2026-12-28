<!-- SPDX-License-Identifier: CC-BY-NC-SA-4.0 -->
# D3: bizalmi policy és T3 ütemezés — tulajdonosi döntések, 2026-12-04

A [döntési lap](d3-trust-decision-sheet-2026-12-04.md) alapján. Ami itt „jóváhagyásra vár” vagy „tulajdonosi döntés”, az nincs eldöntve.

## Bizalmi policy

| # | Döntés |
|---|---|
| T1 | a Root CA horgony **külsőleg pinelt**; a release-ben hordozott root nem horgony. A jelenlegi CIC Root CA a meglévő release-ek ellenőrzésének **jelölt** horgonya; a konkrét ujjlenyomat tulajdonosi jóváhagyásra vár (lent) |
| T2 | release-aláírás és ellenjegyzés **mindkettő kötelező**, külön jogosított identitással és külön kulccsal. A kulcs birtoklása nem jogosultság. Ha a két kulcsot ugyanaz a személy vagy környezet kezeli, ez szerepköri elválasztás, nem kétszemélyes jóváhagyás |
| T3 | a végállapot változatlan: két független TSA, két tárolási hely. A **D3-2(b) irány elfogadva**: az első bélyeg ne függjön minden végleges tárolási előfeltételtől |
| T4 | új release-eknél hitelesített időállítás, szükség szerint külső időbélyeg |
| T5 | hitelesített policy-beli visszavonás, időbeli hatállyal; a jogosultság megszüntetése és a kulcskompromittálódás külön eset, az utóbbi a korábbi aláírások elfogadhatóságát is kérdésessé teszi |
| T6 | rollover átfedő érvényességgel; a történeti horgonyok megmaradnak, az új nem írja felül a régit |
| T7 | történeti release ellenőrzése időbizonyíték és történeti trust policy alapján |
| T8 | a policy a tulajdonosé; a verifier a `cic-primitives`-ben |

Horgonyállapotok: `current` (a jelenlegi elfogadási policy szerint használható), `historical` (történeti ellenőrzéshez), `withdrawn` (a visszavonási policy szerint elutasítandó).

Aktuális és történeti ellenőrzés külön szemantika. Friss infrastruktúra-megfigyelésnek a független időbizonyíték **nem** általános előfeltétele; történeti release-admissziónál a szükséges időbizonyíték hiánya **elutasítás**. Az időbélyeg azt mutatja, hogy a kötött adat legkésőbb akkor létezett; nem a keletkezés idejét és nem az aláíró jogosultságát.

**Tulajdonosi döntés marad:** a konkrét aláíró kulcsok, fiókok, a végrehajtó identitása.

ORIGIN-3: a technikai előkészítés konfigurálható, **szintetikus** trust policyval indulhat. Valódi release sikeres admissziója csak az elfogadott tényleges policy alapján állítható.

## A jelölt horgony — jóváhagyásra

| | |
|---|---|
| Subject = Issuer | `C=HU, O=CentralInfraCore, CN=CIC Root CA` |
| SHA-256 (DER) | `7a873abb99d720d97796b4a98230c43a31993b7e67e3302bb57fae9c4f5fd1a3` |
| Érvényesség | 2026-03-19 12:59:30 → 2026-12-31 23:59:59 UTC |
| Hol egyezik | a tulajdonos CA-könyvtárának `rootCA2026.pem` példánya; a `CIC_Relay` beágyazott példánya; mind a 90 registry rekord által hordozott önaláírt tanúsítvány |

Az egyezés konzisztenciát mutat, nem helyettesíti a tulajdonos jóváhagyását. Ugyanilyen vagy hasonló néven **más** önaláírt tanúsítványok is léteznek a gépen, ezeket nem szabad horgonynak venni:

| SHA-256 eleje | Mi | Vége |
|---|---|---|
| `cdbbbdf1a50e6d59` | `CIC Root CA`, 2025-ös | 2026-08-06 (lejárt) |
| `e449339e4bfc08b5` | `CIC Root CA`, 2026-01-05-i kiadás | 2026-12-31 |
| `cff05280d02a6410` | `Emergency Root CA` | 2035-07-27 |

## T3 ütemezés

Javasolt első bélyegzési célnap **2026-12-08**, belső végső határidő **2026-12-15**. A javaslat nem igazolt szolgáltatói rendelkezésre állás. A lánc vége: 2026-12-31 13:22:39 UTC (Source CA), 13:22:46 (Developer CA).

A végrehajtás előtt szükséges:

| Feltétel | Állapot |
|---|---|
| a manifest jóváhagyása | **jelölt elkészült** (lent) |
| a TSA felhasználási jogosultsága | nyitott |
| a végrehajtó megnevezése | nyitott, tulajdonos |
| visszaellenőrizhető helyi és offline mentés | nyitott |

A végállapot feltételei (két TSA, két tárolási hely, utód, megújítás) változatlanul nyitottak. A CA rollover és a T3 párhuzamos P0 munkaszál. Az ág befogadása: `cic-primitives` #59 (draft); az a mai döntéseket nem rögzíti.

### Manifest-jelölt (2026-12-04)

| | |
|---|---|
| Rekordok | 92 (90 `cic-schema-registry`, 2 `cic-yang`), mind git-objektumokkal visszaellenőrizve |
| Méret | 28 347 bájt |
| SHA-256 | `f0b5db88d0a59b5f0f8752815b81015e5e0933426e523954b47336c400101b2b` |
| Klón-fejek | registry `95601228a471`, primitives `411ce8070445`, Relay `adcfd7403c75`, base-repo `71db9d354857`, cic-yang `b5e58d544285` |
| A 11-23-i próbamanifesthez képest | ugyanaz a 92 azonosító és ugyanazok a rekordbájtok; csak a registry commitja más |
| Eszköz | a `cic-primitives` `docs/t3-expiry-risk-assessment` ága (`6761d78`) |

A szerződés szerint az időbélyegzendő manifest a **végrehajtáskor**, az akkori commitokból épül; a jóváhagyás tárgya a hatókör és az alak, a végleges digestet a végrehajtás rögzíti. A jelölt fájljai a tulajdonos gépén, `evidence/t3/manifest-candidate-2026-12-04/`.

## Egyéb mai döntések

- Oracle #58: a `create` és `poll` kiesése a megfigyelési PoC hatókörében elfogadott; nem általános production release-engedély.
- ORIGIN-1: a szintetikus elfogadási hatókör elfogadott; valódi OCI-válasz megőrzése előtt operátori hozzáférés-védelem, titkosított tárolás és megőrzési rend szükséges.
- Replay HOLD, WP4 lezárva.
