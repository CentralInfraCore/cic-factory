# A `binding.resource_id` szerződése — tervezet (NEM alkalmazva)

**Állapot:** tervezet a tulajdonosi döntéshez. A felhatalmazás: GO a szerződés kidolgozására, **implementáció és push nélkül**. Nincs kódváltozás, nincs commit a modul repóban, nincs PR. A végleges szöveg angol dokumentumként, egy modul-repó PR-ban jönne, a jóváhagyás után.
**Cél:** a `binding.resource_id` útja `provider-válasz/hívó -> binding -> útvonal -> aláírt kérés` három külön kérdésre bontva, mindegyiknek egy felelős komponensével és a mai állapotával.

## 0. Bizonyíték-osztályok és kontextus
- **KB (cic-graph):** a boot sequence lefutott (`kb_status`: betöltve, 7830 chunk). A KB **2026-10-16T18:31Z-i pillanatkép**; a modul benne a `5d0a327`-nél áll (nincs benne a #33-#38), a Relay a `55a899f`-nél. Csak tájékozódásra használtam, állítást nem alapozok rá.
- **Relay (CIC-Relay, olvasásra, nem módosítottam):** az élő forrás `55a899f` (`main`, csak egy `.vscode/` untracked könyvtár). Minden Relay-állítás a forrás elolvasásán alapul, nem grepen. Origin újabb commitjait nem fetch-eltem.
- **Modul:** a merge-elt `devel` fája (`3463e377…` a #36 után, a #38 utáni fa `d0866c96…`; a mért munkafa a #38 head fája).
- **Mérések:** scratch másolaton. A Relay-mérés a Relay öt tiszta egress-függvényének **szó szerinti másolata** (nem a lefordított relay), ezt jelölöm.

## 1. A binding ma (tényállás, a forrásból)
`execBinding` = `{host, base_path, key_id, resource_id, revision}`; a modul a hívótól kapja az `observe/execute/invoke/destroy` kérésben.
| Művelet | Honnan jön a metódus és az útvonal | Mit követel a bindingből | Mit ellenőriz a `resource_id`-ról |
|---|---|---|---|
| `Observe`, `Invoke`, `Destroy` | a modul **saját registryjéből** | `host`, `key_id`, `resource_id` nem üres (a `Destroy` az őrt a `resolveOp`-on át kapja) | csak azt, hogy nem üres |
| `Poll` | metódus fix `GET`; az útvonal a kérés `path` mezője, **szó szerint** | `host`, `key_id`, `path` nem üres | nincs `resource_id`; az útvonal alakját nem ellenőrzi |
| `Execute` | a kérés `plan.provider_operations[]` elemeiből, **közvetlenül** | csak `host`, `key_id` (egy create-nek nincs id-je) | semmit; nem hasonlítja a registryhez, a `plan_id`-t nem ellenőrzi |
A `resource_id` a `templatePath`-ban kerül az útvonalba (`{vcnId}`, `{subnetId}`, `{instanceId}`); a `templatePath` véges és szó szerint illeszt (a #36 F1 óta), de **nem escape-el**. A create-válaszból érkező id ma szigorúan validált (`wellFormedOCID`, `f25aca5`); a **hívó által adott** id nem.

## 2. Három réteg: kérdés, felelős, mai állapot
| Réteg | Kérdés | Felelős | Mai állapot | Bizonyíték |
|---|---|---|---|---|
| **L1 szintaktikai érvényesség** | az id a várt típusú, biztonságosan útvonalba helyettesíthető OCID? | **a provider modul** | create-válasz id: **implemented**. Hívó által adott `binding.resource_id`: **concept** (csak nem-üres) | `provider.go` `createdResourceID`/`wellFormedOCID`; az Observe/Invoke/Destroy őrei csak `== ""`-t néznek |
| **L2 erőforrás-azonosság** | a bindingben lévő id a **jóváhagyott művelet célobjektuma**? | a modul **konzisztenciát ellenőriz**; a hitelességet NEM tudja megállapítani (nincs kulcsa jóváhagyás ellenőrzésére) | **concept**: semmi nem köti a célt a tervhez | `planHash` = sha256(kind, desired, observed) és **nem tartalmaz binding-adatot**; az `Execute` a `plan_id`-t nem ellenőrzi |
| **L3 végrehajtási jogosultság** | a Relay hitelesített kontextusa engedi ezt a műveletet ezen az erőforráson? | **a Relay** (nem a provider) | modul-szintű egress: **implemented, durva**. Erőforrás-szintű engedélyezés és hitelesített kontextus a modulnak: **concept** | lásd 3. (ii) és 5. |
Az L1 a provider közvetlen felelőssége. Az L2-ben a modul csak az **egyezést** ellenőrizheti; azt, hogy a terv valóban jóváhagyott, a Relay/orchestrátor dolga. Az L3-at a modul nem tudja kikényszeríteni, ezért nem is szabad rá hagyatkozni.

## 3. Mérések (ORCH_MEASURED)
**(i) Hatáselemzés az L1-re.** A modul tesztjeiben binding-id-ként 5 különböző azonosító szerepel (`ocid1.vcn..z`, `ocid1.vcn.oc1..xyz`, `ocid1.vcn..x`, `ocid1.vcn..gone`, `ocid1.instance..z`; 14 használat). A szigorú `wellFormedOCID` mind az ötöt **elfogadja**; a szándékosan rossz típusút (`ocid1.compartment..c` a `vcn` kindhez) elutasítja. Az L1 bevezetése a meglévő binding-fixture-öket nem töri el.
**(ii) A Relay egress-ellenőrzése** (a `cic_flow_manifest.go` öt függvényének szó szerinti másolata; a `makeActuateFn` a `url.Parse` után `allows(method, Hostname, port, u.Path)`-t hív, `u.Path` **nem normalizált**, `pathAllowed` **előtag-egyezés**):
| Eset | Eredmény |
|---|---|
| a modul VALÓDI manifestje (`*.oraclecloud.com`, GET/POST/PUT/DELETE/PATCH, nincs `paths`): egy VCN olvasása | engedi |
| ugyanez: egy **másik típusú** erőforrás törlése (`DELETE /20160918/subnets/...`) | engedi |
| ugyanez: másik régió host | engedi |
| szűkített policy (`paths: ["/20160918/vcns/"]`, csak GET): a szándékolt út | engedi |
| szűkített policy: idegen típus | tiltja |
| szűkített policy: `.../vcns/<id>/../../subnets/x` | **engedi** (az előtag illeszkedik) |
| szűkített policy: `.../vcns/a/%2e%2e/%2e%2e/subnets/x` | **engedi** (`u.Path` dekódolva `..`; a vezetéken a kódolt alak marad) |
Következmény: a Relay a modul manifestje alatt **sem erőforrás-szinten, sem típus-szinten** nem korlátoz egy OCI hoston belül; és még egy szűkített `paths` szabály sem védene `..` ellen, mert nincs útvonal-normalizálás. Azt nem mértem, hogy az OCI szerver normalizálja-e a `..`-t; ezt nem állítom.
**(iii) Az `Execute` hívó által választott művelete.** Egy registryben nem szereplő `{Operation:"NotInTheRegistry", Method:"DELETE", Path:"/subnets/{vcnId}"}` plan-elemmel az `Execute` `succeeded` eredménnyel **elküldte** a `DELETE https://iaas.eu-frankfurt-1.oraclecloud.com/20160918/subnets/ocid1.vcn.oc1..a` kérést. Az `Execute` tehát a tervet "jóváhagyottnak" tekinti.

## 4. Javasolt szerződés-szabályok (döntésre)
**A provider modul felelőssége**
- **M1 (L1, kis változtatás).** Az `Observe`, `Invoke`, `Destroy` és az `Execute` minden nem-create lépése MUST validálja a `binding.resource_id`-t ugyanazzal a validátorral, mint a create-válasz id-t (a kind típusa, karakterkészlet, hossz), **mielőtt** bármi aláírásra vagy küldésre kerül. Hiba: `validation` osztály, `field_path: binding.resource_id`, **0 provider-kérés**.
- **M2 (L1, kész).** A `templatePath` MUST véges és szó szerint illesztő (a #36-ban megvan, tesztelve).
- **M3 (L2, szerződésváltozás).** Az `Execute` MUST minden terv-elemet a kind registryjével összevetni (ismert műveletnév; a metódus és a sablonos útvonal egyezik), és az eltérőt elutasítani. Zárja a 3. (iii) hiányt. Hatáselemzés **még nincs**: a teszt-tervek terv-elemeit kell a registryhez mérni, mielőtt bevezetjük.
- **M4 (L2, szerződésváltozás).** A terv MUST tartalmazza a célt (`plan.target = {kind, resource_id}`; create-nél üres), a cél része legyen a `plan_id` hash-ének, és az `Execute` MUST elutasítani, ha a `binding.resource_id` nem egyezik a terv céljával. Ehhez a `plan-request`-nek hordoznia kell a célt. Ez az execution-plan alakját és az ABI-dokumentumot változtatja.
- **M5 (L1, javaslat).** A `Poll` útvonala ma teljes egészében a hívó választása (fix `GET`, de bármely útvonalra a binding hostján, aláírva). Az útvonal MUST work-request-útvonal alakú legyen; a pontos alak döntés tárgya. Hatáselemzés és mérés még nincs.
- **Nem cél:** a modul nem hitelesíti a hívót, és nem ellenőrzi a jóváhagyás aláírását.

**A Relay felelőssége (követelmény, nem kód innen; a Relay innen read-only)**
- **R-a (L3).** A modulnak átadott végrehajtási kontextus MUST hitelesített állítás legyen, amely megnevezi a futást, a műveletet, a kindot, a **célerőforrást** és a `plan_id`-t. Ma ez a `step.ComponentID` szöveg, amit a modul egyik művelete sem olvas.
- **R-b (L3).** Az egress-engedélyezés SHOULD futásonként, a jóváhagyott műveletre szűkíthető legyen (pontos metódus, normalizált útvonal), nem csak modul-szintű host-glob. A `pathAllowed` előtag-egyezés előtt útvonal-normalizálás kell.
- **R-c (L3).** A jóváhagyás ellenőrzése (a `plan_id` aláírása) MUST megtörténni, mielőtt a modult `execute`-tal meghívják; ezt a modul nem végzi el.
Ezek a modul `docs/design/relay-requirements.md`-jébe kerülnének új `R#` bejegyzésként (a legenda szerint: `needed`/`nice`), relay-forrásból vett bizonyítékkal.

## 5. Szomszédos hiányok (ugyanaz a bizalmi határ, nem a `resource_id`)
- **A Relay nem hajtja meg a provider-műveleteket.** A cabinet WASM-ága csak `init/process/get/notify`-t támogat, minden másra `does not support operation` a hiba; a `callGuest`-nek pontosan négy hívója van. Ezért binding-ot és tervet **ma semmi nem épít** a Relay oldalon: az end-to-end út (intent -> terv -> `execute` -> visszaolvasás) **nincs bekötve** (concept). A modul `auth` argumentumát (`step.ComponentID`) egyetlen művelet sem olvassa (`grep -w auth`: csak a szignatúrák).
- **A `Poll` útvonala** (lásd az 1. táblázatot és M5): egy aláírt, tetszőleges útvonalú `GET`-primitív a binding hostján; a Relay egress-e (3. (ii)) a modul manifestje alatt ezt sem korlátozza.
- **`binding.host`, `base_path`, `key_id`, `revision`** ugyanide tartoznak (a `revision` az `If-Match` fejléc értéke). A host szűrését ma csak a Relay egress-e végzi. Javaslat: külön, testvér-szakasz és külön PR, ne ez a szerződés.
- **R3 állapota** (a modul doksija szerint "mostly done"): a manifest-kötés, `abi.imports ⊆ manifest`, a buildHash-integritás él; a teljes `cicSign` ellenőrzés a CA-lánc bootstrap után hátra van.

## 6. Hatáselemzés
- **M1:** a meglévő binding-id-k mind átmennek (3. (i)); az Observe/Invoke/Destroy/Execute-nem-create ma elfogadott, de nem OCID-alakú id-ket kezdené elutasítani (valódi OCI-id-ket nem). Viselkedésváltozás: igen, szűk és szándékolt.
- **M3, M4:** szerződésváltozás (az `Execute` elutasít, ami ma lefut; a terv alakja bővül). A korrekt hívók (a `Plan()` kimenetét használók) nem érintettek; a kézzel írt terv-elemek igen. Külön hatáselemzés és külön döntés kell.
- **Relay-követelmények:** a modulra nincs hatásuk; a Relay oldalán külön feladat.

## 7. Javasolt PR-sorrend és tesztterv (később, külön GO-val)
1. **PR-A, M1:** az L1-validáció a négy műveleten. Tesztek (kimenet-szintűek): rossz típusú, nem OCID-alakú, `/`, `?`, `#`, `%`, `{`, szóköz tartalmú id minden műveleten -> `validation`, `field_path`, **0 kérés**; a meglévő fixture-ök zöldek; mutáns: az egyik művelet validációja kiesik -> RED.
2. **PR-B, M3:** az `Execute` registry-összevetés (előtte a terv-elemek mérése).
3. **PR-C, M4 + ABI-dokumentum:** a terv célja és a `plan_id`; külön ADR.
4. **Docs-only PR:** a Relay-követelmények (R-a, R-b, R-c) a `relay-requirements.md`-ben.

## 8. Döntések a tulajdonosnak
- **D1.** A három réteg és a felelősök (4. és 2.) elfogadása így.
- **D2.** Az M1 hatóköre: mind a négy művelet egy PR-ban (javaslat), vagy műveletenként; és az M5 (`Poll` útvonal) ugyanebben a PR-ban vagy külön.
- **D3.** Az M3 és az M4 szerződésváltozás: külön PR-ok, külön ADR; és az L2 mintája: a terv hordozza a célt (M4, javaslat), vagy külön aláírt jóváhagyási dokumentum.
- **D4.** A Relay-követelmények (R-a..R-c) felvétele a `relay-requirements.md`-be.
- **D5.** A `host`/`base_path`/`key_id`/`revision` testvér-szakasza: ugyanebben a szerződésben vagy külön.

## 9. Nyitott / verifikálandó
- Az OCI szerver viselkedése `..`/`%2e%2e` útvonalra: nem mértem.
- A Relay origin újabb commitjai (a `55a899f` utáni állapot) nincsenek ellenőrizve; a KB pillanatkép 2026-10-16-i.
- A `cicSign` teljes ellenőrzésének mai állapota a Relayben.
- Az M3 hatáselemzése (a tesztek terv-elemei vs. registry) még hátra van.
- Ez a tervezet nem implementáció és nem jóváhagyás; a WASM-release, az aszinkron create B/C és a Factory-integráció korábbi korlátai változatlanok.

## 10. Állapot 2026-11-08 késő — a tulajdonosi döntések és a megvalósulás

A fenti szakaszok a döntés ELŐTTI tervezetet rögzítik; ez a szakasz a döntéseket és azok megvalósulását. A tervezet többi része változatlan, hogy a döntés alapja látható maradjon.

| Döntés | Határozat (tulajdonos) | Megvalósulás |
|---|---|---|
| D1 | GO, finomítással: három réteg; az L2 két részre bomlik — provider-oldali konzisztencia vs. Relay-oldali jóváhagyás/szándék/futás-kötés; az L3 Relay kötelező végrehajtási kapu; a provider-ellenőrzések független védelmi rétegek | rétegmodell elfogadva; L2/L3 Relay-fele concept (lásd M4 felmérés 2. szakasz) |
| D2 | GO: M1 EGY célzott PR; Observe, Invoke, Destroy és a nem-create Execute-lépések azonos szabállyal; hibás id → 0 sign/actuate, jó típusú id → változatlan kimenet; a Poll külön | modul #39, merge `3c4c47e` (+ F1 javítás: a döntés a végrehajtott útvonalon, nem a műveletnéven) |
| D3 | GO: M3/M4 szerződés és ADR külön PR-okban, M3 az M4 előtt; M3 hatáselemzés az első lépés | M3: modul #40, merge `afe32c8` (registry-konform Execute; a `read` szerep elutasítva, D-M3-1); M5: modul #41, merge `25c5641` (Poll: `work_request_id` elsődleges, szigorú `path` alias, típus-allowlist nélkül); M4: szerződés és hatáselemzés kész (`m4-plan-binding-contract-and-impact-2026-11-08.md`), ADR/PR még NINCS |
| D4 | GO a `relay-requirements.md` változás TERVEZÉSÉRE | NEM írva. Jelöltek: hitelesített, futáshoz kötött végrehajtási kontextus; jóváhagyás-ellenőrzés a provider-hívás előtt (felhasználással); visszajátszás elleni nyilvántartás; bizonyíték a ProofTrace-be (M4 felmérés 4.1). A Relay-adapter a `init/process/get/notify` és a modul 8 művelete között továbbra is hiányzó integráció |
| D5 | GO külön szerződéstervre (implementáció nélkül): `host`, `base_path`, `key_id`, `revision` | NEM írva. Beérkezett bemenetek: a #41 review szerint üres `base_path`-nál a Poll-alias verzióját a hívó adja (visszamenőleges kompatibilitás; itt végleg rendezendő); az Observe/Execute a `base_path`-t ma is ellenőrzés nélkül fűzi az útvonalba (a Poll már szigorú: `/` + 8 számjegy); az M4 a `key_id`-t és a `revision`-t a célhoz kötendőnek javasolja |

**Sorrend (tulajdonos):** 1) M1 → kész; 2) M3 → kész; 3) M5 → kész; 4) M4 → szerződés kész, implementáció külön GO-ra vár (M4a modul-only, M4b Relay-függő); 5) Relay-integráció → nyitott.

