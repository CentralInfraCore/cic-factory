# A második külső review három javítása: `9f668ce0d69a66c7406ee9679b771aa21cc81ac0`

Kiegészítő rekord; a korábbiakat nem írja át. Az `f1-f2-hardening-2026-11-08.md` és az `external-review-2026-11-08-f25aca5.md` mellé tartozik; az `f25aca5`-re hivatkozó evidence-csomag része. Nincs commitolva a Factory repóban. A Factory-job `error` marad.

## Tulajdonosi döntések
1. WASM-tesztkapu: GO külön aláírt commitra és kontrollált pushra.
2. HTTP 202: **A'** (a `failed/provider` szerződés marad, csak az üzenet pontosodik, kizárólag `202 + Work Request + id nélkül` esetén). A `Poll` és az execution-result bővítése (B/C) külön tervezési feladat.
3. `provider-abi.md`: GO külön docs-only commitra.
4. #36 merge: HOLD az új HEAD validációjáig. WASM rebuild, aláírás, release: HOLD.

## Commitok (aláírt, AI-attribúció nélkül, egyetlen kontrollált push, fast-forward)
| Commit | Tartalom |
|---|---|
| `48cac34` | `guestBinaryBytes()`: explicit `CIC_MODULE_WASM_PATH` olvasási hibája FAIL, csak "nincs változó és nincs lefordítva" SKIP; 5 egységteszt; csak teszt-kód |
| `86a1ace` | production, csak üzenet: a `createdResourceID` megkapja a státuszt és a work request id-t; 202+WR esetén "accepted ... check the Work Request ... do NOT retry", nem állítja, hogy létrejött. A hívási helyek a tesztekben `200, ""` |
| `9f668ce` | docs-only: `provider-abi.md` "What `execute` emits today" alfejezet (+46 sor) |

A push után a GitHubon: remote HEAD = helyi HEAD; `devel` (`04c2482`) és `main` (`5d0a327`) érintetlen; a fájlhalmaz azonos; védett fájl nincs a diffben; a push-zár visszaállt.

## Mérés (ORCH_MEASURED, a végső HEAD fáján)
| Tétel | Eredmény |
|---|---|
| Tesztkapu, RED→GREEN | explicit hiányzó útvonal: előtte `exit=0`, 3 SKIP; utána elbukik (`exit=1`). Olvashatatlan explicit útvonal: előtte 1 FAIL + 2 SKIP (következetlen), utána minden fogyasztó FAIL |
| 202 üzenet, RED→GREEN | előtte 5 al-eset bukik, utána GREEN; 6 lefordulő mutáns mind RED |
| Teljes suite | friss guesttel 85 PASS / 0 FAIL / 0 SKIP; env nélkül 81 PASS / 0 FAIL / 4 SKIP (a 4 valódi WASM-teszt, mint a CI-ben); elírt explicit útvonal: FAIL |
| Valódi WASM Call tesztek | `CreateCarriesOCID`, `CreateWithoutIDFails`, `CreateRefusesDuplicateID`, `UpdateHasNoResourceID` PASS a végső fából épített guesttel (`7c865cd5f1152256471b2790c9452710c67eca1b8a7705241bc1cacfda9bcced`, egy build-artefaktum) |
| Nem-create bájtazonosság | `TestExecuteNonCreateOutputBytesUnchanged` PASS; az `f25aca5` óta egyetlen production fájl változott (`provider.go`), a `role=create` ágon belül |
| Statikus | `go vet` (+ `-tags manual_real_oci`), `gofmt -s`, `staticcheck`, `docs.link-check` tiszta |
| Védett fájlok | `module.wasm`, `project.yaml`, `correspondence.go`, `testdata/vcn-v1`, sémák, `go.mod`/`go.sum`, `.github`: bit-azonos a `devel`-lel; az `Observe` változatlan |

## Menet közbeni hibák (mind javítva)
- A tesztkapu első scratch-próbája feleslegessé vált `os` importon elbukott; az akkori számok érvénytelenek voltak, az import eltávolítása után újramértem.
- Az A4 mutáns mintája nem illeszkedett a forrásra; a script megállt, a mintát javítottam, az újrafuttatott mutáns RED.
- Az első kísérletem a `sh -e` miatt némán megállt a bukó `go test`-nél (RED jele volt, nem hiba); `set +e`-vel mértem újra.

## Ami nem része ennek és nyitott
- A CI továbbra is SKIP-eli a négy valódi WASM-tesztet (nem állítja be az env-változót); ennek megváltoztatása Makefile/CI-változtatás, a CI jelenleg fagyasztva.
- B/C (az aszinkron create `accepted`-ként, a `Poll`-lal): külön tervezési feladat.
- `binding.resource_id` validáció: önálló production-integrációs blokkoló.
- Célzott review a három új commiton; CI az új HEAD-en (a rögzítéskor `in_progress`); merge, WASM-release, Factory-lezárás: HOLD.
