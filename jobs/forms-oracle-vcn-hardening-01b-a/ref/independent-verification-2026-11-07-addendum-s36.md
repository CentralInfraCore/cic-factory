# 01b-A — kiegészítő rekord: az S3-6 tesztrés és a follow-up commit

Ez **kiegészítés**: az `independent-verification-2026-11-07.md` a `3fec5e6` commithoz kötött mérését nem írja át. A két rekord együtt olvasandó.
A Factory-job státusza `error` marad; ez a rekord nem lifecycle-eredmény.

## Commitok
| Commit | Tartalom | Pusholva |
|---|---|---|
| `3fec5e6fd663327ea22fefff0c464f3c3b8235cd` | S3 kód, S4 teszt, tesztinfrastruktúra, `MANIFEST.sha256` | igen (egyszeri, kontrollált) |
| `3b515808323e0fa9ef14f1221ce58cec6cb5fe30` | csak `module/execute_create_id_test.go` (+62) és egy `MANIFEST.sha256` sor | igen (egyszeri, kontrollált, fast-forward) |

Draft PR: cic-module-oracle-cloud#36 → `devel`. A független review a **`3b51580`** fejhez kötött. A push-zár (`remote.origin.pushurl`) mindkét push után visszaállt; a GitHubon a `devel` (`04c2482`) és a `main` (`5d0a327`) érintetlen.

## S3-6 vizsgálat (ORCH_MEASURED)
- Bemenet: 14 test-body az eredeti kódon és a két mutánson (teljes `executionResult` JSON-összevetés).
- **S3-7** (üres id elfogadva): minden bemeneten azonos `status`, `error_class`, `provider_code`, `resource_id`; csak az `error` részletszövege tér el. A szöveg nem dokumentált szerződés, a modul nem parseolja, a vizsgált testvér-repókban nincs fogyasztója. A "2xx → létrejött, id ismeretlen, do NOT retry" szöveg minden hibás lépésben jelen van. **Dokumentáltan elfogadott ekvivalencia a vizsgált tartományban.**
- **S3-6** (JSON-dekódolási hiba figyelmen kívül): **nem ekvivalens**. A `{"id":"ocid1.vcn.oc1..ok","id":5}` és a `{"id":5,"id":"ocid1.vcn.oc1..ok"}` törzsre az eredeti `failed`, a mutáns `succeeded` egy `resource_id`-vel. Valódi tesztrés volt.

## A javítás (csak teszt, production kód nélkül)
`TestExecuteCreateRejectsAnAmbiguousBody`, 4 al-eset (érvényes id elöl + szám/tömb duplikátum hátul; szám/objektum elöl + érvényes duplikátum hátul). Kimenet-szintű állítások: `failed`, üres `resource_id`, `classProvider`, nem üres hiba, a 2xx-bizonyíték megőrzése, pontosan egy sign és egy provider-kérés (nincs automatikus retry). Az üzenet szövegére nem illeszt.
- Eredeti implementáción: ZÖLD (4/4).
- S3-6 mutánson: PIROS (4/4 `succeeded`); más teszt ezt a mutánst nem fogta meg.
- S3-7 mutánson: ZÖLD (az ekvivalencia miatt várt).
- A `provider.go`, `correspondence.go`, `module.wasm`, `project.yaml` és a `module_loadtest_test.go` bit-azonos a `3fec5e6`-tal.

## Újramérés a `3b51580` fán
- `-race`, friss guest: **70 PASS / 0 FAIL / 0 SKIP**. A három valódi WASM Call teszt PASS. `go vet`, `go vet -tags manual_real_oci`, `gofmt -s` tiszta. `IgnoredGoFiles` nem tartalmaz saját tesztet.
- `MANIFEST.sha256`: a Makefile-parancs, 223 sor, mind OK; csak a módosított teszt sora változott.
- A teszteléshez használt guest: `4611c45c47cf4eba0f2773db8c5baa4dff31d86a6fed38898bf011b046abdcb6` (a `3b51580` fából).

## Új lelet: a TinyGo build nem reprodukálható
Ugyanazt a fát kétszer lefordítva **különböző SHA-256** jött (négy build, két fa: négy különböző hash). Egy guest SHA tehát **egy build-artefaktumot** azonosít, nem a forrást; két eltérő SHA nem jelent forrás-eltérést. A tesztek mindig az adott fából frissen fordított guesten futottak, így ez a bizonyítékot nem érinti. A **release-lépést** viszont igen (a `project.yaml` `buildHash` reprodukálható buildet feltételez). **Az okot nem vizsgáltuk.** Ez a release-döntés (HOLD) előfeltétele lehet.

## CI (GitHub által jelentett, naplót nem olvastam)
- `3fec5e6`: mindkét futás (`42415229042`, `42415321914`) `completed success`.
- `3b51580`: a futások (`42415890032`, `42415893598`) a rekord írásakor `in_progress`.

## Még nincs meg
- A CI-eredmény a `3b51580`-ra. Ezt csak a GitHubról szabad olvasni, a headSha egyeztetésével.
- A független review a `3b51580` fején.
- Q3 ágazati lefedettség: `NOT MEASURED`.
- Merge, `module.wasm` újraépítés/aláírás, Factory job lezárás: HOLD.
