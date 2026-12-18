# WP-4 — A receipt-ellenőrzés felelősségi határa: Engine, Forms-verifier, Relay/ProofTrace (finding)

Állapot: 2026-12-02. **Finding; nem normatív módosítás.** Az Engine szerződését ez a dokumentum nem változtatja. Mérési alap: Forms #180
`94be0b5` (a keyed receipt Go és Rust), Engine `109d3e2` (az egységes acceptance-head, `integration/wp3-acceptance`, PR #73),
harness: `tools/p5/engine-keyed-go` a Forms-ban.

## 1. A kérdés

Az 1b-döntés szerint a materializált objektum felső szintű mezőnevekkel és lista-értékekkel dolgozik. A lista mező provenance-e `authored`,
a lista **elemeinek** schema-defaultja (pl. `metric: 100`) ezért nem kerülhet az Engine receipt `applied_defaults` listájába: az Engine
verifier (`engine/src/receipt.rs`, `check_entry`) az `applied_defaults` útvonalat egy **objektum-kulcshoz** köti, megköveteli, hogy a
kötött mező provenance-e `schema_default` legyen, és hogy a mező **teljes** értékének digestje egyezzen. Elem-szintű evidence-et a
zárt receipt-alak nem hordoz.

## 2. Mit mértem a valódi Engine-en (nem következtetés)

| Állítás | Eredmény |
|---|---|
| Az Engine elfogadja a hét elfogadott eset motor-formájú receiptjét (az authored-absent mezővel együtt, `Authored(None)`) | igen, 7/7 |
| Az Engine elutasítja a másik objektum receiptjét | igen, `R-RECEIPT-BINDS-INPUT` (a bemenet-kötést ellenőrzi először) |
| Az Engine elutasítja a másik objektum digestjét a saját receiptben | igen, `R-RECEIPT-BINDS-OUTPUT` |
| Megváltoztatott input-/output-digest, kivett felső szintű default-bejegyzés | igen, a saját kódjával és szabályával (összesen 34 elutasítás) |
| **Az elem-szintű default-evidence kiesését az Engine észreveszi** | **nem**: 3 eset hordoz elem-evidence-et, az Engine mindhárom receiptet evidence nélkül is elfogadja |

Az utolsó sor nem hiba az Engine-ben: az Engine receipt-alakja ezt nem tartalmazza. Ez a határ pontos helye.

## 3. A három szereplő

| Szereplő | Mit ellenőriz | Mit **nem** |
|---|---|---|
| **Engine** (`receipt.Verify`) | a receipt alakja, az input- és output-digest kötés, a felső szintű `applied_defaults` tagság, érték, sorrend | az elem-szintű evidence-et; azt, hogy a szerző mit írt |
| **Forms-verifier** (`VerifyKeyedReceipt` / `verify_keyed_receipt`) | az elem-evidence teljességét és helyességét a **sémából és a szerzői dokumentumból újraszámolva**; az objektumhoz (output digest) és a receipthez (receipt digest) kötést | nem Engine-oldali bizonyítás: aki nem birtokolja a sémát és a szerzői bemenetet, nem tudja ismételni |
| **Relay / ProofTrace** | az `integration/o1` fejen (`44ec7c6`) a materialization receiptre nincs fogyasztó (grep: `applied_defaults`, `receipt.Verify`, `RECEIPT-BINDS` nulla találat; **korlátos keresés**, nem teljes audit) | a határ itt **concept**: az Engine `RECEIPT-SCHEMA.md` maga mondja, hogy az aláírás a receiptet burkoló, digesttel kötött testvér-artifact (`SignedReceiptEnvelope`), nem a receipt mezője |

## 4. Állítások, amelyeket **nem** teszek

- Nem állítom, hogy az Engine bizonyítja az elem-evidence teljességét. Ezt a Forms-oldali újraszámolás ellenőrzi, és így is nevezem.
- Nem állítom, hogy az Engine-nek **minden** provenance evidence-et ellenőriznie kell; ez nem automatikus követelmény. A teljes acceptance-hez
  viszont az evidence **teljessége és az objektumhoz kötése** kötelező, és ez ma Forms-oldali ellenőrzéssel teljesül (negatív esetekkel,
  Go és Rust: másik objektum receiptje, másik objektum evidence-e, másik receipt evidence-e, hiányzó/extra/hibás értékű/rossz sorrendű bejegyzés, módosított szöveg).
- Nem állítom, hogy a kötés önmagában kriptográfiailag zárt: az evidence a receipt digestjére mutat, de a zárt Engine-receipt nem tud az evidence-re. Egy másik,
  belsőleg konzisztens evidence ugyanarra a párra csak azért bukik, mert a verifier a sémát és a szerzői bemenetet birtokolja.

## 5. Opciók (döntés a tulajdonosé; nem hajtom végre)

| | Opció | Ára |
|---|---|---|
| a | marad a testvér-artifact, Forms-oldali újraszámolás | nincs Engine-változás; az evidence kiesését csak a Forms-verifier látja |
| b | az Engine receipt kap útvonal-címzett evidence-formát (elem-szintű `applied_defaults` útvonal, amely nem objektum-kulcshoz kötött) | normatív Engine-változás, új receipt-séma verzió, mindkét nyelv; az Engine verifier `check_entry`-je átíródik |
| c | a receipt digest kerül az evidence-be **és** az evidence digest egy aláírt burkolóba (`SignedReceiptEnvelope`) | a Relay/ProofTrace-oldali burkoló még concept |

**Javaslat (ítélet):** a) most, b) külön Engine-oldali döntésként, ha a Relay ténylegesen fogyasztja az evidence-et.

## 6. Háromszintű státusz

- implemented: Forms keyed receipt Go és Rust, bájtazonos (`testdata/p5/receipt-keyed-golden.json`); az Engine-oldali mérés (`engine-keyed-go`).
- scaffold: `l2-engine` CI-kapu (a #180 fején fut; az eredményt lásd a PR-ban).
- concept: evidence az Engine receiptben (b), aláírt burkoló (c), Relay-fogyasztó.
