# Kötési rekord (bound request record) — szerződéstervezet

Állapot: 2026-12-03, **tervezet** (tulajdonosi GO a szerződéstervezésre és az implementációs előkészítésre). A Relay állítja elő és tárolja; az Engine protocol 2 változatlan. A rekord **ellenőrizhető kapcsolatokat** hordoz, nem csak digesteket.

## Két logikai rész

A rekord két, külön digestelt és külön ellenőrizhető része van; a kérés előtti rész a kérés elküldése **előtt** zárul, az eredmény része a verdikt után.

### A. Bemeneti kötés (`input_binding`, a kérés előtt ellenőrzött)

| Kapcsolat | Tartalom | Ellenőrzés (újraszámolás) |
|---|---|---|
| `schema` | név, verzió, séma-digest, a registry commit | a séma bájtjaiból `BindSchemaIdentity`; a registry pin |
| `object` | az objektum `output_digest`-je és a hozzá tartozó receipt `output_digest`-je | a Forms `MaterializeKeyed` újraszámolása (a séma + szerzői dokumentum); a receipt-verifier |
| `receipt` | engine-alakú receipt digestje, az `input_digest` (szerzői dokumentum) | Engine `receipt.Verify` az objektumon és a szerzői bemeneten |
| `evidence` | az elem-evidence digestje, a hozzá kötött `output_digest` és receipt-digest | Forms `VerifyKeyedReceipt` (8 `evidence_*` ok); a verifier azonosítója és verziója a rekordban |
| `map` | `cic-object-request-map/1` | az objektumból a referencia-térképpel újraszámolt `intent` és `plan` |
| `observation` | az Oracle **nyers válaszának digestje** (`Accepted.ObservationDigest`: a pontos eredmény-bájtok sha256-ja) és az **identitás-bizonyíték**: kért resource id, kért scope, a szolgáltató által jelentett `id` és `compartmentId`, az ellenőrzés kimenete | a Relay `observation.Accept` + `Rederive` a nyers válaszból és a szabályokból; a szabályok digestje (`RulesDigest`), a levezetés digestje (`DerivationDigest`) |
| `request` | a protocol 2 kérés pontos bájtjainak sha256-ja | a kérés az `intent`+`plan` (térkép) és az `observed`+`observation` (megfigyelés) összeállítása; a bájtok digestje == a későbbi `request_digest` |

A bemeneti kötés akkor zárt, ha mind a hét kapcsolat ellenőrzött és a `request` digest a többiből újraszámolható.

### B. Eredménykötés (`result_binding`, a verdikt után)

| Kapcsolat | Tartalom | Ellenőrzés |
|---|---|---|
| `engine` | az Engine identitása és pinelt forrása (`engine.source`/commit), a bináris digestje | a `pkg/enginecli` identitás- és pin-ellenőrzése (`ENGINE_IDENTITY_MISMATCH`, `ENGINE_BINARY_NOT_PINNED`) |
| `request_digest` | az Engine válaszában | **egyenlő** az A. rész `request` digestjével (`ENGINE_DIGEST_MISMATCH` különben) |
| `verdict` | `verdict_digest`, `conformance_plan_digest`, `observation_digest` (az Engine-é) | a válasz digestjei; a `conformance_plan_digest` a kérés tervéből, az `observation_digest` a kérés observation-listájából újraszámolható |
| `binding_digest` | az `input_binding` és a `result_binding` kanonikus bájtjainak digestje | ez kerül a ProofTrace-be (lásd `prooftrace-verdict-integration-contract-draft.md`) |

## A kapcsolatok formája
Minden kapcsolat: `{kind, digest, locator, verifier:{id, version, source_pin}, outcome}`. A `locator` megmondja, hol kérhető vissza az alapbájt (objektum, receipt, evidence, nyers Oracle-válasz). Digest locator nélkül **nem** kapcsolat: nem újraszámolható.

## Elvárt elutasítások (a szerződés elfogadásának feltétele: minden esetre pozitív/negatív vektor és mérés)
| Eset | Elvárt kód |
|---|---|
| idegen receipt / evidence | Forms `evidence_receipt_object`, `evidence_object`, `evidence_receipt` |
| az Oracle-válasz identitása eltér (resource, scope, hiány) | `OBSERVATION_RESOURCE_MISMATCH`, `OBSERVATION_SCOPE_MISMATCH`, `OBSERVATION_IDENTITY_MISSING` |
| az Engine-válasz `request_digest`-je ≠ a kötött | `ENGINE_DIGEST_MISMATCH` |
| a rekord hiányos (kapcsolat vagy locator hiányzik) | **új kód** (`BOUND_RECORD_INCOMPLETE`), a szerződés definiálja |
| a `binding_digest` nem a részekből jön | **új kód** (`BOUND_RECORD_DIGEST`), a szerződés definiálja |

## Nyitott
1. Hol tárolódik a nyers Oracle-válasz és az objektum/receipt/evidence (tárolási hely, megőrzési idő): a Relay/ProofTrace döntése.
2. A rekord aláírása (ki írja alá, melyik kulccsal): a ProofTrace-integráció része.
3. Az `engine.source` mező ma az Engine válaszából jön; a bináris digestjét a Relay `BinaryNotPinned` ellenőrzése adja (a mezőt egy mérés erősítse meg).

## Go-implementáció és mért hibakódok (2026-12-03)
Relay ág `feature/wp4-request-map-bound-record` (`pkg/objreqmap`, `pkg/boundrecord`). A kód `Verify` sorrendje: teljesség → séma → objektum → receipt → evidence → térkép → megfigyelés → kérés; a bemeneti és az eredménykötés külön ellenőrizhető (`VerifyInput`, `VerifyResult`), a `binding_digest` utolsó.
Kódok (mindegyikre negatív teszt, mérve): `BOUND_RECORD_INCOMPLETE`, `BOUND_SCHEMA_MISMATCH`, `BOUND_OBJECT_MISMATCH`, `BOUND_RECEIPT_MISMATCH`, `BOUND_EVIDENCE_MISMATCH`, `BOUND_MAP_MISMATCH`, `BOUND_OBSERVATION_MISMATCH` (az alsó réteg kódja a `Cause`-ban: `OBSERVATION_RESOURCE_MISMATCH` / `_SCOPE_MISMATCH` / `_IDENTITY_MISSING`), `BOUND_OBSERVATION_COVERAGE`, `BOUND_REQUEST_MISMATCH`, `BOUND_RESULT_INPUT_MISMATCH`, `BOUND_REQUEST_DIGEST`, `BOUND_VERDICT_MISMATCH`, `BOUND_ENGINE_MISMATCH`, `BOUND_RECORD_DIGEST`.
Leletek: a Relay lefedettségi útvonala `/név`, az Engine-é `$.név`; a híd csak a felső szintű skalárokra létezik (`relayPath`). Nem újraszámolt: a Forms `output_digest`, az Engine `conformance_plan_digest`/`observation_digest` (a rekord a verifier nevével hordozza).
