# 01b-A — az implementáció független ellenőrzése (orchestrátor, 2026-11-07)

**Ez NEM a Factory-job sikere.** A job státusza `error` marad (három megszakadt futás: limit, figyelő-hamis-pozitív, receipt-kapu).
A lifecycle-állapotot nem írjuk át az eredményből: a létrejött implementációt külön, bizonyítékkal ellenőriztük.
Forrásosztályok: `ORCH_MEASURED` (az orchestrátor mérte, parancs a megjegyzésben), `AGENT_CLAIMED` (csak az agent transcriptjében), `NOT MEASURED`.

## Mit ellenőriztünk
- Modul-klón: `workspace/cic-module-oracle-cloud`, ág `feature/forms-oracle-vcn-hardening-01b-a`, alap `04c2482`.
- Helyi, aláírt commit: **`3fec5e6`** (8 fájl). **Nincs pusholva**: a `remote.origin.pushurl` szándékosan érvénytelen. A commitolt fa 7 fájlja bit-azonos a mért scratch fával.
- Mérés: eldobható másolaton, builder image (`cic-module-oracle-cloud-builder:latest`, Go 1.25.0, TinyGo 0.39.0), mount és `HEAD` kinyomtatva.

## Eredmények
| Terület | Eredmény | Osztály |
|---|---|---|
| Friss scratch WASM | SHA-256 `706f8aca6b02635308295818ec23b92bba5193df189b69c812988c11180b799e`; a követett `module.wasm` `7080b3423beded8b64891afdcf2e6f6d8bec6ebeaa88aecbb1b06e149b54ef86`, változatlan | ORCH_MEASURED |
| A fájl lefordul | `go list -f '{{.IgnoredGoFiles}}'` → `[abi.go cicflow_guest.go manual_real_oci_test.go]`; nincs saját `*_test.go` | ORCH_MEASURED |
| Három valódi WASM `Call` teszt | `TestHostLoadExecuteCreateCarriesOCID`, `TestHostLoadExecuteCreateWithoutIDFails`, `TestHostLoadExecuteUpdateHasNoResourceID`: `--- PASS` (~0,10 s, `CIC_MODULE_WASM_PATH=/wasmout/fresh.wasm`); env nélkül mindhárom `--- SKIP` | ORCH_MEASURED |
| S3 negatív kontroll (WASM) | mutáns: a create hibaág kikapcsolva (`if false && pe != nil`), mutáns WASM `94d5818970cdb4d4…`: `TestHostLoadExecuteCreateWithoutIDFails` PIROS; az eredetin ZÖLD | ORCH_MEASURED |
| S3 kompatibilitás | `TestExecuteNonCreateOutputBytesUnchanged` 7 al-eset PASS | ORCH_MEASURED |
| S4 Observe | `TestObserveIPv6DerivationNeedsItsSource` (4 al-eset) PASS; az őrfeltétel törlése: `source_key_missing` PIROS, eredetin ZÖLD | ORCH_MEASURED |
| Teljes suite | `-race`, friss guest: 69 PASS / 0 FAIL / 0 SKIP; `go vet`, `go vet -tags manual_real_oci`, `gofmt -s` tiszta | ORCH_MEASURED |
| Q2 diff-lefedettség | `provider.go` hozzáadott sorai (67), az átfedő végrehajtható utasítások: 19/19 = **100%** | ORCH_MEASURED |
| Q4 mutáció (`gremlins`) | egész modul: 182 KILLED / 0 LIVED / 56 NOT COVERED / 0 TIMED OUT; a hozzáadott sorokra eső 21 mutáns mind KILLED | ORCH_MEASURED |
| Q5 bevetett hibák | 9 különböző, lefordulő mutáns RED (S3: 7, S4: 1, S3-WASM: 1); lásd a túlélőket lent | ORCH_MEASURED |
| Q8 hívási lánc | `createdResourceID` (`provider.go:1045`) ← `executeOne` (`provider.go:999`) ← `Execute` (`provider.go:978`) ← `Call` `case "execute"` (`abi.go:44`, `func Call` `abi.go:28`) | ORCH_MEASURED |
| Q9 manifest | A Makefile `manifest-update` parancsa; a módszer a baseline-on azonos tartalmat ad (`sha256sum -c` a baseline manifestre mind OK); az új manifest 223 sora mind OK; a `module.wasm` sora változatlan | ORCH_MEASURED |
| Védett fájlok | `module.wasm`, `project.yaml`, `correspondence.go`, `testdata/vcn-v1`, séma/go fájlok bit-azonosak `04c2482`-vel; a production `Observe` függvény bit-azonos | ORCH_MEASURED |
| Q3 ágazati lefedettség | nincs eszköz a builder image-ben | NOT MEASURED |

## Túlélő mutánsok (őszintén)
- **S3-6** (nem JSON törzs elfogadva) és **S3-7** (üres id elfogadva): a teszt nem ölte meg őket.
- Próbával **kimenet-ekvivalensnek** bizonyultak: az eredmény ugyanúgy `failed`, ugyanaz az osztály, ugyanaz a "do NOT retry" üzenet. Csak a diagnosztikai részlet szövege különbözik (`the response body carries no non-empty "id"` vs. `the id "" is not of the form …`).
- A részlet-szöveg nincs aszertálva. **Kis, körülhatárolt tesztrés, nem biztonsági rés.** Opcionális megerősítés: al-esetenként a részlet-szöveg ellenőrzése.
- Két korábbi mutáns (S3-1, S3-6 első formája) nem fordult le, ezeket **nem számoltuk** (nem a teszt ölte meg őket); javított alakban újrafuttattuk.

## Ismert korlátok
- A `module/module.wasm` és a `project.yaml` buildHash **elavult** a változás után, amíg a tulajdonos újra nem építi és nem írja alá. Ezt a commit nem végzi el.
- A CI-t nem futtattuk. A mérés egy lokális scratch másolaton történt.
- A `MANIFEST.sha256` újragenerálása egy már korábban sorrendből kiesett sort (`docs/design/forms-integration-direction.md`, azonos hash) a helyére tett.
- Független (nem az orchestrátor által írt/mért) review még nem történt.

## Folyamat-tanulságok
- A `_wasm_test.go` fájlnév GOARCH=wasm implicit megszorítás: a teszt sosem futott. Egy zöld `go test` nem bizonyította a kívánt tesztek lefutását.
- A külső figyelő hamis pozitívja (ártalmatlan `rm`) és a receipt-kapu (azonos nonce két addendum-verzióban) a figyelő saját QA-hibái.
- A hook-hiba külön issue: `cic-factory-core#93`.
