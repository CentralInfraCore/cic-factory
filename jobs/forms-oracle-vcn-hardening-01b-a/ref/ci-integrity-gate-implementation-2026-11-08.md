# A CI-integritási kapu megvalósítása (#37, 1-2. fázis): Draft PR #38

Rekord; nincs commitolva a Factory repóban. A Factory-job `error` marad. Merge, release, a követett WASM újraépítésének commitolása és aláírása NEM történt.

## Felhatalmazás és határok
GO a #37 első két fázisára külön feature branchben és Draft PR-ban; a CI-workflow, a build-segédfájlok és a tesztek célzott módosítása és a feature branch kontrollált pushja engedélyezett; a 3. fázis (a `wasm.repro-probe` átalakítása) HOLD; a `verify-release` gyorsítótár-problémája külön tétel, nem előfeltétel; a meglévő release-integritási és aláírási szerződés nem változhat.

## Ág és commitok (aláírt, AI-attribúció nélkül)
- Ág: `feature/ci-committed-wasm-integrity-gate`, a `devel` csúcsáról (`9b67a61`), nincs rebase.
- `e8bdc32` (1. fázis): a committolt artefaktum ellenőrzése a build ELŐTT, egyszer; a build utáni lépés eltávolítva (nem megkettőzve); a `tools/wasm_integrity_gate.sh` ugyanazt az összehasonlítást végzi, mint a korábbi make-recept.
- `714befe` (2. fázis): `make wasm.test-fresh` -> `tools/wasm_fresh_guest_test.sh`: friss guest scratch útvonalra (`/tmp/cic-fresh-guest/module.wasm` a builder konténerben, relatív vagy repón belüli út elutasítva), `go test -count=1 -v` `CIC_MODULE_WASM_PATH`-szal, a négy valódi WASM-teszt kötelező PASS-a (`tools/wasm_assert_tests_passed.sh`).
- Az első commit üzenetében "seven mutants" szerepelt; a mérés négyet igazolt a fázis 1-re, ezt az amenddel (a push előtt) javítottam.
- Push: egyszeri, kontrollált, új ág; a push-zár visszaállt; `devel` (`9b67a61`) és `main` (`5d0a327`) érintetlen; a GitHub-oldali diff a 9 várt fájl, védett fájl (`module.wasm`, `project.yaml`, Go forrás, `go.mod`/`go.sum`) nincs benne.
- Draft PR: cic-module-oracle-cloud#38 (`--base devel`). A #37 kiegészítve a követett tételekkel.

## Új CI-sorrend
`manifest-verify` -> **committolt-artefaktum kapu** -> **friss guest + kötelező tesztek** -> docs link check -> `make check` -> Go quality gate -> extractor tesztek -> in-place `wasm.build` -> `wasm.repro-probe` (változatlan) -> `wasm.test` -> `make test`.

## Helyi mérés (ORCH_MEASURED, builder image, eldobható másolatok)
| Tétel | Eredmény |
|---|---|
| Kapu a committolt állapoton | `artifact sha256 = buildHash = 7080b3423beded8b64891afdcf2e6f6d8bec6ebeaa88aecbb1b06e149b54ef86`, exit 0 |
| Friss guest a valódi fán | lefordul; a négy teszt PASS; a követett `module.wasm`/`project.yaml` érintetlen; a scratch artefaktum csak a konténerben él |
| Kért negatív kontroll (konzisztens manifest, eltérő `buildHash`) | a manifest-ellenőrzés PASS, a kapu FAIL (exit 1) |
| Egyéb kontrollok | hiányzó kötelező teszt: a lépés exit 1; az S3 hibaág kikapcsolva: a négyből kettő FAIL, exit 1 |
| Tesztek | 28 új pytest (10 kapu, 13 script/make-változók, 5 sorrend); a teljes suite 160 passed; black/isort/ruff/mypy tiszta; yamllint csak a `devel`-ben is meglévő 2 figyelmeztetés |
| Mutánsok | 6 érvényes mutáns mind RED: hash-összehasonlítás kikapcsolva, a lépés a build után, SKIP elfogadva, repó-védelem eltávolítva, üres deklarált hash elfogadva, ismétlődő deklaráció tűrve. Két korábbi mutáns érvénytelen volt (az egyik a build előtt maradt, a másik nem változtatott semmit), ezeket nem számoltam |

