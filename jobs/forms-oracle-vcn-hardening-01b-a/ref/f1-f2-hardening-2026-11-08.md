# F1 (merge blokkoló) és F2 javítása — `f25aca56e3db00da5d232ecab094f076682c26d0`

Kiegészítő rekord; a korábbi rekordokat (`independent-verification-2026-11-07*.md`, `review-and-build-diagnosis-2026-11-08.md`) nem írja át. Nincs commitolva a Factory repóban. A Factory-job `error` marad.

## Döntés és lépések
Tulajdonosi döntés: **F1 merge-blokkoló**, F2 javítandó merge előtt, F3 nem blokkoló (de a PR állításaiban szerepel), a release-integritási modell változatlan. Sorrend: PR-komment (leletek) → `templatePath` hatáselemzés → RED → javítás → GREEN → mutánsok → manifest → aláírt commit → kontrollált push → PR-leírás és komment frissítése.
- PR-komment a leletekkel: `…/pull/36#issuecomment-6713390589`; a javítás kommentje: `…#issuecomment-6713493655`.
- Commit: `f25aca5` (5 fájl: `provider.go`, `ocid_boundary_test.go` új, két meglévő teszt kiegészítése, `MANIFEST.sha256`). Aláírt, AI-attribúció nélkül. Pusholva egyszeri, kontrollált módon (fast-forward), a push-zár visszaállt; a GitHubon a `devel` (`04c2482`) és a `main` (`5d0a327`) érintetlen; a GitHub-oldali fájlhalmaz azonos a helyivel.

## Mi változott
- `createdResourceID`: csak jól formált, a várt típusú OCID; a válasz egyetlen JSON-objektumként, egymenetes token-olvasóval. Elutasít: ismétlődő `id` (két érvényes stringgel is), `ID`/`Id` írásmód, hiányzó/null/üres/nem-string id, az objektum utáni adat.
- `templatePath`: egy véges menet, az id szó szerint kerül be, újraolvasás nincs. `{`-t nem tartalmazó id-re azonos az eredménnyel (differenciális teszt, 99 kombináció). Escape-elés nincs hozzáadva.

## Mérés (ORCH_MEASURED)
| Tétel | Eredmény |
|---|---|
| RED a javítás előtt | az új tesztek a régi production kódon: 26 al-eset bukik, köztük a `templatePath` 2 mp alatt nem fejeződik be |
| GREEN | `-race`, friss guest: 78 PASS / 0 FAIL / 0 SKIP; négy valódi WASM Call teszt PASS (az új duplikált-id is); `go vet`, `go vet -tags manual_real_oci`, `gofmt -s`, `staticcheck` tiszta |
| Mutánsok | 10 lefordulő, őrönként egy; mind RED. Két korábbi mutáns nem fordult le (nem számoltuk); `gofmt` első futása is jelzett egy komment-igazítást (javítva) |
| `gremlins` a hozzáadott sorokon | 58 KILLED, 3 NOT COVERED (az eszköz a `switch case` feltételeket rosszul rendeli le; a coverprofile szerint lefutnak; kézzel megépítve mind a 3 RED) |
| Guest-artefaktum | `6fa900646c00f6f17b1031287888f61c32db9c32f8879e137e288b521d845654` (egy build-artefaktum, nem reprodukálható hash) |
| CI | az `f25aca5` két futása a rögzítéskor `in_progress`; nem olvasott eredmény |

## `templatePath` hatáselemzés
Nem exportált; egyetlen production hívó az `opPath` (Destroy, Invoke, Observe, `executeOne`); a modulon kívül senki nem hívja. Placeholderek: `{vcnId}`, `{subnetId}`, `{instanceId}`. Viselkedésváltozás kizárólag `{`-t tartalmazó id-nél (régi: végtelen ciklus).

## Nyitott döntés (nem része a javításnak)
A hívó által adott `binding.resource_id` (Observe, Invoke, Update, Destroy) továbbra is escape nélkül kerül az útvonalba. Ennek belépési pontokon való validálása más műveletek viselkedését változtatná (ma elfogadott id-ket utasítanának el), ezért külön tulajdonosi döntés kell.

## Lecke
A `Write` eszköz a Go forrásba írt `é`-t valódi `é` karakterré dekódolta (a már ismert korrupció); bájtellenőrzéssel kapott el, és `string(rune(0xe9))` alakra cserélve javítva.

## Még nincs meg
CI az `f25aca5`-re; valóban független review ezen a fejen; a kommentben jelzett nyitott döntés; merge, WASM-release, Factory-lezárás: HOLD.
