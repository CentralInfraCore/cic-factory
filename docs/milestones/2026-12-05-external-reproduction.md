# A baseline külső reprodukciója (2026 december)

**Státusz: előkészítés.** Reprodukáló fél még nincs megnevezve, megkeresés nem ment ki. Döntés (tulajdonos, 2026-12-05):
a külső reprodukciót 2026 decemberében kell megszervezni; a megnevezés céldátuma **2026-12-12**, az eredményé **2026-12-20**.

## Mit kap a reprodukáló

Csak publikus anyagot: ezt a leírást és a `cic-factory` repót. Titok, kulcs, felhő-hozzáférés, a fejlesztő gépe nem kell.

```sh
(
git clone https://github.com/CentralInfraCore/cic-factory || { echo "STOP: clone failed" >&2; exit 2; }
cd cic-factory || { echo "STOP: no checkout directory" >&2; exit 2; }
bash <<'END'
set -u -o pipefail
want=b5617c054f6da456aedfc67cd0c39fdd96b1772d
stop() { echo "STOP: $1" | tee reproduction.stop >&2; exit 2; }
rm -f reproduction.log reproduction.exit reproduction.report reproduction.stop || exit 2
# 1. the expected commit, or nothing is run
git checkout -q --detach "$want" || stop 'checkout failed'
[ "$(git rev-parse HEAD)" = "$want" ] || stop 'HEAD is not the expected commit'
git diff --quiet HEAD -- docs/poc-baseline-2026-12-05 || stop 'the baseline directory is modified'
# 2. the digest of the manifest itself, and the log must be writable
echo 'e7b3e07d8823232fcac1fcf7ac60260200a8e7a6bad6fb99b499e8c931e49ecf  docs/poc-baseline-2026-12-05/SHA256SUMS' \
  | sha256sum -c - 2>&1 | tee reproduction.log
s=("${PIPESTATUS[@]}")
[ "${s[1]}" = 0 ] || stop 'SHA256SUMS differs'
[ "${s[2]}" = 0 ] || stop 'the log cannot be written'
# 3. the reproduction; its result and the preservation of its report are two separate statements
docs/poc-baseline-2026-12-05/reproduce.sh /tmp/cic-baseline 2>&1 | tee -a reproduction.log
s=("${PIPESTATUS[@]}")
run=${s[0]} report=complete
[ "${s[1]}" = 0 ] || report=incomplete
echo "$run" > reproduction.exit || report=incomplete
echo "$report" > reproduction.report || report=incomplete
echo "run exit: $run, report: $report"
[ "$run" = 0 ] || exit 1
[ "$report" = complete ] || exit 3
END
rc=$?
echo "script exit: $rc"
exit "$rc"
)
```

| Kilépés | Futás | Riport |
|---|---|---|
| `0` | a `reproduce.sh` sikeres | teljesen megőrzött |
| `1` | nem sikeres (a kód a `reproduction.exit`-ben) | a `reproduction.report` mondja meg; `incomplete` esetén a futás eredménye sem ítélhető meg |
| `2` | el sem indult (az ok a `STOP:` sorban; a klónozás utáni leállásnál `reproduction.stop` is) | nincs |
| `3` | a `reproduce.sh` sikeres | **nem** teljesen megőrzött: ez nem beadható reprodukciós riport |

Kell: Linux x86-64, `git`, `docker`, `python3` 3.11+, hálózat. Más architektúrán a bináris-azonosság nincs mérve.

## Mit küldjön vissza

- a teljes `reproduction.log`, a `reproduction.exit` (a `reproduce.sh` kilépési kódja), a `reproduction.report`
  (`complete` vagy `incomplete`), valamint a `script exit:` sor; leállás esetén a `STOP:` sor és a `reproduction.stop`;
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
