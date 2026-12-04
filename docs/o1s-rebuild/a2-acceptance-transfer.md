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

## Fenntartás

A #266 `rust` zöldje nem bizonyíték: ugyanazon a fán, ugyanazzal a `cargo-deny` verzióval helyben `advisories FAILED` (visszavont `pin-project-lite 0.2.17`; lásd [`README.md`](README.md), 2. lelet). A hiba az A2 változtatásától független, a base fájában is megvan.

## Állapot a mérés után

- Azonossági feltételek: **teljesülnek**.
- Az A2 változtatásra releváns kapuk (Go tesztek, lefedettség, mutáció, Python, docgate, manifest): **zöldek**.
- A `rust` ellátásilánc-kapu ezen a fán ténylegesen **nem teljesül**.

## Tulajdonosi döntés (2026-12-04)

**Az A2 elfogadása átvihető a bizonyított Go tesztelési hatókörben.** Ez nem igazolja a Rust ellátásilánc-kapu teljesülését. A #266 `main` integrációja előtt a javított függőségű baseline-t be kell olvasztani, és minden releváns kaput újra kell futtatni; a `rust` kapu tényleges teljesülése nem hagyható ki. A teljes A2 job újrafuttatása nem szükséges.

| Állítás | |
|---|---|
| az A2 eredeti szakmai eredménye érvényes | igen |
| az elfogadás átvihető az azonos tartalmú commitra | igen |
| az új ág minden integrációs kapuja bizonyítottan teljesül | **nem** (ez a #266 merge-feltétele) |
