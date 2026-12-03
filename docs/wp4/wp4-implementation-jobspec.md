# WP-4 — Implementációs jobspec (tervezet, HOLD)

**Állapot: HOLD.** Az implementáció, a production-pin migráció és a merge az összevont WP-4 review lezárásáig nem indulhat.
Ez a dokumentum a minimális csomagokat írja le; nem tartalmaz végrehajtási engedélyt.

## Kötelező kontextus (a checkout-identitás kérdése miatt, lásd cic-factory-core #101)

```
repository: CentralInfraCore/cic-primitive-forms
base_ref: main
base_commit: c183e76fdbf52788b257d48f7eda2d40c011c3b3   # a munka indulásakor újra ellenőrizendő a távoli fejjel
allow_main_fallback: false
engine_ref: feature/wp3b-paths (PR #70)
engine_commit: ba41861884c3efe37643ae68e2c49e57ce401979
registry_commit: 3d493d591b8663cf53c74fa80664474581c91951
```

A mezők nem a Factory jelenlegi sémájának részei (`additionalProperties: false`); a bevezetésük a #101 tárgya.

## Minimális csomagok

| Csomag | Tartalom | Függ | Acceptance |
|---|---|---|---|
| A. Numerikus profil | `cic-poc-numeric/1` ellenőrzés a materializáció belépési pontján (Go + Rust), a parse számmodellje érintetlen | – | N3, P6, közös Go/Rust/Engine vektorok |
| B. Elemidentitás | `cic-elemid/1` azonosító-függvény Go és Rust oldalon; az Engine 60 vektorának alkalmazása; permutáció-invariancia | – | N1, N2, N4, P7 |
| C. Kulcsolt lista anyagosítás | a `MaterializeFlat` helyett/mellett új belépési pont a kulcsolt listára (a `not_flat` elutasítás a többi formára marad) | B, **4e döntés** | P1–P5, N9, N10 |
| D. expected_keys elem-szinten | az elvárt elemhalmaz a kezelési szándékból, nem a kimenetből | B, C | N5, N6 |
| E. Capability admission | a hívói map helyett hitelesített, provider-binding-hez kötött capability; ellenőrizetlen → REFUSE | WP-1 | N7, N8 |

Csomag-sorrend: A és B párhuzamos; C a 4e döntés után; D C után; E a WP-1 elfogadása után.

## Nem része

Az Engine capability enumjának bővítése; a Relay-oldali újra-implementálás; új általános numerikus, canonicalization vagy
registry audit; a Forms production-pin migráció; a `network-interface` objektum.

## Tulajdonosi döntést igénylő kérdések

1. **Authored-absent reprezentációja (4e):** `provenance: authored` + hiányzó érték, külön jelölő, vagy más? Az Engine spec
   nyitva hagyja; enélkül a tipikus dokumentum nem anyagosítható.
2. **Belépési pont (4c):** a `MaterializeFlat` bővítése kulcsolt listára, vagy új, külön belépési pont (a flat szerződés
   változatlan marad)? Javaslat: külön belépési pont, mert a `not_flat` elutasítás ma szerződés.
3. **Provenance neve (4g):** `schema_default` (kódban él) vagy `default-injected` (jobspec)?
4. **Numerikus profil helye (4b):** a materializáció belépési paramétere, vagy külön admission-lépés?
5. **Capability forrása (4h):** melyik artifact hordozza a provider-bindinget, és ki hitelesít (WP-1)?
6. **A sémák `capability:` attribútuma vs az Engine capability enumja:** átnevezés a registry oldalán, vagy dokumentált
   különbség?
7. **Engine-pin sorrend:** a Forms-pin migrációja az #69/#70 merge előtt vagy után történjen?
