# ComputeResourceOracleCloud v0.1.0 — 2027-es aláírt séma-release (2026-12-27)

**Állapot:** helyi, aláírt commit a registry `release/compute-resource-oracle-cloud-v0.1.0-src2027` ágán (`a10e03063bdfeaec01955b3274e8ba00af2af9a9`, alap `origin/main` `0bd728f4`). **Push, PR, merge nincs.**

| elem | érték |
|---|---|
| forrás (munkapéldány) | `compute-resource.yaml` sha256 `16987a25cbc669c635600dece8ec758f7164f466a70512e4ed42b115224a2979` (a `main`-nel bájtra azonos) |
| aláírás előtti jelölt | sha256 `168cb70751556e104c3a06d247fc69439c1d97caf62aaff3cfb69bc212f80179`; a munkapéldánytól két sorban tér el (`v0.1.dev` → `v0.1.0`) és nincs fejléc-megjegyzés |
| aláírt fájl | `compute-resource.v0.1.0-src2027.yaml` (másolat itt), sha256 `368e82598fca673b96c50b3ed1ddb3caab4a2093fcc9e8ffb5af436dd32bcddf` |
| aláírás | `tools.registry_sign`: szerzői Vault Transit (2027-es kulcs, tanúsítvány `fb63fa66…`, lejár 2027-12-30) + CIC Source CA 2027 ellenjegyzés |
| gyökér | beágyazott gyökér = a pinelt 2027-es gyökér (`45:0B:7A:9D…D8:55`) |
| `vault-mtls-client` | forrásból újrafordítva (Go 1.26.9, stdlib), nem a commitolt bináris |

## Mérések
- `verify_release_signature` OK; egy bájt módosítása után elutasítva.
- Registry: 424 teszt zöld, `registry_validate` OK, `generate_latest --check` OK (az aláírt fájllal).
- Commit: `chain-check` a 2027-es pinekkel GO.
- **Relay `pkg/registryrelease.Verify` (változatlan), `Current` mód, a 2027-es policy-val (`registry-trust-policy-2027.json`):** elfogadva most és 2027-06-01-én; elutasítva 2028-01-02-n (`CHAIN_NOT_ANCHORED`, `SIGNER_NOT_AUTHORIZED`); a 2026-os policy-val elutasítva; módosított fájl elutasítva (`BUILD_HASH_MISMATCH`, `SIGNATURE_INVALID`). A mérőteszt a Relay-fát nem módosította (overlay).

## Korlátok
A policy-t én írtam a helyi `EEC` nyilvános tanúsítványaiból; az ujjlenyomatot a tulajdonos erősítse meg más forrásból (gyökér `450b7a9d…`). Visszavonási lista üres. A 2027-es policy aktiválása egy Relay-példányba külön lépés. A correspondence marad aláíratlan.
