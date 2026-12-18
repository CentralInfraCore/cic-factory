# WP-4c — Forms képességmátrix (network-space, subnet)

Állapotjelölés: **SPEC** (dokumentált szerződés) / **CODE** (kódban él) / **WIRED** (a Forms→Engine útvonalba bekötve) /
**PROVEN** (mért acceptance fedi). A „mért" jelölés: ebben a körben futtatott próba; „olvasott": csak forrásolvasás.

## Pinek

| Elem | Pin |
|---|---|
| Forms | `CentralInfraCore/cic-primitive-forms` ág **main**, `c183e76fdbf52788b257d48f7eda2d40c011c3b3` (a távoli fej, 2026-11-30; nincs nyitott PR) |
| Registry | `CentralInfraCore/cic-schema-registry` ág main, `3d493d591b8663cf53c74fa80664474581c91951` (friss `--depth 1` klón) |
| Engine | `CentralInfraCore/cic-primitive-engine` PR #70, `ba41861884c3efe37643ae68e2c49e57ce401979` |
| Relay | `CIC_Relay` PR #240, fej `9365c1c0dcde0f0312e6532b0dc88a7a0ea46371`, alap `integration/o1` `44ec7c6` |
| Grammar | `cic-primitives-73ae469-6a188078` (`corpus/pins.yaml`) |
| Forms Engine-pinje | `a6a06806c539882cb94f0159eb177c1b98be54c6` (`testdata/p5/engine-pin.txt`): **nem** az Engine #70 feje; a migráció HOLD |

## A két objektum tényleges mezői (mért: `CompileSchema` mind a 4 fájlra sikeres)

Vizsgált fájlok: `general/network/{network-space,subnet}/*.yaml` és `providers/oracle-cloud/network/{network-space,subnet}/*.yaml`.
A `general` és a `provider` változat config-felülete azonos szerkezetű (7 illetve 6 mező).

| Objektum | Config-mező | Forma | Opcionális | Default |
|---|---|---|---|---|
| network-space | cidr_block | scalar string | nem | – |
| network-space | secondary_cidr_blocks | **kulcsolt lista** (kulcs: `cidr`) | igen | – |
| network-space | ipv6_enabled, dns_support_enabled, dns_hostnames_enabled | scalar boolean | igen | – |
| network-space | dns_label | scalar string | igen | – |
| network-space | tags | **kulcsolt lista** (kulcs: `key`, érték: `value`) | igen | – |
| subnet | network_space_ref, cidr_block | scalar string | nem | – |
| subnet | availability_zone, dns_label | scalar string | igen | – |
| subnet | public_access | scalar boolean | igen | **false** |
| subnet | tags | **kulcsolt lista** (`key`, `value`) | igen | – |

State-oldal (nem intent; a Forms `CompileSchema` a `state_surface`-t elutasítja, `SURFACE_UNSUPPORTED`): `lifecycle_state`
(enum), `ipv6_cidr_blocks` (**set**), `subnet_count` / `available_ip_count` (integer, `operational`).

## Mátrix

