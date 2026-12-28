<!-- SPDX-License-Identifier: CC-BY-NC-SA-4.0 -->
# Összetett bemenet több forrásból: felmérés és minimális szerződésjavaslat (2026-12-04)

Státusz: **concept**; az irány és az IC-1–IC-10 a tulajdonos által elfogadva (2026-12-04, 6. szakasz), az implementáció a feltételekkel indulhat. Kód még nem készült. Alap: `CIC_Relay` `main` = `483f5fe`.

## 1. A feladat

A kötési modul egyetlen bemeneti objektumot kap, amelynek részei több forrásból jönnek (séma, objektumvetület, receipt, elem-bizonyíték, megfigyelés). A hiányzó képesség nem a második bemeneti kulcs, hanem ennek az egy objektumnak a **determinisztikus és utólag ellenőrizhető előállítása**.

## 2. Mit tud a meglévő rendszer

| Mechanizmus | Hol | Mit ad | Mit nem |
|---|---|---|---|
| lépésnyelvtan `komponens.művelet(kulcs) -> kulcs` | `core/cabinet/graph.go` | egy kulcs be, egy ki; a változók: `input` és a korábbi kimenetek | több forrás, tagkiválasztás, átalakítás |
| `ProofStepV2`: nyers lépésszöveg, `input_digest`, `output_digest` | `core/cabinet/prooftrace_v2.go` | mindhárom a lánchash alatt | a verifier ma nem veti össze a fogyasztó bemenetét a termelő kimenetével |
| `canonicaljson` + `hashValue` | `core/cabinet/proof_trace.go` | a bemenet és kimenet digestje egy kanonizáláson | — |
| tartalom szerint címzett evidence-tár | `pkg/evidencestore` | objektum megőrzése és visszaolvasása | kimenetet csak kiértékelő lépés őriz (`keepOutput`) |
| verifier pinek (ORIGIN-1) | `pkg/o1verify` | operátor által elfogadott send policy és kontextus | elfogadott adatfolyam |
| `cidag` sablon (`needs`, `inputs`) | `pkg/cidag` | CI-lépések DAG-ja skalár paraméterekkel | objektumok átadása a workflow-ban |
| IaC `$value: {ref, kind}` | `core/nexus/iac` | erőforrások közti hivatkozás | futásidejű bekötés |
| koncepció-doksik (`graf_vegrehajtas.md`, `dependency_modell.md`) | `docs/hu/concept` | sorrend és függőség leírása | bemenet-összeállítás szerződése |

**Következtetés:** meglévő szerződés a több forrásból álló bemenetre a vizsgált helyeken nincs. A bizonyításhoz szükséges elemek viszont megvannak. A modell létezik, az implementációs híd a `parseStep` / `execCtx.Get(step.InputKey)` pontnál szakad meg.

Az ORIGIN-1 e2e tesztben ma a (kézzel írt) olvasó modul maga adja vissza az egész összetett objektumot. Ez a vendég által összeállított bemenet: elfogadási célra nem elég.

## 3. Javaslat: deklarált összeállítás a lépésszövegben

```
reader@1.0.observe(input) -> observed
binder@1.0.bind({observation_b64=observed.result#b64, schema_b64=input.schema_b64, scope_id=input.scope_id}) -> bound
```

| Szabály | Tartalom |
|---|---|
| IC-1 alak | a zárójelben `{cél=forrás[#átalakítás], …}`; célnevek egyediek, bájtsorrendben; egyetlen kanonikus írásmód |
| IC-2 forrás | egy korábbi lépés kimeneti kulcsa vagy annak **egy felső szintű tagja** (`kulcs.tag`), illetve az `input` egy felső szintű tagja. Mélyebb útvonal, kifejezés, literál, alapérték nincs |
| IC-3 átalakítás | kettő: nincs (JSON-érték változatlanul) és `#b64` (a forrás **kanonikus JSON bájtjai** base64-ben) |
| IC-4 egyértelműség | a hivatkozott kulcsot pontosan egy korábbi lépés írja; `-> input` tilos; kétszer írt kulcsra hivatkozni hiba |
| IC-5 fail-closed | hiányzó forrás, hiányzó tag, ismeretlen átalakítás, méretkorlát: a lépés nem indul |
| IC-6 identitás | a bemenet a célobjektum kanonikus JSON-ja; `input_digest` a meglévő `hashValue`. Új digest-fajta nincs |
| IC-7 megőrzés | az összeállításban hivatkozott lépéskimenetet és a kész bemenetet a host őrzi meg a meglévő evidence-tárban; ha nem tudja, a futás evidencia-hibás |
| IC-8 ellenőrzés | a verifier a lépésszövegből (lánchash alatt) kiolvassa az összeállítást, a termelő lépés `output_digest`-je alatti bájtokat beolvassa, az átalakítást megismétli, és a megőrzött bemenet megfelelő tagjával egyezteti; a megőrzött bemenet digestje a fogyasztó `input_digest`-je. A verifier a **teljes** összeállított objektumot építi újra és azonosságot ellenőriz: többlet, hiányzó vagy eltérő tag egyaránt elutasítás |
| IC-9 pin | az elfogadott lépésszöveg(ek) sha256-át az operátor adja a verifiernek. Pin nélkül az eredmény `NOT_ESTABLISHED` |
| IC-10 eredet | tagonként: `step` (a termelő lépés indexe és digestje) vagy `caller` (az `input`-ból). A `caller` tag kötött, de **külső eredete nincs igazolva** |
| IC-11 caller kötés | a `caller` tag forrása az eredeti workflow input, amely a futás során **változtathatatlan**. A teljes inputot egészben olvasó referencialépés az összeállítást **megelőzi**; a verifier az eredeti inputot ennek `input_digest`-je alatt olvassa vissza, és abból veszi a tagot. Ha több lépés olvassa a teljes inputot, a digestjeik egyeznek; eltérés elutasítás. Referencialépés vagy megőrzött input hiányában a tag kötése `NOT_ESTABLISHED`. Ez futáson belüli adatfolyamot igazol, a caller külső identitását vagy jogosultságát nem |

