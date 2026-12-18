# WP-4 #1 — `authored_absent`: tulajdonosi döntés (2026-12-02)

Forrás: a tulajdonos 2026-12-02-i döntése az előterjesztés (`wp4-authored-absent-brief.md`) olvasása után. A mérések az előterjesztésben vannak.

## Döntés

**Dokumentumszintű reprezentáció** (a brief 2. opciója). A jelölő **dokumentumnyelvtani elem**, nem a ManagedEntity konfigurációs mezője: a Forms nyelvtana elkülöníti a séma által deklarált értékektől.

```
cidr_block: 10.0.0.0/16

authored_absent:
  - dns_label
  - tags
```

- A fenntartott név (`authored_absent`) csak explicit szerződés alapján használható; egy séma nem deklarálhat ilyen nevű mezőt.
- A jelölő nem tiltás, nem törlési szándék, nem `observed_absent`, nem explicit `null`. **Automatikus törlési vagy végrehajtási szemantika nem vezethető le belőle.**
- A puszta mezőkihagyás változatlanul „nem deklarált".

## Kötelező ellenpróbák (acceptance)

| Eset | Elvárt eredmény |
|---|---|
| Opcionális mező explicit hiánya | ACCEPT |
| Kötelező mező explicit hiánya | REFUSE |
| Ugyanaz a mező értékkel és hiányjelölővel | REFUSE |
| Ismeretlen mező hiányjelölője | REFUSE |
| Ismétlődő hiányjelölő | REFUSE |
| Egyszerű mezőkihagyás | Undeclared (nem `authored_absent`) |
| Hiányjelölőből automatikus törlési szándék | Tilos |
| Defaulttal rendelkező mező explicit hiánya | REFUSE (lásd alább) |

Minden negatív esetnél mérni kell, hogy a kapu tud-e bukni (kontroll-mutáció).

## A defaulttal rendelkező mező (a meglévő szerződésből levezetve)

Az ADR 0003 3. szabálya: a default **csak az Absent** állapotra alkalmazódik (nem `null`-ra, nem üres értékre). A 7. szabály: a szerzői állítást a default nem írja át. A deklarált hiányra defaulttal rendelkező mezőn **a szerződésnek nincs szabálya**: ha a default alkalmazódna, a szerző kifejezett állítását írná felül, ha nem, egy új szemantikát vezetnénk be.

Levezetés: fail-closed, **REFUSE**, amíg egy ADR 0003 kiegészítés nem ad értelmet neki. Érintett példa a PoC-ban: a `subnet` `public_access` mezője (default `false`, `schema_default` provenance). Ez a levezetés a szerződés hallgatásából következik, nem döntésből; a tulajdonos felülírhatja.

## Következmények

- Az `expected_keys` levezetése: *kötelező + írt + defaultolt + explicit hiány*, nem a séma összes neve.
- A megvalósítás a WP-4 C és D csomag része (külön belépési pont a kulcsolt lista anyagosításához); a `MaterializeFlat` történeti szerződése változatlan.
- Az Engine `try_new` pontos halmazt követel; a hiány átvitele az Engine specjében nyitott (UNVERIFIED).