## Menet közbeni hibák (mind javítva)
- A black egy tesztfájlt átformázott (AST-egyenértékű, a black biztonsági ellenőrzése garantálja); az én "whitespace-only" ellenőrzésem gyenge módszer volt, ezt nem vettem eredménynek.
- A G2 mutáns a lépést a build elé tette, a G5 mutáns nem változtatott semmit: mindkettő a saját hibám volt, kijavítva és újrafuttatva.
- A fázis 1 commit üzenetének téves mutáns-száma (fent).

## Nyitott
- A CI-futás a PR-on (`714befe`): a naplóban ellenőrizendő: (1) a kapu a build ELŐTT, `7080b342…`-vel; (2) négy `PASS` a friss guest lépésben; (3) a `make test` futtatja az új teszteket.
- A `wasm.repro-probe` "committed" címkéje továbbra is félrevezető (3. fázis, HOLD); az in-place `wasm.build` a CI-ben tovább fut.
- A `verify_release` 3. lépésének `-count=1` javítása külön tétel a #37-ben.
- Merge, release, WASM-újraépítés/aláírás/kiadás: HOLD. A Factory-job `error`; a `binding.resource_id` validáció, az aszinkron create B/C, az 01b-B/C, az M2, az R1, a #93 külön ügy; a T3 második példánya NOT BACKED UP.

## A PR saját CI-futása a naplóból (a `714befe`-re; ORCH_MEASURED)
- Futások: pull_request `42423830293`, push `42423776997`; mindkettő `completed success`, `headSha` `714befe`.
- Sorrend a naplóban: manifest (1198) -> committolt-artefaktum kapu (1439) -> friss guest (1452) -> `make check` (1919) -> Go quality gate (1997) -> in-place `wasm.build` (2036) -> `repro-probe` (2052) -> `wasm.test` (2064) -> `make test` (2518).
- A kapu: `artifact sha256 = buildHash = 7080b3423beded8b64891afdcf2e6f6d8bec6ebeaa88aecbb1b06e149b54ef86` (a committolt), `OK`.
- A friss guest lépés: a négy teszt `PASS` (1539-1545. sor), `OK: the fresh guest was built to /tmp/cic-fresh-guest/module.wasm and every required test passed`; a CI-ben épített guest hash-e `7b1822b9…` (egy build-artefaktum).
- `make test`: az új tesztfájlok lefutnak, `160 passed` (egyezik a helyi számmal); a teljes naplóban 0 hibasor.
- Megfigyelés (nem regresszió): a négy teszt a későbbi, változatlan `make wasm.test` lépésben továbbra is SKIP (2150-2159. sor), mert az nem kap `CIC_MODULE_WASM_PATH`-t; kötelező PASS csak a friss guest lépésben van. A `repro-probe` továbbra is a CI-ben épített fájlt hívja "committed"-nek (`1e8b08c0…`) és `NOT bit-reproducible`-t ír: ez a 3. fázis (HOLD).
- Egy saját pontatlanság: a naplóelemzés kiírásában a "nowhere as SKIP" kifejezés megelőlegezett egy állítást; a 4 SKIP-sor a `wasm.test` lépésből való, ezt a fentiek szerint tisztáztam. A PR-komment már a helyes megfogalmazást használja.
- PR-komment a naplóeredménnyel: cic-module-oracle-cloud#38. A PR Draft, a merge HOLD.

