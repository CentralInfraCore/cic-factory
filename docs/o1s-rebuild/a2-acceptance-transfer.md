<!-- SPDX-License-Identifier: CC-BY-NC-SA-4.0 -->
# A2 (`poc-a2-release-admission-go`) — elfogadási kiegészítés az újraépített forrásra

Az eredeti job evidence-e, review-ja és `done` rekordja **változatlan**. Ez a lap mellé készült.

## Tulajdonosi feltétel (2026-12-04)

Az A2 elfogadása átvihető, ha a régi és az új base és head forrásfája, valamint a változtatás tartalma azonos, és az új head releváns acceptance kapui zöldek.

## Mérés

| Feltétel | Régi | Új | Eredmény |
|---|---|---|---|
| base | `44ec7c607488728d12a0d86150a63427d83555b9` | `824f0868fabcdeb361ad1483a35269f9dff4a96d` | fa azonos: `9177cea0da84d81f48be1770542978370be3dbf0` |
| head | `7a90e9221ff3041b6819299780c13ca6c3ee026a` | `5bb190367fe265577b41f8619d1669649bcf8618` | fa azonos: `8fd6236a0595ee7470a5923952d6c76750916070` |
| `git diff --binary base head` sha256 | `52ef3c864a26084fd99e407b84726592639f0c2a9b5736ad1206792a7ff5e682` | ugyanaz | azonos |
| PR | #243 | #266 | azonos nevű 16 ellenőrzés |

A változtatás két fájl: `pkg/releaseadmission/releaseadmission_test.go` és a hozzá tartozó `.yaml`; Rust-forrást és `Cargo.lock`-ot nem érint.

#266: minden ellenőrzés sikeres vagy kihagyott. A régi #243 egyetlen eltérése a `rust` job bukása volt.

## Helyesbítés a `rust` kapuról

A lap első változata fenntartást tett a #266 `rust` zöldjére. **A fenntartás téves volt:** a futás a PR merge-eredményét ellenőrizte (`706bc64`), amelyben a `pin-project-lite` a base-ből a javított `0.2.19`. A `5bb1903` fej saját fája `0.2.17`-et tartalmaz, és önmagában a kapun bukna; a CI nem azt a fát vizsgálta, és nem is az kerül a `main`-re.

## Állapot a mérés után

- Azonossági feltételek: **teljesülnek**.
- A #266 CI ellenőrzései a PR merge-eredményén: **zöldek**, a `rust` is.

## Tulajdonosi döntés (2026-12-04)

**Az A2 elfogadása átvihető a bizonyított Go tesztelési hatókörben.** Ez nem igazolja a Rust ellátásilánc-kapu teljesülését. (A döntés a fenti, azóta helyesbített fenntartás ismeretében született; a feltételei változatlanul érvényesek.) A #266 `main` integrációja előtt a javított függőségű baseline-t be kell olvasztani, és minden releváns kaput újra kell futtatni; a `rust` kapu tényleges teljesülése nem hagyható ki. A teljes A2 job újrafuttatása nem szükséges.

| Állítás | |
|---|---|
| az A2 eredeti szakmai eredménye érvényes | igen |
| az elfogadás átvihető az azonos tartalmú commitra | igen |
| az új ág minden integrációs kapuja bizonyítottan teljesül | a döntéskor a téves fenntartás miatt „nem” volt; a #266 merge-feltétele a javított baseline-nal egyesített fejen futó kapuk |
