# A baseline külső reprodukciója (2026 december)

**Státusz: előkészítés.** Reprodukáló fél még nincs megnevezve, megkeresés nem ment ki. Döntés (tulajdonos, 2026-12-05):
a külső reprodukciót 2026 decemberében kell megszervezni.

## Mit kap a reprodukáló

Csak publikus anyagot: ezt a leírást és a `cic-factory` repót. Titok, kulcs, felhő-hozzáférés, a fejlesztő gépe nem kell.

```sh
git clone https://github.com/CentralInfraCore/cic-factory && cd cic-factory
git checkout b5617c054f6da456aedfc67cd0c39fdd96b1772d
sha256sum docs/poc-baseline-2026-12-05/SHA256SUMS   # e7b3e07d8823232fcac1fcf7ac60260200a8e7a6bad6fb99b499e8c931e49ecf
docs/poc-baseline-2026-12-05/reproduce.sh /tmp/cic-baseline 2>&1 | tee reproduction.log
```

Kell: Linux x86-64, `git`, `docker`, `python3` 3.11+, hálózat. Más architektúrán a bináris-azonosság nincs mérve.

## Mit küldjön vissza

- a teljes `reproduction.log` és a kilépési kód;
- a gép architektúrája, operációs rendszere, docker- és python-verziója;
- a dátum, és hogy a saját nevében mit állít;
- **minden eltérés és kifogás** is: a cél az eredmény megkérdőjelezhetősége, nem a megerősítése.

Hasznos kérdések a reprodukálónak: mit bizonyít szerinte a mérés és mit nem; talált-e olyan bemenetet, amelyet a verifier
elfogad, pedig nem kellene.

## Mitől „külső"

Más személy, a saját gépén, a fejlesztő közreműködése nélkül. A fejlesztő gépén vagy a projekt CI-jában futtatott
reprodukció nem számít annak.

## Határidő

A baseline `2027-01-01`-ig ellenőrizhető; javasolt, hogy az eredmény **2026-12-20-ig** meglegyen.

## Tulajdonosi teendő

1. A reprodukáló fél megnevezése (javaslat: legalább egy fő, 2026-12-12-ig).
2. A megkeresés elküldése.
3. A visszaküldött anyag rögzítésének jóváhagyása (új fájl, a baseline módosítása nélkül).