## Külső review a #38-ra (`714befe`): CONDITIONAL GO, egy P2 lelet; javítva a `3d63e83`-ban
**A lelet (igazolva).** A `tools/wasm_fresh_guest_test.sh` a repó védelmét szöveges előtag-ellenőrzéssel oldotta meg a hívó által adott `WASM_FRESH_OUT`-on, majd `rm -f "$OUT"`-ot futtatott. Saját reprodukció a pusholt scripten, sentinel fájllal egy hamis repóban: (1) egy repón kívüli könyvtár, ami symlink a repó `module/`-jába, és (2) egy `..` komponenses útvonal is átment az őrön, és az `rm` törölte a követett fájlt (a script utána a hiányzó tinygo miatt állt meg, exit 127); az egyszerű, repón belüli útvonalat az őr helyesen elutasította. A pipeline alapértelmezett útvonala (a Makefile-ban fix) nem bizonyítottan kihasználható, de a script "a scratch út nem érhet a repó fájljaihoz" ígérete általánosan nem állt.

**A javítás (a reviewer ideális megoldása).** A script nem fogad el kimeneti útvonalat: `mktemp -d`-vel saját privát könyvtárat hoz létre (`WASM_FRESH_TMP` alatt, abszolút és létező; alapértelmezés `/tmp`), a fizikai helyét `pwd -P`-vel oldja fel és elutasítja (exit 2, a frissen létrehozott üres könyvtár `rmdir`-jével), ha az `APP_ROOT`-on belül van, és kilépéskor (trap) eltávolítja. A `WASM_FRESH_OUT` kikerült a scriptből és a `mk/wasm.mk`-ból.

**Mérés (ORCH_MEASURED).**
- RED: az új tesztek a javítatlan scripten: 6 bukik, köztük a két támadás (symlink, `..`).
- GREEN: a fájlban 17 teszt (volt 13), a teljes suite 164 passed (volt 160); black/isort/ruff/mypy tiszta.
- Öt mutáns mind RED: logikai útvonal fizikai helyett, nincs takarítás, elutasított könyvtár hátramarad, a hívó által választott kimenet visszaállítva, relatív bázis elfogadva.
- A valódi script a valódi fán a builder image-ben: a négy teszt PASS, a scratch könyvtár a futás után nincs meg (0), a követett `module.wasm`/`project.yaml` érintetlen.
- A támadások az új scripten, tesztkörnyezeten kívül: a régi kimeneti változón át egyik sem ér célt (a sentinel megvan); a symlinkelt és a repón belüli bázis `rc=2`, semmi nem marad a repóban.

**Commit és push.** `3d63e83`, aláírt, AI-attribúció nélkül, az első fázis commitjai változatlanok; egyszeri kontrollált push ugyanarra az ágra (fast-forward); a push-zár visszaállt; `devel`/`main` érintetlen; védett fájl nincs a diffben. A PR-leírás frissítve az új viselkedéshez (a régi útvonal és a régi számok kikerültek).

**Nyitott.** A javított HEAD CI-futásának naplóból ellenőrzése; a külső reviewer visszaigazolása a javításra; merge-döntés (HOLD). A #37 3. fázis, a `verify-release` `-count=1`, a `binding.resource_id` validáció, az aszinkron create B/C, a WASM-release külön ügy.

## A javított HEAD (`3d63e83`) CI-ellenőrzése és a #38 merge-e
**CI a `3d63e83`-ra (a job-naplóból, ORCH_MEASURED).** pull_request `42426498726` és push `42426495426`: `completed success`. (A `gh run view --log` ezúttal üres kimenetet adott, ezért a naplót a jobs API-n át olvastam: 2754 sor.) Sorrend: manifest -> committolt-artefaktum kapu -> friss guest -> `make check` -> Go quality gate -> in-place `wasm.build` -> `repro-probe` -> `wasm.test` -> `make test`. A kapu: `artifact sha256 = buildHash = 7080b342…`, `OK`. A friss guest lépés: a négy teszt `PASS`, `OK: the fresh guest was built in a private scratch directory (removed afterwards) and every required test passed`. `pytest`: `164 passed`; 0 hibasor a teljes naplóban; a négy teszt SKIP-je csak a későbbi, változatlan `make wasm.test` lépésben (2152. sor). A scratch könyvtár eltávolítását a napló nem bizonyítja önállóan (nincs fájlrendszer-pillanatkép): a forrás, a regressziós teszt és a helyi, `ls`-sel mért futás támasztja alá.

