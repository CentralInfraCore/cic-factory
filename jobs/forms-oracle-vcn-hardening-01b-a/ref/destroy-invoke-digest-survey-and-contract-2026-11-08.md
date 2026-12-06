# Destroy és Invoke: felmérés, digest-szerződés javaslat, bizonyítási korlátok (2026-11-08)

Csak felmérés és terv. Implementáció NINCS; a modul repo és a Relay nem változott (a probe csak scratch-ben futott, az élő OCI-t nem érintette).
Bázis: modul `devel` = `f48246e` (#44 mergelve). Probe-ok: `di-probe-source-2026-11-08.go.txt` (kimenet: `di-probe-output-2026-11-08.txt`), `di-raw-probe-source-2026-11-08.go.txt`.
Állapotosztályok: **ORCH_MEASURED** (ezen a gépen lefuttatva, mock host-seamen), **olvasott** (forrásból), **NOT MEASURED**, **concept**.

A három elkülönített eredmény, a kért sorrendben: 1. mért jelenlegi viselkedés, 2. javasolt szerződés, 3. bizonyítási korlátok. Utána a D5-nek rögzítendő céladat-eredet, a negatív mátrix és a nyitott döntések.

## 1. Mért jelenlegi viselkedés

### 1.1 Forrás (olvasott, `provider.go` @ `f48246e`)

**Destroy.** `resolveOp(kind, roleDelete, binding)` → az adott kind EGYETLEN delete-szerepű műveletét oldja fel (`DeleteVcn`, `TerminateInstance`, ...). Az M1 id-ellenőrzés fut (jól formált OCID kell). Nincs terv, nincs digest, nincs `desired`/`observed`. Törzs nincs (`nil`); az `If-Match` a `binding.revision`. 404 → `not-found` rövidzár. Az eredmény egy lépés, digest-visszhang nélkül.

**Invoke.** A kérés: `kind`, `operation`, `config` (payload), `binding`. Az `operation` a kind registryjének BÁRMELY művelete (`c.operations[req.Operation]`): a szerepét (`role`) nem nézi. A törzs: `config.data` bájtjai VÁLTOZATLANUL (`body = []byte(req.Config.Data)`), `{}` ha a `config` hiányzik. Nincs mezőszűrés, nincs típusellenőrzés a művelet mezőire, nincs ismétlődő-kulcs ellenőrzés. Az M1 id-ellenőrzés fut, az M3/M4a kapuk NEM (azok az `Execute`-é).

**renderBody (az Execute törzse).** Szerepenként szűr: create = a kontraktus minden jelen lévő mezője; update = csak a `mutable` mezők; action = csak azok az `action-managed` mezők, amelyek `action`-ja a műveletnév; delete = nincs törzs; egyéb (pl. read) = `{}`. Az objektum felső szintjét `json.Marshal` építi újra (kulcsok rendezve).

### 1.2 Mérés: mit kap a modul és mit ír alá/küld el (ORCH_MEASURED)

**Ugyanazzal a kéréssel, egyetlen dimenziót változtatva:**

| Belépési pont | Változtatás | aláírás | provider-kérés | Mi ment ki |
|---|---|---|---|---|
| Destroy | (alap) | 1 | 1 | `DELETE …/vcns/<id>`, törzs nincs, `If-Match` = revision |
| Destroy | csak `resource_id` | 1 | 1 | másik erőforrás |
| Destroy | csak `host` | 1 | 1 | másik régió hostja |
| Destroy | csak `base_path` | 1 | 1 | `/20990101/…` |
| Destroy | csak `key_id` | 1 | 1 | másik kulcsazonosító az aláírásban |
| Destroy | csak `revision` | 1 | 1 | `If-Match: etag-STALE` |
| Invoke | (alap `ChangeVcnCompartment`) | 1 | 1 | `POST …/actions/changeCompartment` + a kapott törzs |
| Invoke | csak `resource_id` / `host` / `base_path` / `key_id` / `revision` | 1 | 1 | mind lefut, az adott érték megváltozva |

**Az `operation` szerepe Invoke-ban (a legfontosabb mért lelet):** ugyanazzal a kapuval, 1 aláírással és 1 kéréssel lefut

| `operation` | registry-szerep | Mi ment ki |
|---|---|---|
| `DeleteVcn` | delete | `DELETE …/vcns/<id>`, a kapott törzzsel |
| `UpdateVcn` | update | `PUT …/vcns/<id>`, a kapott törzs (mezőszűrés nélkül) |
| `CreateVcn` | create | `POST …/vcns`, a kapott törzzsel |
| `GetVcn` | read | `GET …/vcns/<id>`, törzzsel |
| `AddVcnCidr` | action | `POST …/actions/addCidr` |

Tehát az Invoke jóváhagyás- és terv nélküli út UGYANAZOKHOZ a műveletekhez, amelyeket az Execute kapui védenek (M3 név/metódus/útvonal/szerep, M4a újra-levezetés). Az M4a-val elért terv–cél kötés ma csak az `Execute`-ra igaz.

**Törzs: mit kap a modul és mit küld (nyers kérésszövegen mérve, `di-raw-probe`):**

| A `config.data` | A elküldött törzs |
|---|---|
| belső szóköz és kulcssorrend | változatlanul (csak a külső szóközt vágja le) |
| duplikált kulcs (`compartmentId` kétszer, két értékkel) | **mindkettő kimegy** |
| u-escape (`\u00e9`, `\u003c`) | ahogy írva (escape marad) |
| `9007199254740993`, `1.0` | ahogy írva |
| JSON `null` | `null` |
| tömb, szöveg | tömb, szöveg |
| a művelet mezőin kívüli mezők (`displayName`, `lifecycleState`) | **mind kimegy** |
| `config` hiányzik | `{}` |
| nem JSON (a teljes kérés nem JSON) | a kérés érvénytelen, nincs aláírás |

Az Execute `renderBody`-ja ezzel szemben mezőt szűr: ugyanabból a bemenetből `ChangeVcnCompartment` → csak `compartmentId`, `UpdateVcn` → csak `displayName`, `CreateVcn` → `compartmentId` és `displayName`, `DeleteVcn` → nincs törzs, `GetVcn` → `{}` (ORCH_MEASURED, `renderBody` hívás). Vagyis ugyanarra a műveletre az Execute és az Invoke MÁS törzset küld ugyanabból a bemenetből: az Invoke szűretlenül.
(Az Invoke-ra a bemeneti és az elküldött törzs között tehát nincs átalakítás, ami éppen a gond: amit a hívó ír, az megy.)

**Visszajátszás: az idempotencia és az egyszeri jóváhagyás külön (ORCH_MEASURED):**

| Eset | Eredmények | aláírás | provider-kérés |
|---|---|---|---|
| Destroy ugyanaz a kérés 3×; a provider 204, majd 404 | `ok`, `not-found`, `not-found` | **3** | **3** |
| Invoke ugyanaz a kérés 5× | mind `ok` | **5** | **5** |

A másodikra a `not-found` a provider idempotens viselkedése (az erőforrás már nincs meg), de a modul minden alkalommal újra aláír és újra küld: az egyszeri jóváhagyás megsértésének ez a mérőszáma (`sign` és `actuate`), nem a provider válasza. Egy ismételt Invoke ráadásul újabb mellékhatást okozhat.

### 1.3 Fogyasztók (D-M4-6 mintájára)

A helyben klónozott CentralInfraCore repókban és a workdir `tools/`-ában NINCS a modul `destroy`/`invoke` belépési pontjának fogyasztója; csak a modul saját tesztjei és a manuális harness használja. NOT MEASURED: a nem klónozott repók és más környezetek.

## 2. Javasolt szerződés (concept)

### 2.1 Elv

Ugyanaz, mint az M4a-ban: az approval EGY értéket nevez, a modul ezt az értéket a kérés tényleges tartalmából SZÁMOLJA, és az aláírás előtt összeveti a kapottal. Mit bizonyít ez: hogy az a dolog, amit jóváhagytak, az, amit a modul aláír és elküld. Hogy jóváhagyták-e, azt nem.

Egységes mezőnév: mindhárom belépési pontnál `execution_digest` (az `Execute`-é már az); a három fajtát a digest-envelope `v` tartomány-címkéje különbözteti meg, így egy érték soha nem téveszthető össze másikkal.

### 2.2 Envelope-ok (`cic-canonical-json/1`, szerkezeti keretezés, nincs összefűzés)

**Destroy** — `v` = `cic-oracle-destroy/1`. Tagok: `action` (= `destroy`), `contract` (a kind kontraktus-digestje, M4a), `kind`, `operation` (a feloldott registry-művelet: `name`, `method`, `path`, `role`), `target_digest` (az M4a `target_digest` modellje: `host`, `base_path`, `key_id`, `resource_id`, `revision`), `v`.

**Invoke** — `v` = `cic-oracle-invoke/1`. Tagok: `action` (= `invoke`), `body`, `contract`, `kind`, `operation` (név, metódus, útvonal, szerep), `target_digest`, `v`.

A `target_digest` ugyanaz a függvény, mint az M4a-ban (`cic-oracle-execution-target/1`). A teljes digest ettől függetlenül a művelet típusát, a kindot, a registry műveleti szerződését és a célt is lefedi.

### 2.3 Az Invoke törzse: a szemantikát kötjük, nem a szöveget

A mért lelet (1.2) miatt a törzsnek a digestelt értékből KELL következnie, nem a hívó szövegéből:

1. **Csak `action` szerepű művelet.** Az Invoke csak a registry `action` szerepű műveleteit futtatja; delete/update/create/read elutasítva (`validation`, `operation`). Az ezekre való utak az Execute, a Destroy és az Observe. Ez zárja a mért megkerülést.
2. **A törzs JSON-objektum**, nem tömb, szöveg vagy `null`.
3. **Csak a művelet deklarált mezői** (`action-managed` mezők, amelyek `action`-ja a műveletnév). Más mező elutasítás, NEM csendes eldobás: a jóváhagyott és a szándékolt ne válhasson szét.
4. **Szigorú, kanonizálható JSON** (`cic-canonical-json/1`): duplikált kulcs, határ túllépése, hibás szám elutasítva.
5. **A küldött bájtok a digestelt értékből következnek egyetlen függvénnyel:** `wire(kanonikus érték)`. A digest a kanonikus értéket köti; a modul pontosan `wire(...)`-t küldi, és egy teszt rögzíti, hogy `kanonikus(elküldött bájtok)` = a digestelt érték. Ezzel a "ténylegesen elküldött HTTP-törzs szemantikája" kötött, nem a bemeneti szöveg.
6. **A `wire` számformája nyitott döntés (D-DI-3):** (a) a kanonikus `<digits>e<exp>` forma (pl. `1e0`) — érvényes JSON, de egy provider egész típusú mezőnél elutasíthatja az exponenciális alakot; (b) *sima tizedes forma*, ha veszteség nélkül és korlátozott hosszal lehetséges (`1`, `0.5`, `100`), különben elutasítás — ajánlott. NOT MEASURED: hogy az OCI melyiket fogadja el; ezt mérés nélkül nem állítjuk.

### 2.4 Mit ellenőriz a modul az aláírás előtt

A `destroy` és az `invoke` kérés kapja az `execution_digest` mezőt (kötelező). A modul:
1. feloldja a műveletet a registryből (Destroy: a delete-szerep; Invoke: a megnevezett `action` művelet, szerepellenőrzéssel);
2. ellenőrzi a célt (`checkTarget` az M4a-ból: `host`, `key_id` kötelező, mezőhatár, jól formált `resource_id`; itt a `resource_id` MINDIG kötelező);
3. Invoke-nál ellenőrzi a törzset (2.3);
4. kiszámolja az `execution_digest`-et, és egyezést követel;
5. csak ezután az első `sign`; az eredmény visszhangozza az `execution_digest`-et.

Elutasítás: `validation`, nulla `sign`, nulla `actuate`, a mezőút megnevezi a dimenziót. Ez ugyanaz az ABI-törés, mint az M4a-nál (a digest nélküli régi kérés elutasítva); fogyasztó nincs (1.3).

### 2.5 Nincs terv

A `destroy` és az `invoke` NEM `Plan`-ből származik: nincs `desired`/`observed`, nincs újra-levezetés. A "levezetés" itt a registry-feloldás és a törzs szabályai. Az approval tárgya a kérés tartalma, nem egy diff eredménye. Ennek következménye: a modul nem tudja eldönteni, hogy az adott törlés SZÜKSÉGES-e (az a Relay policyé).

## 3. Bizonyítási korlátok

| Állítás | Ki bizonyíthatja |
|---|---|
| A kérés tartalma = amiből a digest készült; a törzs szemantikája kötött; a művelet a registry szerinti `action` | **a modul** (újraszámolás, 2.4) |
| A `host`, `base_path`, `key_id`, `resource_id`, `revision` a digestben szereplő értékek | **a modul** (újraszámolás) |
| Hogy ezek a helyes OCI-környezetet, tenantot, erőforrást jelölik | **nem a digest**: Relay/D5 (4. szakasz) |
| Hogy valaki jóváhagyta, és kicsoda, milyen policy szerint | **a Relay** (R7) |
| Egyszeri felhasználás, konkurens kérések, UNKNOWN | **a Relay** (R8); a mért 3×/5× aláírás ennek hiánya |
| Hogy a kimenő HTTP-kérés tényleg az, amit a modul összeállított | **a Relay host-határa** (R7, F1): a `sign`/`actuate` a guest bájtjait kezeli, a modul önmagában nem őrzi |
| Hogy a Destroy/Invoke egyáltalán jóváhagyás nélkül ne legyen hívható | **a Relay** (R10): a modul digestje csak ELŐFELTÉTEL, nem kényszer |

A modul-oldali digest tehát azt teszi lehetővé, hogy a Relay egy konkrét, tartalom-kötött értéket hagyhasson jóvá. Önmagában nem akadályozza meg, hogy egy hívó digest nélkül más úton (a host-határon át) hasson a providerre.

## 4. D5-nek rögzítendő: a céladatok eredete és hitelesítője

A digest az értékeket köti össze, nem igazolja, hogy a megfelelő OCI-környezetet vagy jogosultságot jelölik. A D5 szerződésnek mezőnként rögzítenie kell, honnan származik az érték és ki hitelesíti:

| Mező | Ma (mért/olvasott) | D5-ben tisztázandó |
|---|---|---|
| `host` | a hívó adja a `binding`-ban; mind a 11 mért változtatás lefutott; az egyetlen host-oldali korlát a Relay egress-engedélylistája (host/metódus/útvonal/port a modul manifestből, olvasott) | honnan származik (régió/realm), ki hitelesíti, és a manifest hosztlistája hogyan kapcsolódik az approvalhoz |
| `base_path` | a hívó adja, az útvonal elé kerül ellenőrzés nélkül (Observe/Execute/Destroy/Invoke); csak a Poll szigorú (`/` + 8 számjegy) | a szolgáltatás API-verziója honnan jön (registry), és üres érték esetén mi a szabály (a Poll-alias ma a hívótól veszi a verziót) |
| `key_id` | a hívó adja; az `Authorization` fejlécben a modul írja bele; a tényleges aláírást a Relay saját Vault-kulcsa adja (`deps.sign`) | a kulcs és a tenant/szereplő kapcsolata: a Relay dolga (M4b); a modul csak a névről tud |
| `revision` | a hívó adja (Observe etag-je); a digest köti | a frissesség a digestből nem következik; az observed állapot időbélyege/forrása kell hozzá |

## 5. Negatív tesztmátrix a későbbi implementációhoz

Mindegyik: `validation`, nulla `sign`, nulla `actuate`, hacsak nincs másképp jelölve.

- Destroy és Invoke: a jóváhagyott kérés után egyetlen dimenzió változik (`resource_id`, `host`, `base_path`, `key_id`, `revision`) → elutasítás (mind az 5×2 eset, a mért táblának megfelelően).
- hiányzó, értelmetlen vagy másik művelet/kind digestje; egy `Execute`-digest (`v` = execution) Destroy/Invoke-hoz → elutasítás (domain-szeparáció).
- Invoke: `DeleteVcn`, `UpdateVcn`, `CreateVcn`, `GetVcn` mint `operation` → elutasítás (szerepellenőrzés); ismeretlen művelet; másik kind művelete.
- Invoke törzs: tömb, szöveg, `null`, deklarálatlan mező, duplikált kulcs, határ túllépése → elutasítás.
- Invoke törzs szemantikája: azonos érték másik írásmódban (szóköz, kulcssorrend, escape, `1`/`1.0`) → AZONOS digest és AZONOS elküldött bájtok; különböző érték (`2^53` vs `2^53+1`) → eltérő digest; az elküldött bájtok kanonikus alakja = a digestelt érték.
- a kimenő kérés: a mock seamen a method/URL/törzs/`If-Match`/`key_id` pontosan a digestelté (nem csak a státusz).
- kézzel szerkesztett kérésszöveg (a mért dimenziók szövegszinten) → elutasítás.
- korlát-rögzítő tesztek (mockolt hoston): önmagában konzisztens, soha nem jóváhagyott destroy/invoke lefut; ugyanaz a kérés többször lefut (`sign` és `actuate` számmal, nem a provider válaszával): az M4b fordítja át.
- friss WASM guest: a négy kötelezett valós-WASM teszt marad, és destroy/invoke is fusson át a guesten.

## 6. Nyitott döntések

- **D-DI-1:** az Invoke csak `action` szerepet futtat (javasolt: igen; ez bontja a mért megkerülést).
- **D-DI-2:** idegen mező az Invoke törzsében: elutasítás (javasolt) vagy csendes eldobás.
- **D-DI-3:** a `wire` számformája (2.3/6.), mérés nélkül nem dönthető el.
- **D-DI-4:** egységes `execution_digest` mezőnév, `v` címkével különböztetve (javasolt).
- **D-DI-5:** a digest nélküli régi `destroy`/`invoke` kérés tartós megtartása: nem (javasolt; fogyasztó nincs).
- **D5-sorrend:** a 4. szakasz táblája a D5 bemenete.

## 7. Nem állítom

Nem állítom, hogy a Relay bármelyik része ma jóváhagyást kényszerítene a `destroy`/`invoke` fölött; hogy a modul-oldali digest elég a megkerülés ellen; hogy az OCI elfogadja a javasolt `wire` számformát; hogy az Invoke szerepellenőrzése nem vág el valós, ma használt műveletet (nincs ismert fogyasztó, de nem teljes a felmérés). A WASM-release, az aláírás és a production-integráció HOLD.
