# WP-6 G1–G4: a döntések elemzése a tényleges kód alapján

Állapot: 2026-12-03. A tulajdonosi irány (2026-12-03): lásd az egyes szakaszok elején. Ez a doksi **az irányt a kódon ellenőrzi**, és kimondja, hol ad több információt, mint az összefoglaló. Nem befagyasztás: a Wire V2 végleges forma előtt szerződés, pozitív/negatív vektorok és független ellenőrzési terv kell.

Vizsgált: Engine `109d3e2` (`go/evalcli/v2.go`, `docs/EVAL-CLI.md`, `docs/RECEIPT-VERIFIER.md`, `cli/src/eval.rs`), Relay `592bd2a` (`pkg/enginecli`, `pkg/realization`, `cmd/relay/trace_v2_source.go`), Forms `ef034e4`, primitives `d27173f` helyi HEAD (`schemas/atomic/access.yaml`, `shape.yaml`).

## G1 — az Engine kérés és a Forms-szemantika

Irány: a materializált objektum, a receipt és az elem-evidence önálló szerződéses objektumok; az Engine kérés hozzájuk kötött, nem lapítja be őket. Protokollszám a kompatibilitási vizsgálat után.

**Kompatibilitási tény (mért az `EVAL-CLI.md`-ben és a kódban):** a protocol 2 kérés olvasása szigorú: a tagnév kis- és nagybetű-pontos, **ismételt és deklarálatlan tag elutasított, minden deklarált tag kötelező** (`E_REQUEST_INVALID`, exit 3), a Go és a Rust azonos bájtokra azonosan; ugyanez rögzített vektorokban (`fixtures/verdict-v2/vectors.json`). Következmény:
- Bármely új kéréstag (pl. `intent_receipt`, `expected_keys`) a protocol 2-ben **nem választható**: a meglévő kliens (a Relay `pkg/enginecli` szigorú borítéka) elutasítja, a régi kérés pedig a kötelező tag hiánya miatt. Új kéréstag = **új protokollszám** (3), nem észrevétlen felülírás.
- **Ha a kérés nem változik, a protokollszám sem.** A kötés a kérésen kívül, egy Relay-oldali kötési rekordban él (G2), így a protocol 2 érintetlen marad.

Javaslat (nem döntés): első lépésként a **kötés a kérésen kívül** (protocol 2 változatlan); a protocol 3 csak akkor, ha az Engine-nek értelmeznie kell valamit a Forms-szemantikából (ma: nem kell, lásd G3/G4).

## G2 — kriptográfiai kötés

Irány: kötelező; a tranzitív kötés elfogadható, ha minden objektum visszakereshető és függetlenül ellenőrizhető.

**A `request_digest` mit köt (mért):** a *kérés pontos bájtjainak* sha256-ja (`EVAL-CLI.md`; `cli/src/eval.rs:336`). A kérés a mezők **értékeit** (intent/observed), az observation-listát és a tervet tartalmazza. Tehát:
- **köti**: a megfigyelés és az intent tartalmát, a tervet;
- **nem köti**: az objektum `output_digest`-jét, a receipt-digestet, az evidence-digestet, a séma-azonosságot, az Oracle-válasz azonosságát. Ezek nincsenek a kérés bájtjaiban.

Ezért a meglévő `request_digest` **önmagában nem elég**, de **elég tranzitív kötéshez, ha két feltétel teljesül**:
1. **A leképezés objektum → kérés specifikált és újraszámolható.** Ma a kulcsolt objektum → protocol 2 `intent` leképezés csak a tesztkódban él (`go/l2_engine_test.go`, `routePath`). Szerződés kell róla, és egy független újraszámoló (az objektumból a kérés bájtjai).
2. **Egy kötési rekord (bound request)** a Relay-nél, amely a következőket tartalmazza egy helyen: `request_digest`, `verdict_digest`, objektum-`output_digest`, receipt-digest, evidence-digest, séma-azonosság (név, verzió, digest), `observation_digest`, az Oracle-megfigyelés identitás-bizonyítéka. A rekord maga is kanonikus, digestelt, és ez kerül a ProofTrace-be.

Az Engine verdiktjébe az objektum/receipt digestet **nem kell** beletenni (redundancia lenne): a verdikt `request_digest`-je a rekordon át köti őket. Ellenőrizhető integritás: bármely tag kicserélése a rekord digestjét törné, és a rekordból a kérés bájtjai újraszámolhatók.

