# WP-4 — Függőségi mátrix

| Függőség | Mire kell | Állapot (2026-11-30) | Blokkol-e |
|---|---|---|---|
| WP-3 Engine #70 (`ba41861`) | Protocol 2, `cic-elemid/1` vektorok, `cic-poc-numeric/1` | nyitott PR, a Relay #240 kapuja ezen fut | igen, az L2 acceptance pinje; merge nem szükséges |
| Rust mutációs acceptance (WP-3c) | az Engine-szerződés bizonyítottsága | **fut**, eredmény függőben | az Engine-pin végleges frissítését befolyásolhatja |
| Forms Engine-pin (`a6a0680`) | a Forms a régi Engine-vektorokra kötött | érintetlen | **igen**: a migráció HOLD, lásd lent |
| WP-1 trust és registry admission | 4h: hitelesített artifact, provider-binding | nem vizsgáltam | igen a 4h-nál |
| WP-6 Wire V2 evidence | az anyagosítás evidence-hordozása | REVIEW | a kapcsolódó acceptance-nél (lásd acceptance terv) |
| Forms `P5-ADMISSION-CONTRACT.md` | 4h kapcsolódó szerződés | létezik, nem olvastam végig | ellenőrizendő |
| Tulajdonosi döntések (alább) | 4e, 4g névválasztás, 4c belépési pont | nyitott | 4e igen |

## Sorrend

1. WP-4 tulajdonosi döntések (4e kötelező).
2. Forms-oldali minimális csomagok (`wp4-implementation-jobspec.md`): A numerikus profil, B elemidentitás, C kulcsolt lista
   anyagosítás, D expected_keys elem-szinten, E capability admission (WP-1 után).
3. Forms Engine-pin migráció: **HOLD**, külön döntés; addig az L2 acceptance a pinelt Engine #70 fejen fut, nem a Forms
   production-pinjén.

## Megjegyzés a WP-3 doksihoz

Az Engine `docs/WP3-ACCEPTANCE.md` (a #70 ágon) a Relay állapotát a `main` `86ea1ab`-ból olvasta, és a 3d.1–3d.3 sort `no`-ként
jelöli. Ez a #240-nel elavult (a protokoll 2 kapu megvan, a binding-eseteket valódi Engine-en mérjük); a doksi frissítése
Engine-oldali, külön commit, és a mutációs eredmény lezárásával együtt érdemes.
