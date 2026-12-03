# ProofTrace additív hordozó — implementációs előkészítés és az aláírási határ döntési előterjesztése

Állapot: 2026-12-03. Alap: Relay `592bd2a`, `core/cabinet/prooftrace_v2.go`, `cmd/relay/trace_v2_source.go` (olvasva). A meglévő szemantika nem változik; ez a dokumentum nem ír kódot a Relay trace-útvonalán.

## Mért/olvasott tény (a kódból)
- `ProofStepV2.References` = `execution_context` (digest), `authorization_decision` (opcionális digest), `host_interactions` (digest+count). A hivatkozott rekordok a láncon kívül, **sidecar fájlokban** élnek: `<chain>.decisions.json`, `.contexts.json`, `.interactions.json` (`persist`, `trace_v2_source.go:288-343`).
- A lánc-bájtok (`ChainBytesV2`) az `authorization_decision` digestjét tartalmazzák (`prooftrace_v2.go:350-356`), tehát egy opcionális hivatkozás **belép a hash-tartományba**, ha jelen van.
- A rekorder-kulcs csak akkor ír `<chain>.persistence.json` + `<chain>.attestation.json`-t, ha a `persist` sikeres (`traceSink`).
- **Nem olvastam:** hogy az attestation mely fájlokra/digestekre terjed ki (a sidecarokra igen-e); ez a döntés előfeltétele (lásd C opció).

## Javasolt hordozó (A — nincs hash-tartomány-változás)
Új sidecar: `<chain>.conformance.json` = `{ "<binding_digest>": <kötési rekord> , … }`, a `.decisions.json` mintájára; `persist` ír hozzá (additív, `omitempty` jellegű: nincs fájl, ha nincs kötés). Hozzárendelés: a kötési rekord `step_ref = {chain_hash, step_index, execution_context_digest}`; az ellenőrző a lánc `execution_context` digestjével veti össze. A chain-bájtok, az `ArtifactV2` mezői, a validátor és a `V2_*` kódok **változatlanok**.
- Ára: a sidecar **nem** része a lánc-hashnek; a lánc nem bizonyítja, hogy a rekord hozzá tartozik, csak az `execution_context` egyezés + a rekord saját `binding_digest`-je.

## Az aláírási határ — döntési előterjesztés (tulajdonosi döntés kell)
| Opció | Mit ad | Ára / hatás |
|---|---|---|
| A. sidecar, láncon kívül, aláíratlan | additív, nulla hash-hatás | a kötés manipulálható a lánc-hash megsértése nélkül; csak a rekord belső digestjei védenek |
| B. új opcionális step-hivatkozás `conformance_binding` a lánc-bájtokban | a lánc hash-kötött; manipuláció kimutatható | **wire-változás**: régi ellenőrző a jelenlévő sort nem ismeri → eltérő hash; új `chain_version` vagy "csak ha jelen" szabály kell; ez a Wire V2 freeze HOLD-ba ütközik |
| C. sidecar + az attestation kiterjesztése a sidecar digestjére | aláírt, de a lánc-hash változatlan | az attestation formátum bővül (olvasatlan); a rekorder-kulcs szerepe nő |
Javaslat (ítélet, nem mért): **A most** (előkészítés és mérés), **C** mint a következő döntés, B csak a Wire V2 freeze után. Nem javasolom B-t addig, amíg a freeze HOLD.

## Implementációs előkészítés (feature ág, GO; nem indult)
1. `core/cabinet`-ben **nem** nyúlunk típushoz; új csomag `pkg/conformancetrace` a sidecar (de)szerializálásához és ellenőrzéséhez (rekord ↔ lánc `execution_context` ↔ `binding_digest` újraszámolás).
2. `traceSource.persist` bővítése egy opcionális forrással (`ConformanceSource` interfész, alapértelmezés nil → fájl nem íródik) — minden meglévő teszt változatlan marad; ezt negatív teszt rögzíti (nil forrás → a kimeneti fájlkészlet bájtazonos a mostanival).
3. Negatív tesztek: idegen `execution_context`, módosított rekord, hiányzó sidecar, más lánchoz tartozó rekord.
4. Előfeltétel: a kötési-rekord Go-implementáció (forkban készül) és az attestation hatókörének felmérése (C).
