# WP-4 — Üres lista és kihagyott lista kiértékelése (finding)

Állapot: 2026-12-02. **Finding; az Engine normatív szerződését nem változtatja.** Forms #180 `94be0b5`, Engine `109d3e2`.

## A kérdés

A Forms az 1b-alakban megkülönbözteti: a kihagyott opcionális lista **nincs az objektumban** (nem deklarált); az explicit üres lista (`routes: []`)
**mező üres sorozattal** (shared eset: `keyed.explicit-empty-list-is-a-field-with-no-elements`). Az Engine ítéletében ez a különbség eltűnhet-e?

## Mérés és kontroll

- Pozitív kontroll: az üres lista mező mindkét nyelven megjelenik az objektumban és az `expected_paths`-ban.
- Negatív kontroll: ha egy mutáns eldobja az üres listát, a shared eset és a mezőszintű teljesség-ellenpróba mindkét nyelven bukik (mért: Go mutáns, Rust mutáns).
- A korábban jelentett `items.is_empty()` „túlélő" mutáns **nem volt túlélő**: a mutáció nem alkalmazódott (a minta nincs a forrásban), a mérőszkript 0 jelet írt ki. Az
  `authored_absent` marker üres-sorozat ellenőrzése (`Value::Seq(items) if !items.is_empty()`) mérten **elbukik** `if true`-ra (`refused.authored-absent-empty-sequence`).

## Az Engine-oldali ítélet (MÉRT, `cic-primitive-eval` `109d3e2`, Protocol 2, séma: `type` skalár + `routes` kulcsolt lista)

| Intent | Megfigyelt | Ítélet |
|---|---|---|
| `routes: []` | `routes: []` | CONFORMANT |
| `routes` kihagyva | `routes: []` | CONFORMANT |
| `routes: []` | `routes` kihagyva | CONFORMANT |
| `routes` kihagyva | `routes` kihagyva | CONFORMANT |
| `routes: []` | 1 megfigyelt elem | DRIFT (`$.routes[{to="a"}].via`: NOT_COMPARABLE) |
| `routes` kihagyva | 1 megfigyelt elem | DRIFT (ugyanaz) |

**Az Engine az explicit üres listát és a kihagyott listát azonosan értékeli**, minden megfigyelési párosításban. A Forms megkülönbözteti őket (az objektumban és a
digestben), az Engine ítéletében a különbség nem látszik. Ez külön szemantikai finding. Hogy ez hiba, vagy az üres lista szándékos jelentése („szándékosan üres") az
Engine ítéletén kívül él, az **tulajdonosi/szerződési kérdés**; az Engine normatív szerződését nem módosítom.

## Teendő

Döntés kell: kell-e, hogy az üres lista az Engine ítéletében is „szándékosan üres" állítás legyen (akkor Engine-szerződés-változás), vagy az üres lista egyenértékű a kihagyással
(akkor a Forms-oldali megkülönböztetés a digestben marad, ítéleti hatás nélkül). Addig mindkét viselkedés mért és dokumentált.