**Nyitott pont, amelyet az irány nem old meg:** az Engine verdikt `observation_digest`-je az observation-lista digestje; az Oracle nyers válaszának digestje (a provider által jelentett állapot) a kérésben nincs. Ha ezt is kötni kell, a kötési rekord hordozza (nem az Engine).

## G3 — az elem-szintű evidence

Irány: a materializáció és az elem-provenance bizonyítása Forms-felelősség; a Relay ellenőrzi vagy ellenőrizteti; az Engine nem implementálja újra a Formst.

**A Relay ellenőrzési határa (javasolt):**
- A Relay **megkapja** objektumot, engine-alakú receiptet és elem-evidence-t, és a kötési rekordba (G2) a digestjeiket veszi.
- A Relay **nem számolja újra** a materializációt (nincs Forms-kód a Relay-ben; a híd nincs: gap L8). Az újraszámolást a Forms verifier végzi (`VerifyKeyedReceipt`: schema + szerzői dokumentum → várt evidence, 8 `evidence_*` ok); a Relay a verifier *eredményét és bemeneteinek digestjét* rögzíti, és pin-eli a Forms-verifier verzióját a rekordban.
- Az **Engine receipt-verifierét** a Relay az engine-alakú receipten futtathatja (`receipt.Parse/Verify`): ez a skalár defaultokat és az `output_digest` kötést bizonyítja, az elem-szintűt nem (nem tudja hordozni; finding: `wp4-engine-receipt-boundary-finding.md`).
- Kimondandó korlát: az elem-evidence helyessége a Forms-verifieren múlik; a Relay csak azt rögzíti, hogy *melyik* verifier *melyik* bemeneteken *mit* mondott. Ez nem Engine-oldali bizonyítás.

## G4 — kihagyott lista, explicit `[]`, `authored_absent`

Irány: kötelezően megkülönböztetni; az információ nem veszhet el; egyik sem implicit törlés.

**A meglévő primitív szerződések precedense (olvasott):** az Access atom (`schemas/atomic/access.yaml`) négy külön dolognak definiálja az *elhagyott kulcsot*, a `null`-t, az üres listát `[]` és az `inherit`-et; a `[]` explicit, **terminális** üres halmaz (nobody), nem azonos a hiánnyal. A Shape atom (`shape.yaml`, ~114. sor) kimondja: „absent" és „present but null" nem ugyanaz. A három szerzői állapot megkülönböztetése tehát a primitívek saját elvével egyezik, nem új kitalált szemantika.

| Szerzői állapot | Forms ma (`ef034e4`) | Engine ma | Következmény |
|---|---|---|---|
| kihagyott lista | nincs mező az objektumban | azonos az üressel (mért) | nincs deklarált elvárás |
| explicit `[]` | mező, üres sorozat; más `output_digest` | azonos a kihagyottal (mért) | az információ a Forms objektumban/receiptben él |
| `authored_absent` | mező `value` nélkül (`Authored(None)`) | a protocol 2 nem hordozza | hordozó nélkül elvész a kérésben |

Az információ megőrzése tehát **az objektumban, a receiptben és a kötési rekordban** van, nem az Engine verdiktben. Az Engine azonos verdiktje a kihagyott és az üres listára nem hiba, amíg a megkülönböztetést más réteg őrzi; a doksi ezt a korlátot kimondja. Hogy az Engine-nek is különböznie kell-e, az a konformanciaszemantika kérdése (Access-precedens: `[]` terminális), és a protocol 3 döntéséhez tartozik.

## Nyitott, tulajdonosi
1. A kötési rekord formája és helye (Relay) — szerződés + vektorok.
2. Az objektum → kérés leképezés mint normatív szerződés.
3. Protocol 3 szükséges-e (csak ha az Engine-nek értelmeznie kell `[]`/`authored_absent` különbséget).

## Kiegészítés (2026-12-03, tulajdonosi döntések után)
- A G4 mérése konkrét megfigyelésekkel megtörtént; eredmény és szabály: `object-request-map-contract.md` ("Mért alap"). Az Engine a **terv tagságával** különbözteti meg a "nincs elvárás" és a "deklaráltan üres" állapotot; a három szerzői állapot azonos verdiktje a tervben lévő listákra konzisztens az Access/Shape primitív-szerződésekkel.
- A G2 kötési rekord szerződéstervezete: `bound-request-record-contract-draft.md` (bemeneti és eredménykötés külön, kapcsolatokkal, az Oracle nyers válaszának digestjével és az identitás-bizonyítékkal). A G1: protocol 2 változatlan, protocol 3 HOLD.
- Az L7 felmérés és az additív ProofTrace-javaslat: `prooftrace-verdict-integration-contract-draft.md`.