**Megfigyelés a #2/#37 3. fázishoz (nem következtetés).** A CI-ben épített friss guest hash-e (`878ad01a…`) megegyezik az egyik korábbi helyi buildem hash-ével (ugyanazokból a Go forrásokból). A korábbi buildek más hash-eket adtak (`706f8aca`, `141abeb9`, `fa70a954`, `0156a590`, `4611c45c`, `6fa90064`, `7c865cd5`, `1e8b08c0`, `9b07f07e`, `7b1822b9`). Tehát az eltérés nem "mindig más": két különböző környezetben is előfordulhat azonos kimenet. Ez illik egy sorrend-függő (DWARF cgo-szimbólum) variancia hipotézisére, de az okot nem vizsgáltam; a 3. fázis HOLD.

**Merge (tulajdonosi GO: Draft megszüntetése és merge, ha a HEAD változatlanul `3d63e83…` és a kötelező ellenőrzések sikeresek).**
- Előzetes ellenőrzés: a PR HEAD `3d63e8362b52e212334bc4c113730ed625cb7e86`; a `devel` csúcsa az alap `9b67a61`; `MERGEABLE`/`CLEAN`; mindkét CI-futás success; a merge-elt workflow-ban nincs release/aláírás/tag/publish/push lépés (az egyetlen feltöltés a coverage riport).
- Végrehajtás: `gh pr ready 38`, majd `gh pr merge 38 --merge --match-head-commit 3d63e836…` (merge commit; a feature ág NEM lett törölve).
- Eredmény (GitHub, ellenőrizve): `MERGED` 2026-11-08T06:23:21Z; merge commit `be4b9a6a117734ede921ef64ff35c7b449e2ab7e` = a `devel` új csúcsa (szülők `9b67a61` + `3d63e83`); a `devel` fája = a PR HEAD fája (`d0866c9600ec…`); a `main` érintetlen (`5d0a327`); 0 release, 0 tag; a merge 9 fájlt hozott (workflow, manifest, `mk/wasm.mk`, 3 script, 3 teszt), védett vagy release fájl nincs köztük; a merge egy `devel` push-CI futást indított (`42454541832`).

## Állapot a merge után
- A #38 a committolt artefaktum-konzisztenciát (a build előtt) és a friss WASM tényleges végrehajtását (négy kötelező PASS) CI-bizonyítja. NEM bizonyít aláírási eredetet vagy forrás-bináris azonosságot.
- Nyitott: a `devel` push-CI végeredménye (`42454541832`); #37: a 3. fázis (HOLD) és a `verify-release` `-count=1` külön tétel (a #37 törzsében a PR-hivatkozások még "Draft PR #38"-at írnak, frissítendő); a WASM-release HOLD; a Factory-job `error`; `binding.resource_id` validáció; aszinkron create B/C; 01b-B/C; M2; R1; #93; T3 második példány NOT BACKED UP.

## A `devel` push-CI a merge után (ORCH_MEASURED)
Futás `42454541832` (push, `devel`, head `be4b9a6a117734ede921ef64ff35c7b449e2ab7e`): `completed success`. Job-napló (2737 sor): sorrend manifest -> kapu -> friss guest -> in-place build -> repro-probe -> `wasm.test` -> `make test`; kapu `artifact sha256 = buildHash = 7080b342…`, `OK`; a négy teszt `PASS` a friss guest lépésben, `OK: ... private scratch directory (removed afterwards) ...`; `164 passed`; 0 hibasor. A merge után 0 release, 0 tag, a `main` érintetlen (`5d0a327`). A #37 törzsében a 1-2. fázis tétele kipipálva, a hivatkozások a merge-elt #38-ra frissítve; nyitva maradt: `verify-release` `-count=1` (külön tétel), 3. fázis (HOLD), release aláírás-ellenőrzés (külön release-feladat).
