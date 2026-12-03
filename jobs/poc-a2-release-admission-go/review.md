# review — poc-a2-release-admission-go

- Reviewer: AI (Claude, orchestrátor szerepben), további ügynök nélkül. Ember általi független ellenőrzés nem történt.
- Emberi jóváhagyás: a repó tulajdonosa 2026-12-03-án a tervezetet tartalmilag elfogadta, és a pontosítások, az adatminimalizálás ellenőrzése és a lezárási kapu után a publikálást és a `done` státuszt engedélyezte. Ez nem merge-engedély.
- Dátum: 2026-12-03
- A job artifactja: a cic-factory feature/poc-a2-release-admission-go ágának bc31822110aa844b4986344eb09fe5cc132bfbf7 commitja (az ügynök riportja, `output/report.md`). Ez a lezárás tárgya.
- A vizsgált kód: CentralInfraCore/CIC_Relay #243, head 7a90e9221ff3041b6819299780c13ca6c3ee026a (base integration/o1, 44ec7c607488728d12a0d86150a63427d83555b9). Másik repó másik commitja; az alábbi CI- és tesztállítások erre vonatkoznak.
- run_id: d5ee0977-21e5-40b5-bafd-4d7659a21b5e (attempt 5)
- spec_gate: passed

## Hatókör
Adatminimalizált, publikus kivonat. A `done` az artifact elfogadása (SPEC.md), nem PR-merge és nem integráció.
A **[NP]** jelű tételek bizonyítéka nem publikus; a teljes privát review változatlanul megőrzött, sha256:
bea3b74275d62bc307459f8eefc2dd368cb1ca2bae6b11798907c1ee9c1b3526
(az elkötelezés a tartalom változatlanságát teszi később ellenőrizhetővé, az állításokat nem igazolja).

## Publikusan ellenőrizhető
| Állítás | Ellenőrzés |
|---|---|
| a PR 1 commit, 2 tesztfájl, +41 sor, termelési kód nem változik | `gh pr view 243 -R CentralInfraCore/CIC_Relay --json commits,files` |
| CI a 7a90e92 headen: 14 success, 1 skipped, 1 failure (`rust`) | a PR ellenőrzései (futás 47090064711) |
| a `rust` bukás oka a base-ből örökölt, visszavont `pin-project-lite 0.2.17`; Cargo.lock a base és a head között azonos | `git diff 44ec7c6 7a90e92 -- Cargo.lock`; `cargo deny check advisories` a base commiton; javítás: CIC_Relay #244 (a review idején nem mergelt) |

## Reprodukálható a publikus forrásból, a futás naplója nem publikus [NP]
| Állítás | Reprodukció |
|---|---|
| a két érintett csomag tesztjei: 150 PASS (altesztekkel); a riport 149-et ír, az eltérés nincs feloldva | `go test -json ./pkg/releaseadmission/ ./pkg/trustbundle/` a 7a90e92 commiton |
| mutáció releaseadmission: 137 killed / 0 lived / 1 not covered; trustbundle: 46 / 0 / 1 | gremlins v0.6.0, golang:1.26.11 |
| a 2 „not covered" konstans-sor mutációit a viselkedés-tesztek megfogják (4/4) | a `Skew`, `MaxClockSkew` konstans kézi mutációja |
| `releaseadmission` scaffold: nincs nem-teszt importálója a modulban; a `trustbundle`-nek van (`cmd/relay`, `cmd/o1verify`) | `go list` fordított függőségek |
| 67 vektor PASS, az 5 vektorfájl digestje egyezik a `testdata/README.md`-vel | a tesztek és `sha256sum` |

## Csak nem publikus bizonyíték [NP]
- a riport `fájl:sor` hivatkozásainak feloldása és mintavételes tartalmi egyezése;
- az elfogadási kritériumok (AC-A2-03..06) leképezése lefutott tesztekre.
Eredmény: követelmény nem maradt ki; a riport „31 követelmény-elem" megfogalmazása pontatlan.

## Fennmaradó bizonytalanságok
- 150 vs 149 teszt.
- A CI-ban futó cargo-deny verziója nincs összevetve a helyi reprodukcióéval.
- A futás kumulatív költsége nem pontosan ismert.
- A `docgate` / `manifest` / `baseline-guard` kapukat helyben nem futtattam.
- Az agent viselkedését a teljes session naplóból nem ellenőriztem.

## Döntés
Normatív követelményt érintő hiányt nem találtam; a job artifactja elfogadva (`done`). A #243 merge-e külön tulajdonosi döntés.
