# Külső review az `f25aca5` fején: CONDITIONAL GO, két lelet

Rekord; nincs commitolva a Factory repóban. A modul-klón érintetlen (HEAD `f25aca5`, tiszta). Semmi nem lett pusholva a review után.

## 1. lelet: a WASM-teszt kapuja (P2, merge előtt) — IGAZOLVA, javítás kész scratchben, ALKALMAZÁSRA VÁR
- **Igazolás (ORCH_MEASURED):** a CI-naplóban (`pull_request` futás `42417849722`) a négy célzott teszt mindegyike `SKIP`, `PASS` sor 0. Explicit, de hiányzó `CIC_MODULE_WASM_PATH` mellett a régi kód `exit=0`, 3 SKIP, 0 FAIL; olvashatatlan explicit útvonalnál következetlen (az egyik teszt FAIL, a másik kettő SKIP).
- **Javítás (csak teszt-kód):** egyetlen döntési pont, `guestBinaryBytes()` a `module_loadtest_test.go`-ban; a `loadModule` és a `loadGuestWithCicFlow` ezt hívja. Explicit útvonalnál minden olvasási hiba hiba (FAIL); a változó hiányában csak a "nincs lefordítva" SKIP-el. 5 új egységteszt (`guest_binary_gate_test.go`).
- **Mérés a scratch másolaton:** explicit hiányzó útvonal: előtte `exit=0`, 3 SKIP, 0 FAIL → utána `exit=1`, 0 SKIP, 3 FAIL; explicit könyvtár-útvonal: előtte 2 SKIP + 1 FAIL → utána 3 FAIL. Friss guesttel 83 PASS / 0 FAIL / 0 SKIP; env nélkül 79 PASS / 0 FAIL / **4 SKIP** (a CI alakja változatlan). 4 helper-mutáns mind RED. `go vet`, `gofmt -s`, `staticcheck` tiszta. (Az első kísérlet feleslegessé vált `os` importon elbukott, kijavítva; az akkori számok érvénytelenek voltak.)
- **Korlát:** ez NEM teszi lefuttatottá a négy tesztet a CI-ben (ott nincs `CIC_MODULE_WASM_PATH`). Ahhoz a Makefile/CI változtatása kell (a CI jelenleg befagyasztott, csak kifejezett kérésre).
- A patch: `ref/gate-fix-for-f25aca5.patch`.

## 2. lelet: 202-es create szemantika (P2, szerződéses döntés) — MÉRT KIINDULÁS, NEM VÁLTOZTATTAM
A jelenlegi kód (`f25aca5`) kimenetei:

| Válasz | `status` | `resource_id` | `work_request_id` | üzenet |
|---|---|---|---|---|
| 200 + body id + WR header (LaunchInstance-szerű) | `accepted` | igen | igen | — |
| 202 + body id + WR header | `accepted` | igen | igen | — |
| 202 + WR header + üres törzs | **`failed`** | nincs | **megmarad** | "was created" |
| 202 + WR header + id nélküli törzs | **`failed`** | nincs | megmarad | "was created" |
| 202, nincs WR header, üres törzs | `failed` | nincs | nincs | "was created" |
| 200 + body id, nincs WR (VCN/Subnet, valós OCI) | `succeeded` | igen | — | — |

A PR előtt a 3.–5. sor `accepted`/`succeeded` lett volna. Opciók: **A'** a státusz és az osztály marad `failed/provider`, de a 202/WR esetre pontos üzenet ("elfogadva, még nincs id, ne próbáld újra, kérdezd le a Work Requestet"), contract-változás nélkül; **B** async-tudatos: 202/WR id nélkül `accepted`, nincs `resource_id`, a hívó pollol (execution-result contract-bővítés + a Poll-nak ki kell adnia a létrehozott erőforrás azonosítóját); **C** per-kind `async_create` jelző a szerződésben (A vagy B kinden). Javaslat: A' most + a `LaunchInstance` create valós OCI-mérése, B/C csak utána.

## Egyéb
- A review által is jelzett `provider-abi.md` / `steps[].resource_id` dokumentációs eltérés (F4): külön, angol, docs-only commit javasolt.
- A `relay_integration_test.go` két olvasása mindig a committolt `module.wasm`-ot használja (nem veszi figyelembe az env-változót): informatív.
