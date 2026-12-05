# A baseline külső reprodukciója (2026 december)

**Státusz: előkészítés.** Reprodukáló fél még nincs megnevezve, megkeresés nem ment ki. Döntés (tulajdonos, 2026-12-05):
a külső reprodukciót 2026 decemberében kell megszervezni; a megnevezés céldátuma **2026-12-12**, az eredményé **2026-12-20**.

## Mit kap a reprodukáló

Csak publikus anyagot: ezt a leírást és a `cic-factory` repót. Titok, kulcs, felhő-hozzáférés, a fejlesztő gépe nem kell.

```sh
git clone https://github.com/CentralInfraCore/cic-factory && cd cic-factory
git checkout b5617c054f6da456aedfc67cd0c39fdd96b1772d
bash <<'END'
set -o pipefail
# 1. the digest of the manifest itself must be the expected one; otherwise nothing else is run
echo 'e7b3e07d8823232fcac1fcf7ac60260200a8e7a6bad6fb99b499e8c931e49ecf  docs/poc-baseline-2026-12-05/SHA256SUMS' \
  | sha256sum -c - 2>&1 | tee reproduction.log || { echo 1 > reproduction.exit; echo 'STOP: SHA256SUMS differs'; exit 1; }
# 2. the reproduction; the recorded exit code is that of reproduce.sh, not that of tee
docs/poc-baseline-2026-12-05/reproduce.sh /tmp/cic-baseline 2>&1 | tee -a reproduction.log
rc=${PIPESTATUS[0]}
echo "$rc" > reproduction.exit
exit "$rc"
END
```

Kell: Linux x86-64, `git`, `docker`, `python3` 3.11+, hálózat. Más architektúrán a bináris-azonosság nincs mérve.

## Mit küldjön vissza

- a teljes `reproduction.log` és a `reproduction.exit` (a `reproduce.sh` kilépési kódja; sikeres futásnál `0`);
- a gép architektúrája, operációs rendszere, docker- és python-verziója;
- a dátum, és hogy a saját nevében mit állít;
- **minden eltérés és kifogás** is: a cél az eredmény megkérdőjelezhetősége, nem a megerősítése.

Hasznos kérdések a reprodukálónak: mit bizonyít szerinte a mérés és mit nem; talált-e olyan bemenetet, amelyet a verifier
elfogad, pedig nem kellene.

## Mitől „külső"

Más személy, a saját gépén, a fejlesztő közreműködése nélkül. A fejlesztő gépén vagy a projekt CI-jában futtatott
reprodukció nem számít annak.

## Határidő

Az eredmény céldátuma **2026-12-20** (tulajdonos által elfogadva). A baseline `2027-01-01`-ig ellenőrizhető.

## Tulajdonosi teendő

1. A reprodukáló fél megnevezése (legalább egy fő, céldátum 2026-12-12).
2. A megkeresés elküldése.
3. A visszaküldött anyag rögzítésének jóváhagyása (új fájl, a baseline módosítása nélkül).
