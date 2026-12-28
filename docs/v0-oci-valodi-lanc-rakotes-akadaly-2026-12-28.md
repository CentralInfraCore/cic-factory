# v0 valódi OCI — a futás rákötése a valódi 2027-es láncra: mért akadály (2026-12-28)

Állapot: **megállva a rákötés előtt, semmi nem módosult** (Relay-fa, pinek, registry, OCI, Vault). Okok: a GO 1. pontja a három `-src2027` sémára és az aktív policy-ra kötné a futást, "szintetikus bizalomra visszaesés nélkül"; a mért kód ehhez több, külön aláírást igénylő elemet kér, mint a három séma.

## Mért, a kódból
- `pkg/o1verify/materialization.go` (`judgeCorrespondence`): a manifest által nevezett **correspondence-nek** aláírt release-nek kell lennie, amit ugyanaz a registry-policy befogad; különben `CORRESPONDENCE_RELEASE_REFUSED`. A 2026-12-17-i mérés (`poc-m3-2026-12-17/correspondence-signed/README.md`) ezt aláíratlan tervezettel igazolta (NOT_ACCEPTED).
- `scripts/demo_kind_vectors.py`: a Subnet sémát a `src2026` kiadásból, az Instance sémát az aláíratlan munkapéldányból veszi, a VCN sémát a Relay `testdata`-ból, és **mindet szintetikus aláírókkal újraírja**; a policy `acceptance.r.policy()` (szintetikus). A correspondence-ek a Relay `pkg/materialization/testdata/demo-kinds/` saját fájljai, **nem azonosak** a registry `*.correspondence.yaml` munkapéldányaival.
- A primitives release record külön operátori policy alatt áll (`--primitive-release-policy`). A `cic-primitives` `primitives/@v0.2.1` release szerzői tanúsítványa **2026-12-31 13:22:59 UTC-kor jár le** (2026-os lánc).

## Mi hiányzik a teljes rákötéshez (mind aláírás vagy a pinelt fa változása)
| elem | állapot |
|---|---|
| 3 séma `-src2027` | KÉSZ, mergelve, az aktív policy befogadja |
| 3 correspondence release (VCN, Subnet, Instance) 2027-es lánccal | **nincs**; a registry munkapéldányok (`network-space` `e4b0bdb5…`, `subnet` `6f375bc1…`, `compute-resource` `710e5b37…`) aláíratlanok, és a demó nem ezeket használja |
| primitives release 2027-es lánccal | **nincs**; `v0.2.1` 2026-os, 3 napon belül lejár |
| vector-író módosítása (valódi bájtok, valódi policy) | **nincs**; a pinelt Relay-fa módosítása, új ágon/új pinnel |
| intent, manifest-aláíró, trust bundle, modul-aláíró | szintetikus maradna (elfogadott korlát, M1 elv) |

## Döntési lehetőségek
A. **Teljes rákötés:** a fentiek mind (3 correspondence release + 1 primitives release aláírása digest-kötött GO-kkal, vector-író módosítás új pinnel, újramérés). Ez a PKI/release-szál újranyitása.
B. **Az M1/M3 elv szerinti szétválasztás:** a valódi OCI-futás a mért demó-bizalmon (szintetikus materializáció), a valódi láncú sémabefogadás külön, offline mérve (készen, mergelve). Ez a "szintetikus bizalomra visszaesés", amit a GO kizárt, ezért csak kifejezett jóváhagyással.
C. **Csak az OCI-oldal:** a meglévő VCN valódi megfigyelése/adoptálása az M3-ban elfogadott bizalmi szétválasztással (read-only), a rákötést később.
