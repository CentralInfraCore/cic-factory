# A technológiai PoC baseline-ja, 2026-12-05

A CIC integrált megfigyelési és kiértékelési bizonyítási láncának rögzített állapota: a publikált `general/NetworkSpace`
és `NetworkSpaceOracleCloud` sémán, négy leképezett mezőre, **szintetikus bizalmi környezetben**, stub szolgáltatóval,
valódi Engine-nel és Oracle WASM modullal, a teljes elfogadás (`full_acceptance = ACCEPTED`) önálló, hálózat nélküli
`o1verify`-jal is teljesül.

Döntés (tulajdonos, 2026-12-05): a jelenlegi eredmény reprodukálható baseline-ként rögzítendő a követelmények további
bővítése előtt.

## Tartalom

| Út | Mi |
|---|---|
| `baseline.yaml` | komponensverziók teljes commit-azonosítókkal; binárisok, fixture-ök és csomagok digestjei |
| `packages/full-*.tar.gz` | a négy teljes acceptance bizonyítékcsomag (general és oracle, egyező és eltérő állapot), a `main` CI-futás artifactjából, változtatás nélküli fájlokkal, determinisztikus archívumban (a bennük lévő harmadik forrású fájlok nem a factory dokumentációja) |
| `evidence/` | ugyanannak a CI-futásnak a `provenance.txt`, `test.log`, `verification.txt` és `SHA256SUMS` fájlja; `ci-runs.txt`: a `main` commit összes workflow-futása és checkje; `reproduction-local.txt`: a helyi reprodukció eredménysorai |
| `reproduce.sh` | teljes reprodukció publikus klónokból, majd a tárolt csomagok ellenőrzése |
| `verify_packages.py` | a tárolt csomagok ellenőrzése a baseline commit csomagellenőrzőjének függvényeivel |
| `SHA256SUMS` | e könyvtár fájljainak digestjei |

A CI-artifact 2027-03-05-én lejár; a négy csomag és az evidencia itt marad meg. A binárisok nincsenek tárolva: forrásból
épülnek, a digestjük a `baseline.yaml`-ban van. A CI-artifact `SHA256SUMS` fájlja (`evidence/ci-SHA256SUMS`) a CI-futás
összes fájljára vonatkozik, nem csak az itt tároltakra.

## Reprodukció

Kell: `git`, `docker`, `python3` (3.11+), hálózat a klónozáshoz és a Go modulokhoz. Titok, kulcs, felhő-hozzáférés nem kell.

```sh
# teljes újrafuttatás + a tárolt csomagok ellenőrzése
./reproduce.sh /tmp/cic-baseline
```

A script: ellenőrzi e könyvtár digestjeit; klónozza a három szükséges repót a rögzített commitokon; kétszer felépíti és
összehasonlítja az Engine-t, a binding és a reference modult és az `o1verify`-t; lefuttatja a teljes vertikális szeletet
(`scripts/engine_vertical_slice.sh`); megköveteli, hogy az `o1verify`, a binding és a reference modul bájtra a baseline-é
legyen; végül a tárolt négy csomagot a frissen épített verifierrel, hálózat nélküli konténerben ellenőrzi, mindegyiken a
két elutasítandó változtatással (módosított grammar-fájl; a publikált primitive rekord a szintetikus trust alatt).

Az újrafuttatás **új** futásokat ír alá új, eldobható futási kulcsokkal: a verdiktek és a claimek reprodukálhatók, a
csomagok bájtjai nem. A tárolt csomagok az eredeti evidencia.

2026-12-05-én a script friss publikus klónokból lefutott (`evidence/reproduction-local.txt`): a helyben épített
`o1verify`, binding és reference modul bájtra azonos a CI-futáséval, a négy tárolt csomag elfogadott. Ez a fejlesztői gépen
történt, **nem külső fél reprodukciója**.

## Időkorlát

A verifier az ellenőrző gép idejét használja. A csomagok szintetikus aláíróinak jogosultsága `2027-01-01T00:00:00Z`-ig
tart; utána a release-admissziós claimek nem igazolhatók, és sem a tárolt csomagok ellenőrzése, sem az újrafuttatás nem
ad `ACCEPTED` eredményt a vektorok és a policy megújítása nélkül.

## Mit igazol

| Eset (mindkét sémán) | Engine verdikt | `full_acceptance` |
|---|---|---|
| egyező állapot | `CONFORMANT` | `ACCEPTED` |
| többlet CIDR blokk | `DRIFT` | `ACCEPTED` |
| hiányzó vagy eltérő bemenet, pin, trust, grammar, evidencia | esetfüggő | `NOT_ACCEPTED` vagy `NOT_EVALUATED` |

A tárolt négy csomag az első két sor; a negatív eseteket a tesztek futtatják (`cmd/relay/e2e_acceptance_test.go`,
`evidence/test.log`). A 12 kötelező claim mindegyikét legalább egy negatív eset kinyitja. A `full_acceptance = ACCEPTED` a
bizonyítás teljességét jelenti, nem a megfelelőséget.

## Állítási határ

- **Minden aláírás szintetikus.** A publikált sémák tartalma és a `primitives/@v0.2.1` rekord tagjai publikált bájtok; a
  valódi PKI szerinti release-admisszió nincs igazolva, a publikált rekordok a szintetikus trust alatt elutasítottak.
- **A szolgáltató stub.** Élő OCI-olvasás, hitelesítés, hálózat nincs.
- **Négy mező:** `cidr_block`, `secondary_cidr_blocks`, `dns_label`, `tags` (`freeformTags`, üres `definedTags` mellett). A
  megfeleltetés kézzel írt, nem publikált release; az Oracle-é a general mása a forrás `kind` cseréjével.
- A grammar pin fájllistája a Forms Go modulon kívül van: a linkelt verzióhoz a commit-azonosító köti.
- A baseline a pinelt komponenseket méri; egyik komponens általános helyességét sem igazolja.
- Nem kötelező, nem igazolt claimek: `workflow_input_client_bytes`, `composition_source_tokens`,
  `observation_effective_config`, `observation_response_headers`, `observation_time`, `provider_attestation`,
  `independent_time_evidence`. A verifier saját identitása önbevallás.
- Külső fél még nem reprodukálta.

## Nyitott követelmények

| Tétel | Állapot |
|---|---|
| külső fél általi reprodukció | következik |
| a Forms grammar pin erősebb kötése (a Forms exportálja a pint) | külön fejlesztési tétel, a baseline hatókörét nem változtatja |
| valódi PKI: Root CA elfogadás, release- és ellenjegyző aláírás, aláírt megfeleltetés-release | HOLD |
| élő OCI | HOLD |
| T3 (független időbizonyíték) | HOLD |
| Replay | HOLD |
| Git IaC → OCI objektum teljes életciklus | következő etap |

## Licencek

A csomagok publikált anyagok bájtjait hordozzák (a hálózati sémák, a grammar-fájlok, a `primitives` release rekord):
CC BY-NC-SA 4.0, © Sinkó Gábor Zoltán / OpenIntentSign / CentralInfraCore. Fájlonkénti forrás és digest: a CIC_Relay
`pkg/grammarrelease/testdata/cic-primitives-73ae469/README.md` és `pkg/boundrecord/testdata/network-space/README.md`. A két
script AGPL-3.0-or-later (fejlécük szerint).
