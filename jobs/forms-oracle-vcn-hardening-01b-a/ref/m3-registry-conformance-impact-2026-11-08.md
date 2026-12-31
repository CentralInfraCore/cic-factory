# M3 — registry-konform Execute: szerződés és teszt-hatáselemzés (2026-11-08)

Állapotosztály: ORCH_MEASURED = ezen a gépen lefuttatva; dokumentált = kódból/olvasásból.
Bázis: `devel` = `3c4c47e` (#39 mergelve). Ág: `feature/m3-registry-conformant-execute`, commit `9cd7815` (helyi, nincs pusholva).

## 1. Szerződés (a kód és a `provider-abi.md` szerint)

Az `Execute` a teljes terv minden lépésére, az első aláírás ELŐTT:

1. a műveletnév szerepel a `kind` registryjében (egyezés pontos, kis/nagybetű számít);
2. `method` és `path` BETŰRŐL BETŰRE egyezik a registry értékével (kis/nagybetű, placeholder-név, záró perjel; üres érték = eltérés);
3. eltérésnél `validation` hiba, `field_path = plan.provider_operations[i]` (az első eltérő lépés), 0 sign / 0 actuate, vegyes tervnél sem fut le az előtte álló érvényes lépés.

Sorrend: az M1 `binding.resource_id` ellenőrzés fut előbb, változatlanul; az M3 utána. Ok: a #39 tesztjei (köztük az F1-regresszió) így változtatás nélkül az M1 réteget bizonyítják, nem az M3-at.

Nem része: terv-azonosság/jóváhagyás (M4), Poll (M5), Relay-jogosultság. A `read` szerepű művelet (pl. `GetVcn`) mint terv-lépés a registry szerint érvényes marad; ez külön döntésre vár (lásd 4.).

## 2. Teszt-hatáselemzés

Dokumentált (olvasás): az `Execute`-ot hívó, regiszter-literált tartalmazó tesztek mind a registry szerinti alakot használják.

| Fájl | Literálok | Registry szerinti? |
|---|---|---|
| `contracts_test.go` | LaunchInstance POST /instances; TerminateInstance DELETE /instances/{instanceId}; UpdateInstance PUT /instances/{instanceId} | igen |
| `execute_bytes_test.go` | UpdateVcn, ChangeVcnCompartment, DeleteVcn | igen |
| `execute_create_id_test.go`, `..._guest_test.go` | CreateVcn POST /vcns; UpdateVcn | igen |
| `provider_test.go`, `relay_integration_test.go`, `module_loadtest_test.go` | UpdateVcn PUT /vcns/{vcnId} | igen |
| `binding_resource_id_test.go` (#39) | UpdateVcn; CreateVcn; a F1 esetek szándékosan eltérő útvonallal | igen / az M1 réteg előbb fut |
| `manual_real_oci_test.go` | művelet/method/path ENV-ből (opt-in, `REAL_OCI_TEST`) | a hívónak registry-konformot kell megadnia; CI-ben kihagyva |

ORCH_MEASURED: az M3 bevezetése után a TELJES meglévő teszt-készlet módosítás nélkül zöld (`go test -count=1 .`), valós WASM-os négy teszt a friss guesttel PASS. Meglévő teszt módosítása: 0.

Nem mért: a `manual_real_oci_test.go` valós OCI ellen (nincs hitelesítő adat, opt-in).

## 3. Bizonyíték

- RED a javítatlan kódon: 24 negatív alesetből 24 FAIL, egy sem ment át véletlenül; a pozitív kontrollok (a registry minden nem-read művelete a saját method/path-jával) PASS.
- GREEN: teljes készlet, gofmt/vet/staticcheck tiszta.
- Mutánsok (csak fordulók számítanak; egy nem fordult, kizárva): a névellenőrzés kikapcsolása → CSAK az „üres method+path ismeretlen névvel" esetek buknak (ez a tesztkészlet eredeti hézaga volt: ismeretlen név + üres method/path egyezett a nulla-értékű registry-bejegyzéssel; a hézagot külön teszt zárja); method-összevetés elhagyása, path-összevetés elhagyása, kis/nagybetű-érzéketlen method, hívás kicserélése üres tervre, csak az első lépés ellenőrzése → mind bukik.
- Kimondott korlát: a „registry-érték használata a terv értéke helyett" változat nem készült, mert az ellenőrzés után a két érték azonos — megfigyelhetetlen lenne; egy mechanizmus van.

## 4. Nyitott döntés

D-M3-1: a `read` szerepű registry-művelet (GetVcn…) legyen-e érvényes terv-lépés? A Plan sosem állít elő ilyet; az Observe dolga. Jelenlegi viselkedés: érvényes (a spec szerint a registry a forrás). Szigorítás egysoros és külön tesztelhető; az owner döntése.

## 5. Következő

M5 (Poll útvonal + Work Request OCID), majd M4, majd Relay. Production-integráció és WASM-release HOLD.
