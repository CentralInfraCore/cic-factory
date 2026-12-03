# #36 merge a `devel` ágba, és egy CI-megfigyelés

Kiegészítő rekord; nincs commitolva a Factory repóban. A Factory-job `error` marad.

## A merge
- Tulajdonosi döntés: a #36 forráskódja merge-elhető a `devel` ágba; WASM-release HOLD; feltételek: a célág és a HEAD ne változzon, a kötelező ellenőrzések sikeresek, a merge ne indítson automatikus WASM-release-t vagy aláírást.
- Előzetes ellenőrzés (GitHub): a PR HEAD `9f668ce0d69a66c7406ee9679b771aa21cc81ac0`; a `devel` csúcsa az alap `04c2482`; `MERGEABLE`/`CLEAN`; mindkét CI-futás success; a `devel` nem védett; a `ci.yml` egyetlen `lint_and_test` job, nincs benne release/aláírás/tag/push lépés (az egyetlen feltöltés a coverage riport artifactja).
- Végrehajtás: `gh pr ready 36`, majd `gh pr merge 36 --merge --match-head-commit 9f668ce0…` (merge commit: a repó korábbi gyakorlata, és megőrzi a hét aláírt commitot; a feature ág NEM lett törölve).
- Eredmény (GitHub, ellenőrizve): `MERGED` 2026-11-07T22:35:32Z; merge commit `9b67a61a6a6d121caa1a85e306e9513e7111cb2d` = a `devel` új csúcsa (szülők: `04c2482` + `9f668ce`); a `main` érintetlen (`5d0a327`); a merge 7 commitot és 12 fájlt hozott, védett vagy release fájlt (`module.wasm`, `project.yaml`, `correspondence.go`, `testdata`, `go.mod`/`go.sum`, `.github`) nem érintett; tag és release nem jött létre; a merge egy push-CI futást indított a `devel`-en (`42421337310`).

## Megfigyelés a CI-ról (a PR-tól független, korábbi; a CI-naplóból mérve)
A `ci.yml` sorrendje: `make manifest-verify` → `make wasm.build` → `make wasm.integrity-verify` → `make wasm.repro-probe`. A `make wasm.build` újraépíti a `module/module.wasm`-ot és a `wasm.buildhash` célon át újraírja a `project.yaml` `buildHash`-ét a CI munkafában. Ezért:
- az "integritás" lépés a CI-ben a frissen épített binárist hasonlítja a frissen írt hashhez: a naplóban `artifact sha256 = project.yaml buildHash = 1ba26c8c9431c42094dcf052f9e680f35a940507f81dc713c785af611aa03ae0`, ami **nem** a committolt `7080b3423beded8b64891afdcf2e6f6d8bec6ebeaa88aecbb1b06e149b54ef86`;
- a `wasm.repro-probe` a naplóban két friss buildet hasonlít (`committed sha256 1ba26c8c…` = a CI saját build-je, `rebuilt 8e9b343a…`), és `NOT bit-reproducible`-t jelent: ugyanabban a jobban épített azonos fa kétszer más hash-t ad, ami egybevág a lokális méréssel (csak a DWARF szekciók térnek el).
- Következmény: **a CI egyetlen lépése sem ellenőrzi a committolt, aláírt artefaktumot** a committolt `buildHash`-sel vagy a forrásokkal. (A manifest-ellenőrzés a committolt fájlokat fedi, de az a `module.wasm` bájtjait és a `project.yaml`-t csak mint fájlokat.) Lokálisan mértem, hogy a committolt `module.wasm` sha256 = a committolt `buildHash` (`7080b342…`).
- Nem része a #36-nak, a workflow-t nem módosítottuk (a CI fagyasztva). Release-döntési szempont.

## Továbbra is nyitott és HOLD
`module.wasm` újraépítése, aláírása, kiadása (a követett artefaktum a `devel` forrásaihoz képest is elavult: 29 + e PR commitjai); a `binding.resource_id` validáció; az aszinkron create B/C; a négy valódi WASM-teszt a CI-ben SKIP; Factory-lezárás; 01b-B/C; M2; R1; #93; T3 második példánya NOT BACKED UP.

## Kiegészítés: a `devel` push-CI végleges eredménye (a merge után)
- Futás: `42421337310`, esemény `push`, `headSha` `9b67a61a6a6d121caa1a85e306e9513e7111cb2d` (= a `devel` csúcsa): **`completed success`** (GitHub-jelentés, a naplót átnéztem: nincs `--- FAIL` sor).
- A négy valódi WASM `Call` teszt ebben a futásban is **SKIP**, PASS sor nincs: `TestHostLoadExecuteCreateCarriesOCID`, `TestHostLoadExecuteCreateRefusesDuplicateID`, `TestHostLoadExecuteCreateWithoutIDFails`, `TestHostLoadExecuteUpdateHasNoResourceID`. Ok: a CI nem állítja be a `CIC_MODULE_WASM_PATH` változót (a `requireFreshGuest` szándékosan kihagyja őket).
- A merge utáni állapot: 0 release, 0 tag; a `main` érintetlen (`5d0a327`). A release-tilalmat betartottuk.
- Tulajdonosi döntés a CI-leletre: (1) a rekord kiegészítése GO; (2) egy külön, szűk CI-integritásjavítás **megtervezése** GO: előbb a Gitben rögzített `module.wasm` és `project.yaml` ellenőrzése, minden build előtt; a frissen készített WASM tesztelése külön lépés; (3) a CI-workflow tényleges módosítása, a WASM újraépítése, aláírása és kiadása HOLD. A reprodukálható build NEM azonnali kötelező feltétel.