Egykulcsos lépés változatlan. Új workflow engine, Oracle-specifikus adapter, új modul-ABI, új artifact-mező nincs. Változik: a lépésnyelvtan, a host bemenet-előállítása, a megőrzés köre és egy új verifier-állítás (a verifier verziója emelkedik; az eredményséma kompatibilitását a 4-es verziónál leírt módon kell dokumentálni).

### Elvetett változatok

| Változat | Miért nem |
|---|---|
| a modul visszhangozza a bemenetet | az eredetet a vendég állítja |
| külön `bindings` mező a workflow-ban | a workflow-definíció checksumja nincs benne az artifactban; új artifact- vagy kontextusmező kellene |
| natív „compose” komponens | egy komponens egy bemeneti kulcsot kap; a változókhoz új interfész kellene |

### Mérés a valódi Oracle modullal (2026-12-04)

A pinelt modul `observe` válasza `{"status":"ok","result":{state, effective_config, provider_metadata}}`; a kötési modul `observation_b64` bemenete a `result` tag. Tagkiválasztás nélkül tehát a javaslat a valódi modulra nem alkalmazható, ezért engedi az IC-2 az egyszintű tagot. A tag bájtjai a termelő kimenetének kanonikus alakjából származnak: a verifier a teljes kimenetet olvassa be az `output_digest` alatt, abból veszi a tagot.

Ugyanez a mérés: a megtagadott vagy sikertelen olvasás a modul domain hibája egy **sikeres** lépésben. Ilyenkor a `result` tag hiányzik, és az összeállítás az IC-5 szerint nem indul.

## 4. Amit ez nem old meg

- A `SchemaDigest` (registry) és az `ObjectDigest` (Forms) ma nem Relay-lépés kimenete: `caller` tagként jönnek. Eredetüket az ORIGIN-3 és ORIGIN-2 igazolja; az összeállítás ehhez a kötési pontot adja.
- A valódi modul `result` tagja és a kötési modul közti egyezést a teljes úton, kiértékeléssel még mérni kell.
- A cabinet a modul kimenetét `interface{}`-be dekódolja (`service.go`), a számok `float64`-ek lesznek: 2^53 feletti egész pontossága elveszhet, és az `output_digest` már az átalakított értéken áll. Ez meglévő viselkedés, kódolvasásból; mérés és döntés kell, mielőtt a `#b64` tagot „a szolgáltató bájtjainak” bármi nevezné. (Az ORIGIN-1 a nyers választ külön, bájtra őrzi.)
- A megőrzött kimenetekre és bemenetekre ugyanaz az adatvédelmi előfeltétel áll, mint az ORIGIN-1 nyers válaszára.

## 5. Elfogadási ellenpróbák

Idegen futásból származó kimenet; módosított megőrzött kimenet vagy bemenet; felcserélt célnevek; hiányzó vagy többlet tag; kétszer írt kulcs; `-> input`; nem pinelt lépésszöveg; ismételt JSON-kulcs; nem megőrzött forrás; `caller` tag `step`-nek mutatása. Pozitív: két és három forrás, valódi Engine-nel.

## 6. Tulajdonosi döntések (2026-12-04)

Átírt, a munkamenetben kapott nyilatkozat; nincs aláírva.

> IC-D1: a deklaratív összeállítás a lépésszövegben elfogadva.
>
> IC-D2: input.név megengedett caller eredettel. Ez nem igazolja a külső eredetet. Az eredeti workflow inputhoz való kötést ellenőrizni kell.
>
> IC-D3: a számpontosság mérése kötelező implementációs előfeltétel. Igazolt információvesztés esetén a meglévő numerikus és kanonizációs szerződések alapján készíts célzott javítási javaslatot.
>
> A verifier a teljes összeállított objektumot ellenőrizze, többletmezőket se fogadjon el.
>
> Az IC-1–IC-10 iránya elfogadva, az implementáció ezekkel a feltételekkel indulhat.

| Feltétel | Hol |
|---|---|
| teljes objektum, többletmező elutasítva | IC-8 |
| `caller` tag kötése az eredeti inputhoz | IC-11 (a döntés végrehajtási pontosítása, meglévő `input_digest`-re épül) |
| számpontosság mérése az implementáció előtt | első implementációs lépés; új numerikus profil automatikusan nem vezethető be. Egy digest helyessége nem igazolja az adatmegőrzést, ha a digestelés előtt már veszett információ |

### IC-11 tulajdonosi elfogadása (2026-12-04, átírt, nincs aláírva)

> IC-11: GO, az alábbi pontosításokkal: az eredeti workflow input változtathatatlan; a teljes inputot kötő referencialépés előzze meg az összeállítást; több teljes inputolvasás esetén a digestek egyezzenek; hiányzó bizonyítéknál NOT_ESTABLISHED.
