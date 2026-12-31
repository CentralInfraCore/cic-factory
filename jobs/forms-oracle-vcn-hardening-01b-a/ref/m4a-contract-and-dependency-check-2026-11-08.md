# M4a — véglegesített szerződés és függőségi ellenőrzés (2026-11-08)

Csak terv és mérés. Implementáció NINCS; a modul repo és a Relay nem változott. Bázis: modul `devel` = `25c5641`; az M4 felmérés: `m4-plan-binding-contract-and-impact-2026-11-08.md`.
Státuszosztályok: **ORCH_MEASURED** (ezen a gépen lefuttatva/kiolvasva), **olvasott**, **NOT MEASURED**, **concept**.

## 1. Függőségi ellenőrzés: ki fogyasztja a modul `plan_id`-ját? (D-M4-6)

Módszer: a `~/sync/git.partners/CentralInfraCore/` alatti MINDEN klónozott repo és a workdir (cic-factory) forrásában keresés `plan_id | planID | PlanID | plan-id | plan_digest | PlanDigest` mintára (.git, vendor, target, venv, theads nélkül). ORCH_MEASURED.

| Hely | Találat | Jelentés |
|---|---|---|
| `cic-module-oracle-cloud` | `provider.go` (típus, 2 kitöltés, `planHash`), `provider_test.go:499` (csak „legalább `sha256:` hosszú"), `provider-abi.md:84` | maga a modul; a teszt a hash tartalmát nem nézi |
| `cic-primitive-forms` (Forms) | **0** `plan_id`/`plan_digest` találat; a modul `Plan`/`Execute`-ját nem hívja | nem fogyasztó |
| VCN pipeline (`workdir/tools/vcn-pipeline`) | a modul-lépés csak `normalizeObserved`-et futtat (shim: `TestPipelineShim`); a talált `conformance_plan_digest` az ENGINE verdictjének mezője | nem fogyasztja a modul `plan_id`-ját |
| `cic-primitive-engine` | 30 fájl, de `conformance_plan_digest` / `observation_digest` / `plan_digest_single_scalar` (vektornév) | KÜLÖN fogalom (konformancia-terv digestje), nem a modul végrehajtási terve |
| `CIC-Relay` | 3 találat, mind `features/feature-011-…` tervezési szál/leírás (`plan_id: sha256:...`, `conformance_plan_digest`); kód nincs | nem fogyasztó |
| `MCPs/` | a fentiek másolata a KB-forrásban + idegen venv-fájlok | nem önálló fogyasztó |
| `cic-countersign`, `CIC-Schemas`, `CIC-Registry`, `cic-schema-registry`, `cic-factory-core`, `cic-infra-poc`, `cic-observe-core` | 0 | — |

Következtetés (a mérés hatóköréig): a modul `plan_id`-jának **nincs ismert fogyasztója**; az alias nem indokolt, tehát a javaslat: **nincs `plan_id` alias** (D-M4-3 szerint ez a szigorú ág).
NOT MEASURED: a GitHubon lévő, de itt nem klónozott repók; más gépeken/környezetekben futó hívók; a Relay jövőbeli adaptere. A felmérés a lokálisan elérhető klónokra érvényes.

**Névütközés (mért):** az engine `conformance_plan_digest` és `plan_digest_single_scalar` fogalma mást jelent. Ha a modul `plan_digest` mezője ugyanabba az evidenciába/receiptbe kerül, összetéveszthető. Kezelés: a mező neve marad `plan_digest` (tulajdonosi döntés szerint), de (a) a digest tartomány-címkéje megkülönböztető (`cic-oracle-execution-plan/1`), (b) a doksi minden előfordulásnál „execution plan digest"-ként nevezi, (c) a nyitott kérdés: `execution_plan_digest` név a félreértés ellen — az owner döntse (D-M4a-1).

## 2. Mért hiba a meglévő kanonizálásban (`canonicalEqual` / `reencode`)

Az M4a „strukturális kanonikus JSON-egyenlőség"-et kér a `config == desired` ellenőrzéshez. A meglévő `canonicalEqual` erre NEM alkalmas (ORCH_MEASURED, scratch probe):

| Eset | `canonicalEqual` |
|---|---|
| `{"n":9007199254740993}` vs `{"n":9007199254740992}` (különböző értékek) | **egyenlő** (float64-re kerekít) |
| `{"a":1,"a":2}` vs `{"a":2}` (duplikált kulcs) | **egyenlő** (az utolsó nyer) |
| `1` vs `1.0` vs `1e2`/`100` | egyenlő (ez kívánatos) |
| kulcssorrend, `é` vs literal, `<` vs `<` | egyenlő (kívánatos) |
| tömbsorrend eltér; értékek után szemét; két érték | nem egyenlő (kívánatos) |

Következmény: a két első sor miatt egy `desired`-től ELTÉRŐ `config` kanonikusan „egyenlőnek" látszhatna, és ugyanez a függvény dönt a `Plan` noop-járól is: `desired {"n":9007199254740993}` és `observed {"n":9007199254740992}` ma `noop`-ot ad (csendes nem-konvergencia). Gyakorlati kockázat kicsi (az OCI-konfigok mezői ritkán 2^53 feletti egészek), de a gate-nél nem fogadható el. (F-M4a-1: a noop-döntés ma ugyanezt a hibát hordozza; az M4a pontos kanonizálója javíthatja — viselkedésváltozás, tulajdonosi jóváhagyással.)

## 3. A kanonikus, verziózott digest-bemenet (véglegesítendő)

### 3.1 `cic-canonical-json/1` (saját, nem JCS)

Szigorú dekódolás, majd determinisztikus kiírás:
- **elutasított bemenet:** érvénytelen JSON, érvénytelen UTF-8, a JSON-érték utáni bármilyen szöveg, **duplikált objektumkulcs** bárhol (`validation`, mezőút a konfigurációra/payloadra);
- **számok pontosan:** a literál decimális értéke normalizálva (előjel, számjegyek, kitevő), float64-re kerekítés NÉLKÜL: `1`, `1.0`, `1e0` azonos; `9007199254740993` ≠ `9007199254740992`; `-0` ≡ `0`;
- **objektumkulcsok:** UTF-8 bájtsorrendben rendezve;
- **szövegek:** csak `"`, `\` és a 0x20 alatti vezérlők escape-elve (`\u00XX`, kisbetűs hexa), minden más nyers UTF-8, HTML-escape NÉLKÜL; a `\uXXXX` bemeneti escape a kiírásban azonos a literállal;
- nincs szóköz; a tömbök sorrendje jelentős.

Miért nem JCS (RFC 8785): a JCS ES6 szám-formázást követel (float), ami pontosan a mért hibát hozná vissza; ez saját, névvel és verzióval ellátott szabály, tesztvektorokkal rögzítve.

### 3.2 Három digest, kerettel (nincs összefűzés)

Minden digest egy JSON-objektum `cic-canonical-json/1` kiírásának `sha256`-ja, `"sha256:<hex>"` alakban. A mezőhatárokat az objektum szerkezete adja, soha nem sima string-összefűzés (a mezőhatár-ütközés mért hiba volt).

**`plan_digest`** — `{"v":"cic-oracle-execution-plan/1","kind":…,"contract":"<contract_digest>","desired":{"schema_id","schema_version","schema_hash","encoding","data":<kanonikus érték>},"observed":{ugyanez},"operation":…,"provider_operations":[{"operation","method","path"},…]}`
- `provider_operations` SORRENDDEL; a `reason` és a `notes` NEM része (tájékoztató szöveg, a végrehajtás nem használja — dokumentálva);
- `contract_digest`: a kind műveleti szerződésének (műveletek: név→metódus, útvonal, szerep; mezők: policy, akció) kanonikus kiírásának hash-e, hogy egy modulverzió-váltás, amely más műveletekre képez, más digestet adjon (a régi jóváhagyás/terv ne illeszkedjen).

**`target_digest`** — `{"v":"cic-oracle-execution-target/1","kind":…,"host","base_path","key_id","resource_id","revision"}` (mind string, üres is számít).

**`execution_digest`** — `{"v":"cic-oracle-execution/1","plan_digest":…,"target_digest":…}`: EZ az az egyetlen érték, amelyet a jóváhagyás (M4b) nevesít; így a hívó nem párosíthat egy érvényes tervhez másik, önmagában szintén érvényes célt (a tulajdonosi követelmény).

### 3.3 Kompatibilitás

- A `plan_id` kimenet és bemenet megszűnik, nincs alias (1. szakasz). A `Plan` eredménye `plan_digest`, `target_digest`, `execution_digest` mezőt ad; az `Execute` kérésben a `plan.plan_id` jelenléte `validation`.
- Érintett: `provider-abi.md:84`, a `provider_test.go:499` teszt, a `executionPlan` struktúra. Ezen kívül más fogyasztó nincs (1. szakasz).

## 4. A szerződés

### 4.1 `Plan` kérés/válasz

Új, kötelező bemenet: `target` = `{host, base_path, key_id, resource_id, revision}`. Kötelező nem-üres: `host`, `key_id` (ahogy az `Execute`-ban ma is); `resource_id`/`revision` üres lehet (create), a `base_path` ellenőrzése a D5 szerződésé (M4a csak a hash-be foglalja, ahogy kapja). A válasz a három digestet adja; a `provider_operations`, `operation` változatlan.

### 4.2 `Execute` kérés — az ellenőrzések sorrendje az első aláírás előtt

1. M1 (id szintaxis) és M3 (registry-konformitás) változatlan;
2. **hiányzó vagy hamis digest:** `plan.plan_digest`, `plan.target_digest`, `plan.execution_digest`, `desired`, `observed` mind kötelező; `plan.plan_id` megléte → elutasítás;
3. **Plan derivation:** a `desired`/`observed` alapján újra levezeti a tervet (`Plan`): `operation` és a `provider_operations` (halmaz, sorrend, név/metódus/útvonal) pontosan egyezzen;
4. **Plan integrity:** az újraszámolt `plan_digest` egyezik a kérésben szereplővel;
5. **Config:** a `config.data` kanonikus egyenlősége a `desired.data`-val (3.1 szabállyal); eltérés → elutasítás; a testek renderelése a `desired` alapján;
6. **Target integrity:** a bindingből újraszámolt `target_digest` egyezik a kérésbelivel; ebből és a `plan_digest`-ből az `execution_digest` egyezik;
7. csak ezután az első `sign`.

Minden elutasítás: `validation`, 0 sign, 0 actuate, a mezőút a dimenziót nevezi (pl. `plan.provider_operations`, `config.data`, `binding.resource_id`, `plan.plan_digest`). Az eredmény visszhangozza az `execution_digest`-et (a Relay a ProofTrace-be kötheti, M4b).

`key_id` szerepe: a célkötés része, **nem** hitelesített identitás — a provider csak azt tudja ellenőrizni, hogy a kérés ugyanazzal a `key_id`-val készül, amelyet a célkötés rögzített; hogy a kulcs a megfelelő tenanthoz/szereplőhöz tartozik-e, a Relay dolga (M4b). A `revision` kötése kötelező (a tervkészítés és a végrehajtás közötti állapotváltozás lényeges).

## 5. Elfogadási kritériumok → negatív tesztmátrix (a tulajdonos szerint)

| Eltérés | Elvárt | Bizonyítás |
|---|---|---|
| megváltozott `config` (a `desired`-től) | `validation`, 0 sign/actuate | tábla: érték-, kulcs-, típus-, számpontosság-eltérés (`2^53`±1), duplikált kulcs |
| megváltozott műveleti halmaz vagy sorrend | `validation`, 0/0 | a mért `DeleteVcn`-csere és a megfordított sorrend |
| megváltozott `resource_id` | `validation`, 0/0 | dimenziónként egy teszt |
| megváltozott `host` / `base_path` / `key_id` / `revision` | `validation`, 0/0 | mind a négy külön |
| hibás vagy hiányzó digest (`plan`, `target`, `execution`, mind) | `validation`, 0/0 | üres, értelmetlen, másik tervé |
| `plan_id` megléte | `validation`, 0/0 | alias-tilalom |
| ugyanaz a JSON más whitespace-szel / kulcssorrenddel / `1` vs `1.0` / `é` vs literal | AZONOS digest, a terv fut | pozitív kontroll + digest-vektorok |
| mezőhatár-eltolási kísérlet (`kind`/`schema_id`/`host`/`base_path` határ) | ELTÉRŐ digest | digest-vektor |
| `9007199254740993` vs `…992` | ELTÉRŐ digest, config-eltérés elutasítva | számpontosság |
| duplikált kulcs a `desired`/`observed`/`config`-ban | `validation` | szigorú dekódolás |
| modulverzió/`contract_digest` változik | ELTÉRŐ `plan_digest` | kontraktus-digest teszt |
| belsőleg konzisztens, de nem jóváhagyott terv | **M4a önmagában NEM utasítja el** (M4b) | korlát-rögzítő teszt (lásd lent) |
| ugyanazon terv ismételt végrehajtása | **M4a nem garantál egyszeri felhasználást** (M4b) | korlát-rögzítő teszt (lásd lent) |

Pozitív kontrollok: az érvényes, változatlan terv egyszer fut; az M1/M3/M5 kimenetei és a válaszszemantika változatlan.

**Korlát-rögzítő tesztek (javaslat, tulajdonosi döntéshez):** két, kifejezetten így elnevezett teszt (`...M4aDoesNotClaimApproval`, `...M4aDoesNotPreventReplay`), amely azt rögzíti, hogy egy önmagában konzisztens, soha nem jóváhagyott terv M4a-ban VÉGREHAJTÓDIK, és hogy ugyanaz a kérés kétszer is lefut, a megjegyzésben: „M4b feladata; ez nem védelem". Cél: hogy az M4a tesztkészletéből senki ne vonja le, hogy van jóváhagyás- vagy replay-védelem. Az M4b ezeket átfordítja.

Mutáns-terv: dimenziónként az összehasonlítás kihagyása (mind bukjon); a digest egy-egy bemenetének elhagyása; keretezés nélküli összefűzés; float64-kanonizálás visszaengedése; a `plan_id` alias visszaengedése; a duplikált kulcs elfogadása; az újra-levezetés kihagyása.

## 6. Hatás a meglévő tesztekre és hívókra (olvasott/mért)

- Az `Execute`-ot hívó tesztek mind a régi alakot használják: `executeRequest{` literál 17 helyen 9 fájlban (a #39/#40-es tesztek 8 literálja is). Minden Execute-teszt javításra szorul (`desired`, `observed`, digestek, `config`=`desired`).
- Javasolt megoldás: egyetlen tesztsegéd, amely VALÓDI `Plan()` hívással állítja elő a tervet és a digesteket, így a tesztek a valós folyamatot használják, nem kézzel gyártott digestet.
- Az `Execute` raw JSON-t használó valós-WASM tesztek (`TestHostLoadExecute*`, relay-integrációs tesztek, `execute_create_id_guest_test`) szintén a segédet kapják; a CI-ben a négy kötelezett valós-WASM tesztnek PASS-nak kell maradnia.
- A `manual_real_oci_test.go` harness és a `docs/design/manual-verification.md` parancsai bővülnek (opt-in, valós OCI ellen nem mérve).
- Az ABI `describe` nem tartalmaz kérés-sémát (nem mért módosítás szükségesség); a `project.yaml` csak az operációk listáját hordozza — NOT MEASURED, hogy az ABI-szerződés-ellenőrzés (`verify_release`) érinti-e.

## 7. Nyitott döntések (kicsik)

- **D-M4a-1:** a mezőnév marad `plan_digest`, vagy `execution_plan_digest` a névütközés ellen (1. szakasz)?
- **D-M4a-2:** a `Plan` új, kötelező `target` bemenete: az `Execute`-tal azonos ellenőrzés (`host`, `key_id` nem üres) a `Plan`-ben is?
- **D-M4a-3:** a noop-döntés (F-M4a-1) javítása ugyanebben a PR-ban (pontos kanonizálás, viselkedésváltozás) vagy külön?
- **D-M4a-4:** a két korlát-rögzítő teszt (5. szakasz).
- **D-M4a-5:** a `provider_operations[].reason` és a `notes` kimaradása a digestből (javasolt: kimarad).

## 8. Amit az M4a NEM állít

Nem állítja, hogy a terv jóváhagyott, hogy a hívó jogosult, hogy a `key_id` a megfelelő tenanté, hogy a jóváhagyás egyszer használható, hogy a `Plan` bemenetei hitelesek: ha a hívó egyszerre módosíthatja a tervet, a `desired`-et és a digestet, belsőleg konzisztens új tervet kap. Mindez M4b (Relay-oldali hitelesített jóváhagyás, felhasználás-nyilvántartás, futási kontextus), majd M4c (aszinkron folytatás). A Relay nem módosult; a WASM-release, az aláírás és a production-integráció HOLD.

## 9. Következő

1. A fenti D-M4a-1…5 döntés (kicsik).
2. M4a implementációs Draft PR RED/GREEN-nel, mutánsokkal, a meglévő Execute-tesztek javításával, külön review-ra, push csak kifejezett szóra.
3. Párhuzamosan (külön, dokumentációs): a Relay-követelmények (hitelesített futási kontextus; jóváhagyás-ellenőrzés felhasználással; replay-nyilvántartás; bizonyíték a ProofTrace-be) felvétele a `relay-requirements.md`-be — Relay-kód nélkül.
