# Javaslat: a 2026-12-05-i baseline bevonása a T3 időbizonyításba

**Státusz: javaslat.** Semmit nem hajt végre, a meglévő T3 manifestet és szerződést (`cic-primitives`,
`CIC-T3-MANIFEST/1`, 92 rekord) nem módosítja. Döntés a tulajdonosé.

## Javaslat

Külön, második tétel: ugyanazon a végrehajtási alkalmon, ugyanazokkal a TSA-kkal **a baseline `SHA256SUMS` fájljának
sha256-ja** kapjon saját időbélyeget:

```
e7b3e07d8823232fcac1fcf7ac60260200a8e7a6bad6fb99b499e8c931e49ecf
```

Ez az egy digest a baseline mind a 14 további fájlját köti (a `SHA256SUMS` önmagát nem sorolja fel): a négy csomag
archívumát, az evidenciát, a `baseline.yaml`-t és a reprodukciós scripteket.

## Miért nem a 92 rekordos manifest bővítése

| Szempont | Bővítés | Külön tétel |
|---|---|---|
| elfogadott szerződés és hatókör | új tulajdonosi döntés kell, újraépítés és újraellenőrzés | változatlan |
| a 92 rekord határideje | a bővítés kockáztatja | független tőle: ha a baseline tétel csúszik, a 92 nem |
| a manifest jelentése | nyitott release-rekordok és egy mérés keveredne | külön állítás |

## Mit bizonyítana, és mit nem

- **Bizonyítaná:** ezek a bájtok a bélyeg időpontjában már léteztek.
- **Nem bizonyítaná:** hogy a mérés december 5-én futott; hogy az aláírások hitelesek vagy jogosultak; a `baseline.yaml`-ban
  csak azonosítóval szereplő források tartalmát (a git commit-azonosítók SHA-1 erősségűek); a commit-aláírásokat.
- **Nem hosszabbítaná meg az ellenőrizhetőséget:** a verifier az ellenőrző gép idejét használja, a szintetikus aláírók
  jogosultsága `2027-01-01`-ig tart. Egy időbélyeg ettől nem változtat; ahhoz „as of" ellenőrzés kellene, ami HOLD.

## Feltételek

Ugyanazok, mint az első időbélyegé, és a T3 rekord szerint (`cic-primitives` devel, 2026-12-04) még **nem teljesülnek**:
a végrehajtó megnevezése, a visszaellenőrzött helyi és offline mentés, legalább egy TSA felhasználási jogosultsága,
valamint a külön tulajdonosi GO-rekord. A baseline tételhez a GO-nak a fenti digestet külön meg kell neveznie. A célnap
2026-12-08, a belső végső határidő 2026-12-15.

Megőrzés: a baseline könyvtár és a tokenek kerüljenek a 92 rekord csomagjával azonos példányokba (a végállapot három
példány); ma a baseline egyetlen helyen, a GitHub repóban és annak helyi klónjaiban van.

## Döntési pontok

1. Bekerüljön-e a baseline digest külön tételként?
2. Ha igen: az első bélyegzési alkalommal, vagy a 92 rekord után (de legkésőbb 2026-12-15)?
