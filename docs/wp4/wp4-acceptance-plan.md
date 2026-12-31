# WP-4i — Acceptance terv

Pinek: lásd `wp4-capability-matrix.md`. Alapelv: az integrációs acceptance **tényleges Forms-kimenetet** használ; kézzel írt
Engine-fixture nem bizonyítja a Forms-anyagosítást. Minden negatív esetnél mérni kell, hogy a kapu tud-e bukni (hatástalan
vagy üres eset nem számít bizonyítéknak).

## Rétegek

| Réteg | Mit bizonyít | Bemenet | Hol fut |
|---|---|---|---|
| L1 Forms Go/Rust paritás | a két Forms-implementáció azonos eredményt ad a közös normatív vektorokon | `testdata/p5/*.json` bővítése | Forms CI |
| L2 Forms→Engine valódi kimenet | a Forms tényleges kimenete az Engine-en átmegy / elutasítódik, ahogy a szerződés mondja | a két valódi séma + dokumentumok → Forms kimenet → Engine Protocol 2 kérés | cross-repo kapu |
| L3 Relay-fogyasztói határ | a Relay a valódi Engine-választ csak kötéssel fogadja el | #240 (`engine-cross-repo-v2`) | Relay CI, **már megvan** |

L3 a WP-3d-ben elkészült (13 binding-eset, 16/16 helyi PASS, CI zöld az Engine-kapukon). L1 és L2 a WP-4 implementációs része.

## Pozitív esetek (a két valódi séma, general és oracle-cloud változat egyaránt)

| Id | Eset | Elvárt |
|---|---|---|
| P1 | network-space: csak `cidr_block` | anyagosul (authored-absent döntéstől függ, lásd N-O1) |
| P2 | network-space: `tags` két elemmel, két sorrendben | azonos kimenet és digest (sorrend-invariancia) |
| P3 | network-space: `secondary_cidr_blocks` két `cidr` kulccsal | azonos, elem-identitással |
| P4 | subnet: `public_access` nem írt | `schema_default` provenance, érték `false` |
| P5 | subnet: `public_access: false` írt | `authored` provenance; **ugyanaz az érték, más eredet → eltérő kimenet** |
| P6 | integer határ: `±(2^53−1)` mező | elfogadva |
| P7 | összetett (több mezős) kulcs, escape-elt komponens | cic-elemid/1 vektor szerinti identitás |

## Negatív esetek

| Id | Eset | Elvárt |
|---|---|---|
| N1 | duplikált elemidentitás (`tags` két azonos `key`-jel) | elutasítás, kód a vektor szerint |
| N2 | hiányzó vagy hibás kulcs (`tags` elem `key` nélkül; egész kulcs helyén string) | elutasítás (`PATH_KEY_TYPE` osztály) |
| N3 | `±2^53` egész, `1.5`, `1e3`, `0x10` | elutasítás (profil / parse) |
| N4 | ismétlődő komponensnév egy szelektorban | `PATH_DUPLICATE_COMPONENT` (Go **és** Rust) |
| N5 | kivett elem a materializált kimenetből | az `expected_keys` ellenőrzés elutasít, nem hamis teljesség |
| N6 | kivett felső szintű mező a kimenetből | elutasítás (`try_new` pontos halmaz) |
| N7 | ellenőrizetlen capability map | admission REFUSE |
| N8 | hitelesített `not_implemented` vs ellenőrizetlen | két külön állapot, két külön kimenet |
| N9 | set a state-oldalon intent-ként | `set` elutasítás marad (decision H) |
| N10 | ordered list, nested collection, felső szintű composite | fail-closed marad |

## Kapu-érvényesség (a kapu tud-e bukni)

Minden N-esetnél egy kontroll-mutáció: az ellenőrzést kiiktató változat mellett az esetnek **zöldnek** kell lennie (vagyis a
teszt a kiiktatott ellenőrzést észre kell vegye). A hatástalan mutációt kizáró guard (az interceptor kimenete eltér az eredetitől)
a #240 mintájára minden L2-esetre kötelező.

## Nyitott, tulajdonosi döntéstől függő esetek

- **N-O1** (authored-absent): P1 és a tipikus dokumentumok anyagosíthatósága a 4e-döntéstől függ.
- **N-O2** (provenance neve): `schema_default` vs `default-injected`.

## A WP-6 gazdag Wire V2 evidence-szerződéstől függő feltételek

Nem függ a WP-6-tól: L1, P1–P7 szemantikája, N1–N6, N9, N10 (Forms/Engine-határ). Függ a WP-6-tól: bármi, ami az evidence-et
magát köti (az anyagosítás `output_digest`-jének hordozása a Wire V2 evidence-ben; a capability-admission bizonyítéka N7/N8-nál;
a provenance-nak az evidence-ben való megjelenése). Ezek a feltételek a WP-6 szerződésének elfogadása előtt nem zárhatók le.
