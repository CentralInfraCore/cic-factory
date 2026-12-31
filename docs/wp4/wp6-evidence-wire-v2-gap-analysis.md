# WP-6 — Evidence Wire V2: szerződéses és implementációs gap analysis

Állapot: 2026-12-03. **Mérés + javaslat, nem döntés.** Minden állítás a megadott fájlra/commitra vonatkozik; ahol nem néztem meg, ott ez ki van mondva.
Nem normatív: a Wire V2 befagyasztása tulajdonosi döntés.

Vizsgált fejek: Forms #180 `ef034e4`; Engine #73 `fd11d8f` (kód `109d3e2`); Relay #241 `592bd2a`; cic-factory #100.

## 1. A kötési lánc, láncszemenként

Státusz: implemented = kódban él és teszt fedi; scaffold = kódban van, bekötetlen; concept = dokumentált, nincs runtime megfelelője.

| # | Kötés | Státusz | Alátámasztás | Hol szakad |
|---|---|---|---|---|
| L1 | szerzői dokumentum + séma → kulcsolt objektum, `output_digest` | implemented (Forms #180, nincs mergelve) | `go/materialize_keyed.go`, `rust/src/materialize_keyed.rs`; CI zöld `ef034e4`-en | – |
| L2 | objektum → engine-alakú receipt (`input_digest`, `output_digest`, skalár defaultok) | implemented | `go/receipt_keyed.go`; Engine `receipt.Parse/Verify` L2-kapuban futtatva (`l2-engine.yml`) | – |
| L3 | elem-szintű provenance (list-elem mezők schema defaultja) → evidence | implemented, **csak Forms-oldali újraszámolással** | `VerifyKeyedReceipt` (8 `evidence_*` ok) | az Engine receipt-verifierje nem tudja hordozni (`engine/src/receipt.rs`); az evidence a receipthez csak a Forms digestjén át kötött |
| L4 | receipt/objektum → Engine eval kérés | **concept** | `go/evalcli/v2.go` (`requestWireV2`): nincs `intent_receipt`, `expected_keys`, `capability`, `authored_absent`, `schema_default`; `docs/EVAL-CLI.md`: „Not the Wire V2 freeze" | a kérés és az objektum/receipt között nincs kriptográfiai kötés |
| L5 | kérés → verdikt | implemented | a válasz `request_digest`, `verdict_digest`, `conformance_plan_digest`, `observation_digest`; Go/Rust bájtazonos vektorokkal | a verdikt nem hivatkozik az objektum/receipt digestjére (csak a kérés digestjére) |
| L6 | megfigyelés (observation) → kérés | implemented komponensként, **scaffold** a futásidőben | Relay `pkg/observation`, `pkg/realization`; `pkg/enginecli` Client | a `pkg/enginecli`-nek nincs nem-teszt importálója (grep, `592bd2a`): a Relay futásidő nem hívja az Engine-t |
| L7 | verdikt → ProofTrace / audit | **concept** | Relay `cmd/relay/trace_v2_source.go` (a fájl szerződés-kommentje szerint) a végrehajtott modul azonosságát, a host-interakciókat, az engedélyezési rekordot és a végrehajtási kontextus digestjét adja; **Engine-verdiktet, objektum-, receipt-, evidence- vagy observation-digestet nem hordoz**. Az Engine szerződése szerint (`INTEGRATION-CONTRACT.md:115`) a verdikt aláírása/tárolása nem az Engine dolga | a verdikt → ProofTrace híd nincs; a ProofTrace ma a modul-végrehajtást bizonyítja, nem a konformanciát (a `ExecutedIdentityV2` struktúra mezőit nem olvastam végig) |
| L8 | Forms → Relay | **nincs** | a Relay kódban nincs Forms-hivatkozás (csak doksi és `scripts/poc-baseline.env`) | a híd teljesen hiányzik |

Bridge detector: a modell létezik (Forms L1–L3, Engine L5), de az implementációs híd itt szakad meg: **L4** (a wire nem hordozza az objektum/receipt kötését), **L6** (Relay nem hívja az Engine-t futásidőben) és **L8** (nincs Forms→Relay).

## 2. Gap-lista (döntésre és implementációra)

| Gap | Tartalom | Típus |
|---|---|---|
| G1 | A Wire V2 mezői (`capability`, `authored_absent`, `schema_default`, `derived`, `expected_keys`, `intent_receipt`) nincsenek befagyasztva; az Engine protocol 2 ezeket nem hordozza | tulajdonosi döntés: forma + protokollszám |
| G2 | Az objektum/receipt kötése a kéréshez és a verdikthez: a verdikt ma nem mondja meg, melyik objektumra/receiptre vonatkozik | szerződés + Engine/Forms implementáció |
| G3 | Az elem-szintű evidence hordozója: Engine receipt (útvonal-címzett evidence) vagy a Forms/Relay felelőssége | tulajdonosi döntés (lásd `wp4-engine-receipt-boundary-finding.md`) |
| G4 | Az explicit üres lista és a kihagyott lista az Engine-nek azonos (mért); a megkülönböztetés Forms-oldali | tulajdonosi döntés (`wp4-empty-vs-omitted-list-finding.md`) |
| G5 | Relay: az Engine hívása (`pkg/enginecli`) és az Engine-válasz tárolása bekötetlen | implementáció |
| G6 | Verdikt → ProofTrace kötés: mit ír alá, mit tárol a Relay | felmérés kell, utána szerződés |
| G7 | Forms → Relay adatút: nincs kód | implementáció |

## 3. Ellenőrizhetőség követelménye

A teljes láncnak egy lépésben ellenőrizhetőnek kell lennie: adott verdikthez kikereshető az objektum-digest, a receipt-digest, az elem-evidence digest, a megfigyelés-digest és a séma-azonosság, és mindegyik újraszámolható független bemenetből. Ma ebből a verdiktből csak a `request_digest` és a `observation_digest` érhető el; az objektum- és receipt-digest nincs benne (G2).

## 4. Nem állítom
- Nem vizsgáltam a ProofTrace-oldali tárolást (L7) és a Relay `releaseadmission` felhasználását; mindkettő mérésre vár.
- A Wire V2 javasolt formája (`b3-forms-and-engine-wire-v2-review-2026-11-30.md`, 4. szakasz) nem implementált; ez a doksi nem fogadja el.