| Képesség | PoC-ban szükséges | Jelenlegi Forms-támogatás | Hiányzó implementáció | Normatív szerződés | Acceptance feltétel | SPEC/CODE/WIRED/PROVEN |
|---|---|---|---|---|---|---|
| scalar (string, boolean, integer) | **igen** | Parse + Validate + MaterializeFlat, Go és Rust (olvasott; Go mért) | numerikus profil (WP-4b): int64-ig elfogad, a profil ±(2^53−1) | ADR 0003, ADR 0014; Engine MATERIALIZATION-SPEC | scalar-pozitív és profilhatár-vektorok Go/Rust/Engine | S: igen / C: igen / W: nem / P: részben (Forms korpusz, nem Engine-nel) |
| composite (felső szintű) | nem (egyik sémában sincs) | MaterializeFlat: `not_flat` | nincs szükség | ADR 0014 | negatív: `not_flat` marad | S: igen / C: igen (elutasítás) / W: n/a / P: igen (korpusz `nested`) |
| composite mint lista-elem | **igen** (a `tags` elem `{key,value}`) | séma-szinten fordul (mért); az elemidentitás (`PathOf`) a 60 Engine-vektorból 56-on egyezik (Forms #175) | elem-szintű anyagosítás | ADR 0006, cic-elemid/1 | elem-identitás és mezők a kimenetben | S: részben / C: részben (identitás igen, anyagosítás nem) / W: nem / P: identitás igen (#175) |
| keyed list | **igen** (`tags`, `secondary_cidr_blocks`) | `CompileSchema` sikeres (shape=5); **`MaterializeFlat` mindkét objektumot `not_flat` okkal elutasítja** (mért) | kulcsolt-lista anyagosítás: elemidentitás, rendezetlen elem-sorrend, duplikátum-elutasítás | ADR 0006, `cic-elemid/1` (Engine `docs/ELEMENT-IDENTITY.md`) | WP-4d vektorok, sorrend-invariancia | S: igen / C: **nem** / W: nem / P: nem |
| ordered list | nem (a két sémában nincs kulcs nélküli lista) | MaterializeFlat: `not_flat` | nincs szükség | ADR 0014 | negatív: fail-closed marad | S: igen / C: igen (elutasítás) / W: n/a / P: igen |
| set | csak state-oldalon (`ipv6_cidr_blocks`), intent-oldalon **nem** | MaterializeFlat: `set` (decision H: a sorrend nem eldöntött) | nincs szükség az intent-oldalon | ADR 0014 H | negatív: `set` marad | S: igen / C: igen (elutasítás) / W: n/a / P: igen |
| nested collection | nem | `not_flat` | nincs szükség | – | negatív marad | S: igen / C: igen (elutasítás) / W: n/a / P: igen |
| optional field | **igen** (a mezők többsége) | a *nem írt, default nélküli* opcionális mezőt `omitted_optional` okkal elutasítja (olvasott `materialize.go`) | **authored-absent reprezentáció (WP-4e)**: enélkül a tipikus dokumentum (pl. `tags` és `availability_zone` nélkül) nem anyagosítható | Engine MATERIALIZATION-SPEC (a reprezentáció **nyitott**) | WP-4e vektorok | S: **nyitott** / C: elutasítás / W: nem / P: nem |
| default | **igen** (`public_access: false`) | `ApplyDefaults`, `schema_default` provenance (olvasott) | – | ADR 0011 | default-pozitív, provenance a kimenetben | S: igen / C: igen / W: nem / P: Forms-korpuszban igen |
| derived value | nem az intent-oldalon (`available_ip_count`, `subnet_count` state-oldali) | Forms provenance-e: csak `authored` és `schema_default`; az Engine spec `derived`-et is ismer | PoC-hoz nincs szükség | Engine MATERIALIZATION-SPEC | – | S: igen (Engine) / C: nem (Forms) / W: n/a / P: n/a |

## Kulcsmegállapítások

1. **Mind a négy valódi séma fordul, de egyiket sem lehet anyagosítani**: a `MaterializeFlat` a `tags` illetve a
   `secondary_cidr_blocks` mezőn `not_flat`-tal áll meg (mért, `CompileSchema` + `MaterializeFlat`, lásd
   `wp4-contract-review.md` 3. szakasz). A fő blokkoló a kulcsolt lista anyagosítása; ez Forms-oldali munka, a Relay-oldali
   újraimplementálás tiltott.
2. A második blokkoló az **authored-absent** (opcionális, default nélküli, nem írt mező): a Forms ma elutasít, az Engine spec
   a reprezentációt nyitva hagyja. Tulajdonosi döntés kell.
3. A séma `capability:` attribútuma (`tagging`, `ipv6`, `dns_label`, `secondary_cidr`, `dns_toggles`) **másik fogalom**, mint az
   Engine `capability` enumja (`implemented`/`not_implemented`/`deprecated`). Névütközés; lásd WP-4h.