**Frissített nyitott pontok:** az M3 hatáselemzése megtörtént (a meglévő tesztek mind registry-konformak, 0 teszt módosult); az OCI `..`/`%2e%2e` viselkedés továbbra sem mért; a Relay `55a899f` utáni állapota nincs ellenőrizve; a Work Request OCID típus-szegmense nem mért.

**Korlátok (tulajdonos):** production-integráció HOLD (hiányzik a Relay-oldali jóváhagyás és az M4); `module.wasm` újraépítés, aláírás, release HOLD; Factory-job `error` állapota nem megoldott; az aszinkron create B/C nyitott; T3 második példánya NOT BACKED UP.

**M4a (2026-11-08 késő):** a tulajdonos GO-t adott az M4a szerződés véglegesítésére és a függőségi ellenőrzésre (D-M4-1…6 határozatok: M4a külön, modul-only PR; szigorú Execute-bővítés; nincs `plan_id`-alias, mert nincs ismert fogyasztó; a `key_id` célkötés, nem jogosultsági bizonyíték; Relay-követelmények külön dokumentációs változtatás, Relay-kód nélkül). A véglegesített szerződés, a fogyasztó-felmérés és a mért kanonizálási hiba: `m4a-contract-and-dependency-check-2026-11-08.md`. Implementáció még NINCS.
