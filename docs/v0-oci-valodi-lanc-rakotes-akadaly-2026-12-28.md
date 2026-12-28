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

## Addendum (A út, 1. lépés: a correspondence-ek tartalmának vizsgálata)
Mért, csak olvasással (aláírás nem történt):
- A demó **Subnet** correspondence-e (`pkg/materialization/testdata/demo-kinds/subnet.correspondence.yaml`, `cic-provider-correspondence/3`, 595 bájt, sha256 `db7e7a8ecff2…`) egységmentes: `reference`, `direct`, `invert`, `map-records`; ez tartalmilag valódinak aláírható.
- A demó **Instance** correspondence-e (`instance.correspondence.yaml`, 2436 bájt, sha256 `3cc911dbe67a…`) a fejlécében kimondja: **"SYNTHETIC CONTRACT"**. A `cpu_cores` egy **szintetikus** arányt (1 synthetic-ocpu = 2 synthetic-core), a `memory_mb` és `disk_gb` a szimuláció GiB-állításait deklarálja; "NOT a statement about the real OCI service". Ennek valódi lánccal aláírása a szintetikus állítást valódi aláírású release-ként tüntetné fel, és a GO is kizárja a szintetikus OCPU–CPU megfeleltetés automatikus alkalmazását.
- A registry `*.correspondence.yaml` munkapéldányai **dokumentációs konvenciók** (`v0.1.dev`, "nincs meta-séma, a registry_validate nem olvassa", `rule:` kulcsokkal), **nem** a Relay által olvasott zárt `cic-provider-correspondence/N` formátum. A 12-17-i VCN correspondence `/2` formátumú, helyben aláírt, nem publikált.
Következmény: a valódi lánc rákötése a Subnetre és a VCN-re tartalmilag tisztán megoldható (a zárt formátumú fájlok aláírása), az **Instance-re nem**: ott új, valódi mértékegység-szerződés kellene (az A1 OCPU–mag viszonya a valódi OCI-n nem mért), vagy a mezők `not-reported`-nak deklarálása; mindkettő új tartalom, nem aláírás.
