# WP-4 C/D — a kulcsolt lista objektum-alakja és az üres lista (döntési előterjesztés)

Állapot: 2026-12-02. **Nyitott; ez az előterjesztés nem dönt.** Kiváltó mérés: a Forms→Engine L2 első futása a valódi Engine-binárison (`cic-primitive-eval`, a `109d3e2` fejről építve, `go build`; protokoll 2). A mérések a futtatás kimenetei, nem a kód olvasásából következtetett állítások, kivéve ahol jelölöm.

## Mit mértem

A Forms #180 (`f7e29a7`/`67029fe`) a kulcsolt listát **elem-lábú kulcsokra** bontja (`$.routes[{to="a"}].via`), a skalárt is `$.type` kulccsal. Ugyanazt az intentet két alakban adtam az Engine-nek, azonos megfigyeléssel és tervvel:

| Intent-objektum alakja | Engine-ítélet (MÉRT) |
|---|---|
| **A.** felső szintű név, a lista értéke rekordok sorozata: `{"type":"t","routes":[{"to":"a","via":"g","metric":100}]}` | `object: CONFORMANT`, minden mező `CONFORMANT` |
| **B.** a #180 kulcsai: `{"$.type":"t",'$.routes[{to="a"}].via':"g",...}` | `object: DRIFT`, minden mező `NOT_COMPARABLE` |

Ok (a kód olvasásából, `engine/src/plan_v2.rs` `resolve`/`elements_of`): az Engine az objektum-kulcsot a **felső szintű névvel** keresi (`root.get(&names[0])`), a listát az érték `Seq`-jéből olvassa. Az ADR 0006 útvonal az Engine-ben a **megfigyelési és ítélet-útvonal** (`element_path`), nem az intent-objektum kulcsa. A 2b döntés indoklása („pontosan az Engine protocol 2 megfigyelési útvonalának alakja") erre a kulcsra nem teljesül. Ugyanez a `$.name` skalár-kulcsra is: a `MaterializeFlat` csupasz nevet ad (`type`), a #180 `$.type`-ot, vagyis a két belépési pont is eltér.

**Az üres lista (MÉRT, lista-értékű alakban):**

| Eset | Ítélet |
|---|---|
| intent `routes: []`, megfigyelt `[a]` | `DRIFT` |
| intent `routes` kihagyva, megfigyelt `[a]` | `DRIFT` (azonos mezőkkel) |
| intent `[]`, megfigyelt `[]` | `CONFORMANT` |
| intent kihagyva, megfigyelt `[]` | `CONFORMANT` |

Az Engine **értékelése** nem különbözteti meg a `[]`-t a kihagyottól, de az objektum **hordozni tudja** a `routes` kulcsot üres `Seq`-szel, vagyis a kulcshalmazban (`try_new`) a különbség látszik. A #180 `empty_list` elutasítása tehát nem Engine-korlát, hanem az elem-lábú alak következménye (üres lista nem hagy lábat). Az „Engine nem tud üres listát" állításomat ezzel **visszavonom**: az Engine-oldali képesség megvan, a kulcshalmaz-szintű különbség is; amit nem mértem: a Relay/az Engine `try_new`-ja a listaértékű kulcsra a Forms oldaláról épített objektummal.

## Opciók

| | Objektum-alak | Üres lista | Elem-szintű provenance (`schema_default` egy elemmezőn) | Mit igényel |
|---|---|---|---|---|
| 1 | **Lista-értékű** (A): kulcs = felső szintű név, érték = rekordok; `expected_keys` = felső szintű nevek | `routes: []` → kulcs üres `Seq`-szel (ábrázolható) | **elvész** a digestből: egy provenance jut a listára | Forms-átírás; az elem-szintű eredet másutt kell (lásd 1b) |
| 1b | Mint 1, és az elemszintű alapértelmezések a Forms **receiptjében** (`applied`: path, rule, value_digest) | mint 1 | a receipt hordozza; **a receipt ma csak egyszegmenses útvonalat enged** (`RECEIPT_PATH_NOT_ONE_SEGMENT`), bővíteni kell | 1 + a receipt útvonal-szabályának bővítése, és az Engine receipt-verifier elfogadása (nem mértem) |
| 2 | **Elem-lábú** (B, a #180 mostani alakja) | nem ábrázolható (`empty_list` refusal marad) | megmarad | **Engine-változás**: az intent-oldali lábak összeállítása listává, vagy külön kiértékelő-objektum |
| 3 | Két artifact egymáshoz kötve: A az értékeléshez, B a provenance/capability-bizonyítékhoz | mint 1 | megmarad | a legtöbb gépezet; a kötés szerződése új tervezést kér |

## Javaslat (ítélet, nem mérés)

**1b.** Az Engine ma azt értékeli, amit az A alak ad, így nem kell Engine-változás; az üres lista ábrázolható; az `expected_keys` a felső szintű nevekből független levezetéssel adódik (a séma + az intent, ahogy a #180 mostani független levezetése is, csak egyszerűbben). Ára: az elem-szintű `schema_default` eredetet a receiptnek kell hordoznia, és ezt a receipt-szerződés bővítése nélkül nem lehet kimondani.

## Kérdések

1. A 2b döntés („az ADR 0006 útvonal a kulcs") a mérés fényében módosul-e: **felső szintű név a kulcs, lista-értékű**? (A skalárokra ez a `MaterializeFlat`-tel egyező csupasz név.)
2. Az elem-szintű provenance hordozója: a receipt (1b), vagy lemondunk róla a PoC-ban (1), vagy két artifact (3)?
3. Az `empty_list`: amíg ez nem dől el, marad a fail-closed refusal.

## Következmény a #180-ra

A #180 jelenlegi alakja (B) a Protocol 2-ben **nem értékelhető** (mért). Az `ExpectedKeys` független levezetése, a marker, a refusal-ok és a PoC-dokumentumtípus alak-függetlenek és megmaradnak; a kulcsképzés és a kulcshalmaz-levezetés az 1/1b döntés után cserélendő. A WP-4 C/D lezárása HOLD.
