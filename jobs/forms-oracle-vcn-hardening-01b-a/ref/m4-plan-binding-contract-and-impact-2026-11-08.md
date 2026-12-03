# M4 — terv, jóváhagyás és végrehajtás összekötése: felmérés, szerződéstervezet, negatív mátrix (2026-11-08)

Csak terv és mérés. Implementáció NINCS; a modul repo nem változott (a probe csak scratch-ben futott), a Relay érintetlen (olvasás, `55a899f`).
Bázis: modul `devel` = `25c5641` (#41 mergelve).
Állapotosztályok: **ORCH_MEASURED** = ezen a gépen lefuttatva (probe: `m4-probe-source-2026-11-08.go.txt`, kimenet: `m4-probe-output-2026-11-08.txt`); **olvasott** = forráskódból/doksiból; **NOT MEASURED** = nincs mérés; **concept** = nincs runtime megfelelője.

## 0. Röviden

A kérdés: egy szabályos (M1/M3/M5-t kiálló) művelet végrehajtása valóban a jóváhagyott tervhez tartozik-e?
Válasz ma, mérve: **nem**. Az `Execute` nem köt semmit a tervhez: a `plan_id`-t nem olvassa, a konfigurációt, a célt (binding) és a műveleti listát a kérésből veszi, és ugyanaz a kérés korlátlanul újrafuttatható. A `plan_id` maga is hiányos és nem kanonikus. Jóváhagyás fogalma a modulban nincs, a Relay-ben a cabinet/WASM végrehajtási úton nincs bekötve.

## 1. Mérések (ORCH_MEASURED)

### 1.1 A `plan_id` mit fed le (`planHash`, `provider.go`)

Bemenet a kódban: `kind`, `desired.schema_id`, `desired.schema_hash`, `desired.data` (NYERS bájtok), `observed.schema_hash`, `observed.data` (NYERS bájtok), elválasztó és hosszkeretezés nélkül egymás után fűzve. A `executionPlan.PlanID` kommentje „over the canonical plan inputs", a hash nem kanonikus.

| Változtatás | Változik-e a `plan_id`? |
|---|---|
| azonos bemenet (kontroll) | nem |
| `desired.schema_version` | **nem** |
| `desired.encoding` | **nem** |
| `observed.schema_id` | **nem** |
| `observed.schema_version` | **nem** |
| `observed.encoding` | **nem** |
| `desired.data` csak szóközökben tér el (azonos JSON) | igen — nem kanonikus |
| `desired.data` tartalmi változás / `schema_hash` / `observed.data` / `kind` (kontrollok) | igen |
| mezőhatár eltolása (`kind="AB"+schema_id="CD"` vs `"A"+"BCD"`) | **ütközik** (azonos hash) |
| `provider_operations`, `operation`, `notes` | **nem bemenet egyáltalán** (a hash fv. nem látja) |
| binding (host, base_path, key_id, resource_id, revision) | **nem bemenet** (a `Plan` kérésben nincs binding) |

### 1.2 Az `Execute` mit ellenőriz a tervből

Mind ugyanazzal a `plan_id`-val, jóváhagyottnak szánt tervvel, egy `UpdateVcn` lépéssel (alap: 1 kérés, PUT a jóváhagyott erőforrásra, jóváhagyott törzs):

| Egyetlen dimenzió változik | Státusz | Elindult provider-kérés | Mi ment ki |
|---|---|---|---|
| (alap, semmi sem változik) | ok | 1 | PUT `/20160918/vcns/…approved`, `{"displayName":"approved-name"}` |
| `config` eltér a tervezett `desired`-től | ok | **1** | törzs: `{"displayName":"EVIL-RENAME"}` |
| `binding.resource_id` | ok | **1** | másik erőforrás útvonala |
| `binding.host` | ok | **1** | másik régió hostja |
| `binding.base_path` | ok | **1** | `/20990101/…` |
| `binding.key_id` | ok | **1** | másik kulcsazonosító az aláírásban |
| `binding.revision` | ok | **1** | `If-Match: etag-STALE` |
| műveletek lecserélve másik, M3-konform műveletre (`DeleteVcn`) | ok | **1** | `DELETE` a jóváhagyott erőforrásra |
| műveleti sorrend megfordítva `[Update,Change]` → `[Change,Update]` | ok | **2** | a sorrend megfordul |
| `plan_id` üres | ok | **1** | változatlan |
| `plan_id` értelmetlen (`sha256:not-a-hash`) | ok | **1** | változatlan |
| ugyanaz a jóváhagyott kérés 2×, illetve 5× | ok | **2, illetve 5** | minden alkalommal újra |

Következtetés (mért): a `plan_id`-t az `Execute` egyáltalán nem használja; a „változatlan `plan_id`, megváltoztatott binding vagy config" eset ma végrehajtható — ez az M4 alap-negatív reprodukciója. Az M3 itt nem segít: a lecserélt `DeleteVcn` registry-konform. A visszajátszás korlátlan.

A `executionResult` csak `{status, steps[]}`; nem visszhangozza a `plan_id`-t, a célt vagy semmilyen jóváhagyási hivatkozást.

### 1.3 Aszinkron

Olvasott: az `Execute` lépés a `work_request_id`-t az `opc-work-request-id` fejlécből adja vissza változatlanul; a `Poll` (M5) csak azonosítót kap. Sem az Execute-eredmény, sem a Poll nem köt Work Requestet tervhez vagy végrehajtáshoz. NOT MEASURED: a valódi OCI Work Request válasz erőforrás-mezői (lásd 4.4).

### 1.4 Jóváhagyás: modul és Relay

- Modul (olvasott): a `provider-abi.md` szándékként mondja, hogy az `execute` „exact, approved plan"-t futtat, „the signed plan verbatim"; a kód ezt nem valósítja meg (status: **concept**, a híd itt szakad meg: terv → jóváhagyás → végrehajtás).
- Relay (olvasott, `55a899f`): van `core/nexus/ois` (`Intent{Actor, Action, TargetRef, Reason}`, `Policy.Authorize`, allowlist-szabály) — tartalom-függő jogosultsági varrat `rollback`/`apply` szándékokra. Nem-teszt fogyasztója csak `tools/statechain-demo` és `core/nexus/recorder` (rollback). A cabinet/WASM végrehajtási úton NINCS bekötve; a cabinet auth-kontextusa a `step.ComponentID`; a `sign` host-függvény átlátszatlan bájtokat ír alá; a cabinet a guestből csak `init/process/get/notify`-t hívja. A modul 8 provider-művelete és a Relay közötti adapter továbbra is hiányzó integráció.
  → „a modell létezik, de az implementációs híd itt megszakad: `core/cabinet` WASM-ág → `ois.Policy` → a modul `execute`-ja".

## 2. Három külön fogalom (a kérés szerint) és ki ellenőrizheti

| Fogalom | Mit bizonyít | Ki képes ellenőrizni |
|---|---|---|
| **Plan identity** | pontosan mely műveleteket, konfigurációt, célt és előfeltételt azonosítja a terv | **a provider önállóan**: a `Plan` tiszta és determinisztikus, ezért az `Execute` újra-levezetheti és összevetheti |
| **Approval authority** | mely hitelesített szereplő, milyen hatókörrel és érvényességgel engedélyezte pontosan ezt a tervet+célt | **csak a Relay** (hitelesítés, policy, lejárat, egyszer-felhasználás). A provider csak a Relay által hitelesített kontextus tartalmát tudja összevetni |
| **Execution binding** | a ténylegesen végrehajtott műveletek, config és cél egyeznek a jóváhagyottal | **részben a provider** (re-derivált műveletek, config=desired, cél-digest egyezés), **részben a Relay** (futási/lépés-kontextus, egress, visszajátszás) |

Elv: a `plan_id` nem engedély; a jóváhagyás nem bizonyítja a végrehajtás azonosságát; a különbség nem parancs. A három állítás külön ellenőrizhető, a végén egy bizonyítási láncba kötve:
`jóváhagyás(plan_digest, target_digest, actor, érvényesség, nonce)` ⟵Relay hitelesíti⟶ `Execute` ⟵provider újraszámolja: plan_digest, target_digest⟶ egyezés ⟶ az első aláírás.

## 3. Szerződéstervezet

### 3.1 Plan identity — `plan_digest` v1 (provider)

Egyetlen, verziózott, kanonikus definíció; a mostani `planHash` hiányai (1.1) miatt nem bővíthető, cserélni kell:

- Tartomány-elválasztó verziócímke (pl. `cic-oracle-plan/v1`), és szerkezeti keretezés: hosszprefixelt mezők vagy kanonikus JSON-objektum (JCS jellegű rendezett kulcsok, UTF-8), soha elválasztó nélküli összefűzés.
- Bemenetek: `kind`; `desired` és `observed` MINDEN mezője (`schema_id`, `schema_version`, `schema_hash`, `encoding`) és a `data` KANONIKUS alakja (azonos JSON → azonos digest; a `canonicalEqual` már ismeri a szerkezeti egyenlőséget); `operation`; a SORRENDEZETT `provider_operations` (név, metódus, útvonalsablon); a registry azonosítója (hash a kind műveleti szerződéséről, mert a műveleteket a registry adja — modulverzió-váltás ne adjon azonos digestet eltérő műveletekre).
- A cél (binding) NEM a terv része, mert a `Plan` hívás előtt nem ismert: külön `target_digest` (3.2). A jóváhagyás mindkettőt nevesíti.
- Kompatibilitás: a `plan_id` értéke megváltozik (más definíció). Az `Execute` ma nem olvassa, így nem törik; a tárolt `plan_id`-k fogyasztóit nem mértem (NOT MEASURED: Forms/VCN, Relay). Új mezőnév (`plan_digest`) javasolt, a `plan_id` ideiglenes alias.

### 3.2 Target commitment — `target_digest` (provider számolja, jóváhagyás nevesíti)

Kanonikus keretezésben: `host`, `base_path`, `key_id`, `resource_id`, `revision` (+ a kind). `key_id` benne van: különben a jóváhagyott tenant helyett másik tenant kulcsával futhatna. A `host`/`base_path`/`key_id`/`revision` önálló szerződése a D5 (külön).

### 3.3 Execution binding — mit ellenőriz az `Execute` az első aláírás előtt (provider)

Az `Execute` kérés bővül: a `desired` és `observed` payload, a `plan.plan_digest`, és (4. szakasz) a Relay által hitelesített `approval`. A modul:

1. M1/M3 szintaktikai és registry-kapuk (változatlan);
2. **újra-levezeti** a tervet (`Plan(kind, desired, observed)`), és egyezést követel: `plan_digest`, a `provider_operations` (halmaz ÉS sorrend), `operation`;
3. a konfigurációt a `desired`-ből veszi; külön `config` bemenet nincs (vagy kanonikus egyenlőséget követel) — a mért `EVIL-RENAME` eset így lehetetlen;
4. kiszámolja a `target_digest`-et a bindingből, és egyezést követel a jóváhagyás célnevével;
5. (Relay, 4. szakasz) hitelesített jóváhagyás ellenőrzése és felhasználása;
6. csak ezután az első `sign`; az eredmény visszhangozza: `plan_digest`, `target_digest`, `approval_id`, lépésenként a kérés- és Work Request azonosítók.

Minden elutasítás: 0 sign, 0 actuate, osztály `validation` (azonosság eltérése) vagy `permission` (jóváhagyás hiánya/érvénytelensége), a mezőút megnevezi a dimenziót.

Nem őrzés: a modul az Execute hívások között állapotmentes → **visszajátszás ellen a modul önmagában nem véd** (a mért 5×). Természetes részleges védelem az OCI `If-Match`-e a `revision`-nel (frissítésre); létrehozásra és törlésre nem védelem. NOT MEASURED valós OCI-n.

## 4. Mihez kell a Relay (hitelesített végrehajtási kontextus)

Ezt a provider nem tudja bizonyítani; nem a modulban kell megoldani és nem megkerülni (a Relay innen read-only, igény: `relay-requirements.md`).

### 4.1 Szükséges Relay-képességek (R-jelöltek, még nem rögzítve a `relay-requirements.md`-ben)

- **R-A — hitelesített, futáshoz kötött végrehajtási kontextus** a guest felé (ki hívja, melyik futás/lépés), nem csak `step.ComponentID`.
- **R-B — jóváhagyás-ellenőrzés a provider-hívás előtt**: host-függvény (`cic-flow.verify_approval` jellegű), amely az `approval` blobot hitelesíti (aláírás/policy), ellenőrzi a lejáratot és hatókört, és **atomikusan felhasználja** (egyszer-felhasználás). Az `ois.Policy` varrat már létező modell erre; a bekötés hiányzik.
- **R-C — visszajátszás elleni nonce/felhasználás-nyilvántartás** (állapot: Relay, nem WASM).
- **R-D — a végrehajtási bizonyíték (`plan_digest`, `target_digest`, `approval_id`) a ProofTrace-be** (R4 már kéri a modul hash-ére és a szándékra kötve).

### 4.2 Mit tartalmaz egy jóváhagyás (tervezet)

`{approval_id, plan_digest, target_digest, actor, scope(kind, művelet-osztály), issued_at, not_after, nonce}` + a Relay hitelesítése. A `plan_digest`/`target_digest` a modul számolta értékekkel kell egyezzen; a modul a hitelesség eldöntését nem végzi.

### 4.3 Fokozatos bevezetés

- **M4a — csak modul**: `plan_digest` v1, újra-levezetés az `Execute`-ban, config=desired, `target_digest` kiszámítása és visszhangja, mért negatív mátrix (5. szakasz) provider-oldali sorai. Nem állít jóváhagyást.
- **M4b — Relay-függő**: R-A/R-B/R-C; a modul `approval` ellenőrzése. A Relay-oldali igények rögzítése (D4 szerinti terv), implementáció a Relay csapatáé.
- **M4c — aszinkron**: Work Request ↔ végrehajtás kötése (4.4).
- A kötés nélküli (régi) `Execute` út tartós megtartása = megkerülés; javasolt: nincs kompatibilitási út (a modul production-integrációja HOLD), vagy legfeljebb időkorlátos, kifejezett döntéssel.

### 4.4 Aszinkron: Work Request ↔ terv

Provider által ellenőrizhető javaslat (NOT MEASURED, mérés kell): a Poll opcionálisan megkapja a várt erőforrást, és összeveti a Work Request válaszának érintett erőforrásaival (OCI `resources[].identifier`, `operationType` — a valós alak nincs mérve). Addig a Work Request és a terv kapcsolatát csak az Execute-eredmény (`work_request_id` + `plan_digest` visszhang) és a Relay nyilvántartása adja.

## 5. Negatív tesztmátrix (egyetlen dimenzió változik a jóváhagyás után)

Oszlopok: **Változik-e a digest?** (a megfelelő digest), **Érvénytelen-e a jóváhagyás?**, **Hány provider-kérés indulhat?** Elvárt = a tervezett szerződés szerint; Mért ma = a 1.2 táblázat (ORCH_MEASURED).

| Dimenzió | Digest | Jóváhagyás | Elvárt kérések | Mért ma | Ki bizonyítja |
|---|---|---|---|---|---|
| `binding.resource_id` | `target_digest` ↑ | érvénytelen | 0 | 1 | provider (újraszámolás) |
| `binding.host` | `target_digest` ↑ | érvénytelen | 0 | 1 | provider |
| `binding.base_path` | `target_digest` ↑ | érvénytelen | 0 | 1 | provider |
| `binding.key_id` | `target_digest` ↑ | érvénytelen | 0 | 1 | provider |
| `binding.revision` | `target_digest` ↑ | érvénytelen | 0 | 1 | provider |
| `config` ≠ `desired` | (nincs külön bemenet) | — | 0 | 1 | provider (config=desired) |
| `desired.data` változik | `plan_digest` ↑ | érvénytelen | 0 | n/a | provider |
| `desired.schema_version` / `encoding` | `plan_digest` ↑ | érvénytelen | 0 | hash nem változik | provider (v1 lefedi) |
| `observed.*` bármely mező | `plan_digest` ↑ | érvénytelen | 0 | részben nem változik | provider |
| műveleti sorrend | `plan_digest` ↑ | érvénytelen | 0 | 2 | provider (újra-levezetés) |
| műveleti halmaz (másik érvényes művelet) | `plan_digest` ↑ | érvénytelen | 0 | 1 | provider |
| `plan_digest` hamis/üres | — | érvénytelen | 0 | 1 | provider |
| azonos JSON, más szóköz/kulcssorrend | **változatlan** | érvényes | 1 | hash változik | provider (kanonizálás) — pozitív kontroll |
| mezőhatár-eltolás (`kind`/`schema_id`) | digest eltér | érvénytelen | 0 | ütközik | provider (keretezés) |
| modul/registry-verzió változik | `plan_digest` ↑ | érvénytelen | 0 | nem látszik | provider |
| jóváhagyás hiányzik / lejárt / más szereplő / más hatókör | — | érvénytelen | 0 | 1 (nincs fogalma) | **Relay** |
| ugyanaz a jóváhagyás 2. alkalommal | — | felhasznált | 0 a 2.-ra | 2, illetve 5 | **Relay** (nonce) |
| `approval.plan_digest`/`target_digest` ≠ újraszámolt | — | érvénytelen | 0 | n/a | provider (összevetés) |
| Work Request másik erőforráshoz (Poll) | — | — | — | nincs ellenőrzés | provider, mérés után (4.4) |

Pozitív kontrollok: az érvényes, jóváhagyott, változatlan terv pontosan egyszer fut, az M1/M3/M5 kimenetek változatlanok.
Mutáns-terv implementációkor: összehasonlítás kihagyása dimenziónként (mindegyiknek tesztet kell buktatnia); a digest egy-egy bemenetének elhagyása; keretezés nélküli összefűzés; config külön bemenetként visszaengedése.

## 6. Nyitott döntések (owner)

- **D-M4-1:** M4a külön, modul-only lépés (provider-oldali kötés), M4b a Relay-függő rész? (javasolt)
- **D-M4-2:** az `Execute` kérés bővítése (`desired`, `observed`, `plan_digest`): ABI-törés; nincs kompatibilitási út (javasolt) vagy időkorlátos?
- **D-M4-3:** `plan_digest` új mezőnév, `plan_id` ideiglenes alias (javasolt), vagy a `plan_id` értékének cseréje?
- **D-M4-4:** `key_id` a célhoz tartozik-e (javasolt: igen) és a D5 szerződéssel való viszony.
- **D-M4-5:** a Relay-igények (R-A…R-D) rögzítése a `relay-requirements.md`-ben (D4 terv) — külön modul-PR, a Relay nem módosul.
- **D-M4-6:** a tárolt `plan_id`-k fogyasztóinak felmérése (Forms, VCN) az átnevezés előtt.

## 7. Nem állítom

Nem állítom, hogy a Relay bármely része ma jóváhagyást kényszerít ki a modul fölött; hogy az `ois` bekötése elegendő; hogy az OCI `If-Match` replay-védelem; hogy a Work Request erőforrás-mezői léteznek az itt feltételezett alakban. Production-integráció, WASM-release HOLD.
