# Technológiai mérföldkő: teljes elfogadás a publikált hálózati sémákon

**Dátum:** 2026. december 5.
**Státusz:** integrációs méréssel igazolt, **szintetikus bizalmi környezetben**.
**Géppel olvasható rekord:** [`2026-12-05-full-acceptance.yaml`](2026-12-05-full-acceptance.yaml). A rekord **nincs aláírva**: az aláírása külön tulajdonosi
jóváhagyás után történhet. A commit Vault-aláírása a commitot hitelesíti, nem a mérföldkő-rekordot.

## 1. Technológiai állítás

2026. december 5-én a CentralInfraCore első alkalommal teljesítette a publikált infrastruktúra-sémákra épülő, integrált
megfigyelési és szemantikai kiértékelési bizonyítási lánc valamennyi kötelező elfogadási feltételét a meghatározott mérési
hatókörben. A futás eredményét önálló, hálózati hozzáférés nélkül működő verifier is elfogadta.

## 2. Igazolt képességek (a 12 kötelező claim, a mérési hatókörben)

- a deklarált szándék hitelesített eredete;
- a felhasznált séma release-identitása (szintetikus trust alatt);
- a grammar-fájlok tartalmi azonossága;
- az objektum determinisztikus materializációja;
- a teljes kanonikus workflow-bemenet hitelesített eredete;
- a szolgáltatói megfeleltetés identitása;
- a megfigyelt állapot és a kiértékelési bemenet közötti kapcsolat;
- a ténylegesen végrehajtott evaluator és a kiértékelés kötése;
- a bizonyítéklánc integritása és az előírt szemantikai összefüggések ellenőrzése;
- a teljes futási bizonyíték önálló, offline elfogadása.

## 3. Mérési eredmények

| Séma | Kiértékelés | `full_acceptance` |
|---|---|---|
| `NetworkSpace` | `CONFORMANT` | `ACCEPTED` |
| `NetworkSpace` | `DRIFT` | `ACCEPTED` |
| `NetworkSpaceOracleCloud` | `CONFORMANT` | `ACCEPTED` |
| `NetworkSpaceOracleCloud` | `DRIFT` | `ACCEPTED` |

Minden kötelező bizonyítási állításhoz tartozik legalább egy negatív teszteset, amely annak nem igazolt állapotát és a
teljes elfogadás megtagadását eredményezi.

## 4. A mérföldkő jelentősége

A rendszer elkülöníti az infrastruktúra megfelelőségét a megfelelőségről tett állítás bizonyíthatóságától: egy eltérő
infrastruktúra-állapot ugyanolyan hitelesen igazolható, mint egy megfelelő.

A végső integrációs lépés (`CIC_Relay` #299) nem módosított produkciós Go kódot és CI workflow-t; tesztek, fixture-ök, a
csomagellenőrző script és dokumentáció változott.

## 5. Az állítás határai

A mérés szintetikus bizalmi környezetben történt; publikált séma- és grammar-tartalmakat használ; valódi Oracle WASM
modullal és Primitive Engine-nel fut; szimulált OCI-válaszokat dolgoz fel; négy leképezett konfigurációs mezőre
vonatkozik.

Nem igazolja az élő OCI működést, a valódi PKI szerinti release-admissziót, a teljes Oracle-séma lefedettségét, az aktív
infrastruktúra-módosítást vagy a production readiness állapotát. Külső fél még nem reprodukálta.

A Forms grammar-pin és a linkelt modul tartalma közötti erősebb kötés további fejlesztési feladat.

## 6. Elsődleges bizonyítékok

| Mi | Hivatkozás |
|---|---|
| repository, pull request | `CentralInfraCore/CIC_Relay` #299 |
| ellenőrzött head | `addd0d4eaca32cc9600da6518681002d788a5705` |
| integrált main | `c823610fde198107c350ee094e94859bb29671c7` |
| `wp4-acceptance` futás a main-en | `47512320321` |
| verifier | `o1verify` 10 |
| integrációs tesztek | `cmd/relay/e2e_acceptance_test.go` |
| offline ellenőrzés | `scripts/wp4_verify_packages.py` |
| mérési dokumentáció | `docs/hu/concept/teljes_acceptance_meres.md` (a Relayben) |
| baseline: csomagok, digestek, reprodukció | [`../poc-baseline-2026-12-05/`](../poc-baseline-2026-12-05/README.md), factory #114, merge `b5617c054f6da456aedfc67cd0c39fdd96b1772d` |
| a baseline digest-listája | `SHA256SUMS`, sha256 `e7b3e07d8823232fcac1fcf7ac60260200a8e7a6bad6fb99b499e8c931e49ecf` |

## 7. A baseline történeti referencia

Döntés (tulajdonos, 2026-12-05): a baseline később **nem írható felül, nem írható újra alá és nem változtatható meg
visszamenőlegesen**. Új mérés új mérési esemény, saját könyvtárban. Ezt ma csak a döntés és a digestek rögzítik; gépi
kapu nem tiltja a könyvtár módosítását.

## 8. Következtetés

A CentralInfraCore integrált megfigyelési és kiértékelési technológiai PoC-ja a meghatározott szintetikus mérési
környezetben sikeresen teljesült. Ez a mérföldkő az eredeti PoC további, élő környezetben végzendő elfogadási méréseinek
rögzített technológiai alapja.
