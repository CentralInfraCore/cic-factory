# A1 / D5-6 — kereszt-repozitóriumos felmérés és döntési javaslat

Dátum: 2026-11-08. Státusz: **felmérés + javaslat, nem döntés.** Implementációt nem módosít, nem pusholt, PR-t nem nyitott.
A WASM újraépítése, aláírása, release és production-integráció HOLD.

A kérdés (decision brief #50, A1): a realization context (provider-környezet, szerződés-verzió, végrehajtási identitás)
**a materializált objektumon belül** él, vagy **attól elkülönülve**, a végrehajtási rétegben kötve. A vizsgálat tétele:
a context utólag ne legyen kicserélhető egy már jóváhagyott végrehajtás alatt.

## 0. Módszer és források

Minden állítás **friss, a távoli fejről készített sekély klónból** olvasott fájlra hivatkozik. A felhasználó helyi klónjait nem
módosítottam, és nem azokból olvastam, mert mind le van maradva:

| Repó | Olvasott ág@commit | A helyi klón állása |
|---|---|---|
| `cic-primitive-forms` | `main@2f02a75` | `lab/verification@5531111` (lemaradt) |
| `cic-primitive-engine` | `main@a6a0680` | `feat/receipt-verifier@93c793a` (lemaradt) |
| `cic-primitives` | `devel@01cb30b` | `devel@d27173f` (lemaradt); a `main@411ce80` nem olvasott |
| `cic-schema-registry` | `main@ac567ae` | `main@c595080` (lemaradt) |
| `CIC_Relay` | **`main@f5f4704`** | `main@55a899f` (lemaradt); a `devel@29192a3` elavult, `actuate` nincs rajta |
| `OpenIntentSign/.github` | `main@a8daf40` | a klón nem létezik a várt helyen |
| `cic-module-oracle-cloud` | `origin/devel@47ef745` | a munkafa |

**Mérési bizonyíték:** ez a felmérés **nem futtatott kódot és tesztet**. A "mért" jelzőt csak a korábbi, hivatkozott
dokumentumok méréseire használom. **Nem olvastam:** a Forms ADR-ek törzsét a 0010-en kívül, az engine és a Forms
forrását a hivatkozott helyeken kívül, a Relay cabinet futási bemenetét, a `CIC-basic-knowledge` KB-t.

## 1. Mi van meg ma, repónként

Jelölés: **I** implemented (kód), **D** dokumentált szerződés, **C** concept, **M** mért (korábbi dokumentumból).

### 1.1 `cic-primitives` — a cím a BindingSurface-é, nem az entitásé

- **D** `schemas/atomic/address.yaml:8`: „Address is not a property of the entity itself — it belongs to the BindingSurface."
- **D** `address.yaml`, `logical_id`: egy **pre-binding** entitásnak van `logical_id`-ja és nincs `key_fields`-e; „a change of provider (a new
  `key_fields` set) does not change `logical_id`". `ai/DECISIONS.md:439` (D-016) ugyanezt döntésként rögzíti, a `cic-module-oracle-cloud` #31
  hibából levezetve.
- **D** `key_fields`: a korpusz-konvenció `{backend}:{provider}:{location}:{id}`, minden elem `role: key` Shape.
- **C** `schemas/aggregate/managed-entity.yaml:143`: „A future BindingSurface aggregate will also wrap the adapter reference." Az adapter-hivatkozás
  tehát még nem típus.
- **Nincs** `realization`/`deployment context`/`execution context` fogalom a repóban (szövegkeresés `*.md`, `*.yaml`).

### 1.2 `cic-schema-registry` — a provider és a régió már az objektum kindjában van

- **I** (séma) `providers/oracle-cloud/network/network-space/network-space.yaml:388` (`key_fields`), `:413` (`location`): az Oracle-specializáció
  `provider` és `location` (OCI region, pl. `eu-frankfurt-1`) mezője **`mandatory: true`, `role: key`**. A `general/compute/compute-resource/compute-resource.yaml:615`
  ugyanígy: `location` = „provider region — kötelező" cloud backend esetén.
- A registry `providers/oracle-cloud/*` kindjai **provider-specifikusak** (`...OracleCloud`). A „provider-független objektum" állítás a `general/*` kindekre igaz, az
  Oracle-specializációkra csak a `logical_id` szintjén (D-016).
- **Nincs** `compartment`, `tenancy`, API-verzió vagy host a registry séma-YAML-jaiban (csak a fixture-ökben és a `theads/`-ben fordul elő).
- A **közös VCN-fixture** intentje (`tests/fixtures/vcn-v1/cases/conformant/intent.registry.json`) csak `cidr_block`, `dns_label`, `ipv6_enabled`, `tags`: a
  teljes körű fixture az intentet **kontextus nélkül** kezeli.

### 1.3 `cic-module-oracle-cloud` — a `compartmentId` az intent része

- **I** `module/schemas/core/vcn.json`, `config` (a „fields a caller may set"): `compartmentId` **benne van a config felületen**, és a `state`-ben is;
  a `ChangeVcnCompartment` egy `action`, amely `compartmentId`-t kap. Tehát a compartment az OCI-szerződésben **szándék és megfigyelt állapot is**,
  áthelyezhető, drift-képes. Nem a `target` (`host`, `base_path`, `key_id`, `kind`, `resource_id`, `revision`) része.
- **M** (korábbi dokumentumok): mind az öt target-érték hívó által adott minden belépési pontnál; `destroy`/`invoke` az `execute`-kaput megkerüli.

### 1.4 `cic-primitive-forms` — a környezeti tény **nem a dokumentumból** jön

- **D** `docs/adr/0010-conformance-origin-and-authority.md:36` („Origin is a trusted context, not a YAML key"): a dokumentumot a hívó által adott **context**
  mellett dolgozzák fel (`origin`, `attestation`, `attested_positions`); „a representation produced by the library, a compiler or a materializer is
  never the source of its own authority"; az `attestation` **opaque hivatkozás**, a könyvtár megőrzi, nem értelmezi, nem ellenőrzi.
- **I** `rust/src/materialize.rs:106` `materialize_flat(..., capabilities)` és `go/materialize.go:96` `MaterializeFlat(...)`: a **capability a hívó bemenete**
  („from the binding data"), hiánya `capability_missing` (fail closed); a **kimeneti objektum és az `output_digest` rögzíti a hívó értékét**, de „whether the caller
  is entitled to it is a second claim that the digest does not make" (`materialize.rs:13-16`).
- **D** `docs/P5-RESOLVE-MATERIALIZE-RECEIPT.md`: a Resolve (P5-4) „needs a decision on what a snapshot is", **nincs tervezve**. A realization context ma
  **nem elfogadott snapshot-fajta**.
- **Nincs** `realization`, `deployment context`, `tenancy`, `oraclecloud`, `base_path`, `key_id`, `provider_id` egyetlen forrás-, doksi- vagy JSON-fájlban sem (szövegkeresés a friss `main@2f02a75`-ön; az engine `a6a0680`-on ugyanez a keresés szintén üres).

### 1.5 `cic-primitive-engine` — a receipt zárt, a környezet nem fér bele

- **D** `docs/RECEIPT-SCHEMA.md:27` (`## Fields`): zárt receipt, `derived_values[].inputs` = „paths THIS invocation actually read" (a **hívó által adott bemenet útjai**);
  `input_digest` a szerzői bemenet, `output_digest` a materializált kimenet digestje.
- **D** `docs/RECEIPT-VERIFIER.md:43`: a verifier **nem** hitelesíti a release aláírást, a pinelt séma eredetét; `rule` és `inputs` a producer állításai.
- **D** `docs/BOUNDARY.md:6`: a `Parse`/`Normalize`/`Resolve`/`Validate` „permanently the environment's job". Itt az „environment" a **feldolgozó réteg**
  (A7), nem a telepítési környezet.
- **Következmény (olvasott, nem mért):** egy context-ből levezetett érték (pl. `base_path` az API-verzióból) `derived_values`-ként leírható, de a **context digestjének
  nincs mezője**, és a context nem az objektum útja, így `inputs`-ban sem nevezhető meg.

### 1.6 `CIC_Relay` (`main@f5f4704`) — a kötés **modul-szintű, betöltéskor**, nem végrehajtásonkénti

- **I** `cmd/relay/cic_flow_registry.go:60` `registerVerified` → `cic_flow_manifest.go:162` `bindCICFlowDeps`: az egress-politika és a sign-handle **a modul aláírt
  `project.yaml` manifestjéből, modulbetöltéskor** kötődik, a provenance ellenőrzése után. Végrehajtásonkénti kötés **nincs**.
- **I** `cic_flow_host_funcs.go:112` `makeSignFn`: a kérés `data_base64` és `trace_id`; **a guest nem nevezi meg a kulcsot**, az aláírás a modul `deps.sign`-jával történik.
  `:141` `makeActuateFn`: az `Authorization` fejléc **szó szerint a guesté**; csak az egress-szűrő (`:161`, `deps.egress.allows`: host/metódus/port/útvonal) a hosté.
- **I** `cic_flow_oci_signer.go:31` `buildOCIKeyResolver`: **egyetlen** Vault-kulcs, a `CIC_OCI_SIGN_MOUNT` + `CIC_OCI_SIGN_KEY` **környezeti változóból**; a handle-ből csak az
  `oci/` előtagot nézi (`:38`), a maradékát nem. Tehát a végrehajtási identitás **folyamat-szintű konfiguráció**, nem környezet- vagy objektum-szintű.
  (A modul által az `Authorization`-be írt `key_id` és a ténylegesen aláíró kulcs egyezését a Relay **nem ellenőrzi**; ezt a provider teszi meg elutasítással. Olvasott, nem mért.)
- **I** `core/nexus/ois/ois.go:28`: az OIS-kapu `Intent{Actor, Action, TargetRef, Reason}`, ahol a `TargetRef` egy **ellenőrzött CommitRef** (egy állapot), **nem provider-cél**.
  Az OIS-döntés tehát ma nem azonosít provider-környezetet.
- **Nincs** Go típus realization/deployment/environment/binding fogalomra a `cmd`, `core`, `pkg` alatt. A típusnév-keresés két `ExecutionContext`-et talált, de **egyik sem ez**:
  `pkg/obs/types.go:11` megfigyelési azonosító (`WorkflowID`, `StepName`, `SourceDigest`), `core/cabinet/service.go:35` a workflow változótára (`variables["input"]`) és a betöltött modulok tárolója.
  Egyik sem hordoz provider-környezetet, identitást vagy jóváhagyást, és a `sign`/`actuate` nem ezekből, hanem a hívó guest `mod.Name()`-jéből oldja fel a függőségeit (`cic_flow_host_funcs.go:97`).
  A `core/nexus/types/types.go:62` `Host` egy gráf-csomópont. (Az `executionContext` változótára elvileg hordozhatna context-et; ma semmi nem tesz bele ilyet, és a host függvények nem olvassák. A "R6: authenticated execution context" ezért névben ütközik a meglévő típusokkal, tartalomban nem.)
- **I** (új, #122): fixture-vezérelt, végrehajtás nélküli VCN-szelet `Intent → Observed → Conformance → Evidence`, `ProofArtifact`/`ComputeChainHashV1`. Nem érint production kódot, és context-et nem hordoz.

### 1.7 OIS (`OpenIntentSign/.github`) — a cél a jogosultsági burokban van

- **C** `docs/hu/concept.md:48,90,96`: a `meta` komponens „cél azonosító, érvényességi idősáv, csatorna jelleg", a publikus kulcsba ágyazott jogosultság-metaadat része a „cél".
  Az OIS **koncepciója** tehát a célt az **engedélyezési artefaktumhoz köti**, nem az objektumhoz. A repó csak koncepció-spec, nincs implementáció.

## 2. A két alternatíva a források fényében

**(i) belül**: a context mezői az objektum útjai. **(ii) kívül**: a context külön, hitelesített rekord, a végrehajtási rétegben kötve.

| Szempont | (i) belül | (ii) kívül | Forrás |
|---|---|---|---|
| Materializálás | a context-mezők a szerzői dokumentum részei vagy defaultok; az ADR 0010 szerint a library/materializer nem lehet a saját hitelességének forrása, a default `schema-default` | a context a hívó **megbízható bemenete**, mint az `origin`/`attestation`/`capabilities`; a kimenet rögzítheti, a hitelesség második állítás | ADR 0010, `materialize.rs:13-16` |
| Digest | az `output_digest` **környezetenként más**: ugyanaz az intent két környezetben két digestet ad, az objektum nem hordozható | az `output_digest` az intentre és a kindra szól; a context külön digest | RECEIPT-SCHEMA `output_digest` |
| Receipt | a context-mezők útjai `inputs`-ban nevezhetők, nincs receipt-módosítás | a context digestjének **nincs mezője a zárt receiptben**; az execution record (R9) viszi, a receipt érintetlen marad | RECEIPT-SCHEMA, RECEIPT-VERIFIER:43 |
| Provenance | a séma-kind provider-specializációja már hordoz `provider`/`location` kulcsot | a Forms P5-4 snapshot **nincs eldöntve**; a context hitelesítője a Relay oldalon kell | registry `:413`, P5 doc |
| Jogosultság | az objektumot jóváhagyó minden aláíró a környezetet is jóváhagyja, külön lépés nélkül | az approval kötelezően nevezi a context digestjét, **ma nincs ilyen mező** | `plan_binding.go` `targetEnvelope`, brief A6 |
| Állapot-visszacsatolás | a megfigyelt állapot ugyanabban az objektumban azonosítható | a megfigyelés mellé rögzíteni kell, **melyik context alatt** történt; ma csak `revision` | state-model, `revision` |
| Migráció | környezetváltás = új objektum vagy sémaváltás | környezetváltás = új context rekord, az objektum változatlan | D-016 (`logical_id` nem változik provider-váltáskor) |

## 3. Az A1 nem tisztán bináris: a context öt eleme ma öt különböző helyen él

| Elem | Hol él ma | Állapot |
|---|---|---|
| provider, régió (`location`) | az objektum kindjának `Address.key_fields`-ében, Oracle-specializációknál kötelező kulcs | I (séma) |
| erőforrás-elhelyezés (`compartmentId`) | a provider-modul **config** felületén, szándék és állapot is | I (modul) |
| API-verzió, host-szabály | sehol nincs rögzítve (D5-1); a hívó adja | M |
| végrehajtási identitás | a Relay-ben **modul-szintű, betöltéskor kötött**, a kulcs folyamat-szintű env | I |
| jóváhagyás | OIS-kapu, csak `CommitRef`-szándékra | I (seam), C (provider-cél) |

Az **objektumon belüli** elemek (provider, régió, compartment) a **szándék/cím** természetű mezők, és az objektum azonosságát vagy elhelyezését írják le.
A **kívül** lévők (host, API-verzió, identitás, jóváhagyás) a **végrehajtás** természetűek, és a forrásokban sehol nincs az objektum útja.
Ez a tagolás alátámasztja az elsődleges hipotézist (ii), de **két ponton árnyalja**: az objektum már most is hordoz környezeti állításokat, és a compartment szándék.

## 4. Döntési javaslat (javaslat, nem döntés)

**P1. A hipotézis (ii) a végrehajtásra, azzal a szabállyal, hogy az objektumban lévő elhelyezési állítások (`provider`, `location`, `compartmentId`) *állítások*, nem forrásai a targetnek.**
A target levezetője a hitelesített context; az objektum állításának a context-tel **egyeznie kell**, eltérés elutasítás. Így az objektumban marad, ami ma is ott van, és a döntő hatalom a
contextnél van. Ez az ADR 0010 elvének („a representation nem a saját hitelességének forrása") kiterjesztése a telepítési környezetre.

**P2. A kicserélhetetlenséghez három dolgot kell kötni, amelyek ma egyike sincs meg:**
1. a context **digestje** az approval által nevezett értékben (vagy külön approval-kötésben; nyitott: bővül-e az `execution_digest`, a brief A6 szerint);
2. a végrehajtási identitás feloldása **végrehajtásonként**, a context-ből, nem modulbetöltéskor és env-ből (`cic_flow_registry.go:60`, `cic_flow_oci_signer.go:31` ma modul-/folyamat-szintű);
3. a context **érvényessége** (idő, visszavonás) az approval és a `sign` pillanatában is.

**P3. A materializációs receiptet nem kell bővíteni (ii) alatt.** A context digestje az execution record (R9) része. A zárt, 15 mezős receipt érintetlen marad, és a Forms/engine szerződése nem
változik automatikusan. Egy konkrét integrációs igény (pl. context-ből levezetett érték a receiptben) külön vizsgálat.

**P4. A megfigyelt állapot mellé a context digestjét is rögzíteni kell**, hogy „melyik context alatt figyeltük meg" bizonyítható legyen; ma csak a `revision` van.

## 5. Bizonyítási korlátok

| Állítás | Ki bizonyíthatja |
|---|---|
| az objektum és a context-ben lévő elhelyezési állítás egyezik | a modul vagy a Forms (újraszámolás) |
| a context hiteles, és policy szerint érvényes | a **Relay** (R6/R7); a Forms ADR 0010 szerint csak megőrzi az attestationt |
| a context nem cserélődött jóváhagyás után | a **Relay host-határa**; a modul önmagában nem őrzi |
| a kulcs a context identitásához tartozik | a **Relay** (ma nem ellenőrzi); a provider elutasítással igazolja utólag |

## 6. Nyitott, a tulajdonos dönt

- **A1-Q1:** az objektumban lévő `provider`/`location`/`compartmentId` *állítás, amelyet a context ellenőriz* (P1), vagy a context lesz az egyetlen forrás, és az objektumból kikerülnek?
- **A1-Q2:** a végrehajtási identitás feloldása végrehajtásonként a Relay feladata-e (R6), és ez milyen API a guest felé?
- **A1-Q3:** a context digestje az `execution_digest`-be kerül, vagy külön approval-kötés lesz?
- **A1-Q4:** elfogadott snapshot-fajta-e a realization context a Forms P5-4-ben, ha egy context-ből levezetett érték a receiptbe is kerülne (P3 szerint nem kell, amíg nincs ilyen igény)?
- **Terminológia (A7):** a „realization environment" külön neve az engine „environment" (feldolgozó réteg) szavától.

## 7. Nem állítom

Nem állítom, hogy a (ii) bizonyított jobb; a források a szerkezetet és a töréspontokat mutatják, a választás a tulajdonosé. Nem állítom, hogy a Relay ma bármelyik context-elemet végrehajtásonként
kötné, sem azt, hogy a `key_id` és az aláíró kulcs eltérése lefut (olvasott, nem mért). Nem futtattam kódot. A nem olvasott területeket a 0. szakasz sorolja fel. Implementációra, PR-ra és pushra nincs engedély.
