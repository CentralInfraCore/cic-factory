# Terv: a CI artefaktum-integritási kapujának javítása (szűk hatókör) — NEM alkalmazva

Tervezési dokumentum. A workflow-t (`.github/workflows/ci.yml`), a `mk/wasm.mk`-t, a `module.wasm`-ot és a `project.yaml`-t NEM módosítottuk; a CI jelenleg fagyasztva van, a tényleges módosítás HOLD. A méréseket scratch másolaton végeztük a `devel` fájlfájával megegyező fán (a `9f668ce` fája = a merge-elt `devel` `9b67a61`). A Factory-job `error` marad.

## 1. A probléma (mért)
A `ci.yml` sorrendje: `manifest-verify` → `wasm.build` → `wasm.integrity-verify` → `wasm.repro-probe` → `wasm.test`. A `wasm.build` a `module/module.wasm`-ot a CI munkafában újraépíti és a `project.yaml` `buildHash`-ét újraírja; az integritás-lépés ezután a saját maga írt fájlokat hasonlítja össze. A CI-napló (`42420732750`): `artifact sha256 = buildHash = 1ba26c8c…`, ami nem a committolt `7080b342…`.

| Ellenőrzés | Mit bizonyít | Ma a CI-ben |
|---|---|---|
| a build után írt hash = az új WASM hash | a frissen létrehozott állományok egyeznek | igen (de ez tautológia) |
| a committolt `buildHash` = a committolt WASM hash | a Gitben rögzített artefaktum metaadata konzisztens | **nincs** |
| aláírás-ellenőrzés az artefaktumon | az aláíróhoz köthető, azóta nem változott | **nincs** (lásd 4.) |
| friss WASM Call tesztek | az adott bináris ténylegesen végrehajtja a működést | **nincs** (a 4 teszt SKIP) |

## 2. Negatív kontrollok (ORCH_MEASURED, scratch)
A kapu akkor hiteles, ha mérve tud bukni. Eszköz: `tools.verify_release` (a repóban már megvan, a `make verify-release` hívja, a CI nem), a `wasm.integrity-verify` pontos összehasonlítása, és a `make wasm.build` pontos hatása (`tinygo build` + `tools.compiler set-build-hash`). A függőségek a `requirements.txt` pinjei.

| Eset | `manifest-verify` | committolt-artefaktum ellenőrzés (build előtt) |
|---|---|---|
| N0 a committolt állapot | PASS | PASS (`verify_release`: exit 0, 1–4. lépés PASS; a committolt `module.wasm` sha256 = `buildHash` = `7080b342…`) |
| N1 csak a `module.wasm` módosítva (+1 bájt) | FAIL | FAIL |
| N2 csak a `buildHash` módosítva | FAIL | FAIL |
| **N3 következetlen commit**: új `module.wasm` + frissített MANIFEST-sor, a `buildHash` NEM | **PASS** | **FAIL** |
| **N4 a jelenlegi CI-sorrend az N3 fán**: manifest → `wasm.build` → `wasm.integrity-verify` | PASS | a build felülírja a `buildHash`-t (`690584d9…`), az integritás-lépés **PASS**: a jelenlegi kapu erre az osztályra nem tud bukni |
| N5 a javasolt sorrend az N3 fán (ellenőrzés a build előtt) | PASS | **FAIL**, a CI itt megállna |
| N6 teljesen következetes csere (`module.wasm` + `buildHash` + mindkét MANIFEST-sor) | PASS | PASS (csak aláírás-ellenőrzés fogná meg; lásd 4.) |

Tanulság: a `manifest-verify` az egyetlen fájl módosítását már ma is megfogja; a hiányzó kontroll a *fájlok egymáshoz való viszonya* (committolt hash = committolt metaadat), és a **sorrend**: a build előtt kell futnia.

## 3. A javasolt szűk javítás (három, egymástól független lépés)
**1. fázis (a kérdéses kapu; egy lépés).** A build ELŐTT, a `manifest-verify` mellett fusson a committolt artefaktum ellenőrzése. Két változat:
- *A (minimális):* `make wasm.integrity-verify` a `make wasm.build` ELŐTT. Egyetlen, már létező cél; a mai committolt állapoton PASS.
- *B (újrahasznosítás, ajánlott):* `make verify-release` a build előtt: séma, committolt hash, az ABI-exportok (a committolt `module.wasm`-on futó `go test`), manifest, provenance-jelentés. Már megvan, tesztelt, nem kell új kód; a mai állapoton exit 0. Mellékhatás: a committolt `module.wasm` ABI-exportjait a `project.yaml` ellen is ellenőrzi, tehát egy elavult artefaktum későbbi eltérése valódi jelzés lesz.
- A build utáni, tautológikus `wasm.integrity-verify` lépést érdemes az 1. fázisban a build elé *áthelyezni* (nem megkettőzni), hogy ne maradjon félrevezető azonos nevű lépés.

**2. fázis (külön lépés: a friss WASM tesztelése).** A frissen épített bináris scratch útvonalra épüljön (`tinygo build -o $RUNNER_TEMP/...`), NEM a követett `module/module.wasm` helyére, és NEM írja újra a `project.yaml`-t. Utána `CIC_MODULE_WASM_PATH=<scratch> go test -v` a host-load és a valódi WASM `Call` tesztekre. Ez a négy jelenleg SKIP-elt tesztet valóban lefuttatja a CI-ben, és a `48cac34` óta egy hibás útvonal a futást megbuktatja. A mai in-place `wasm.build` elhagyása vagy átalakítása külön döntés (a további lépések, `wasm.test` és `make test`, a committolt binárison futnának, ami helyi mérés szerint zöld: 81 PASS / 4 SKIP).

**3. fázis (tulajdonosi döntés, nem szűk).** A `wasm.repro-probe` ma két friss buildet hasonlít és "committed"-nek hívja az egyiket; a jelzése félrevezető. Átalakítása/átnevezése külön döntés. A reprodukálható build NEM kötelező feltétel (a teljes-fájl-hash integritási modell önmagában érvényes; a mért eltérés csak a DWARF szekciókban van).

## 4. Amit ez a javítás NEM bizonyít (határjelzés)
- **A committolt binárist a committolt forrásokból építették-e.** A kapu fájl-konzisztenciát bizonyít, nem forrás-kötést; a #36 óta a követett `module.wasm` a `devel` forrásaihoz képest elavult, és ez a kapu erre továbbra sem bukik (nem is feladata).
- **Aláírást.** A committolt `project.yaml` provenance-mezői (`createdBy`, `validatedBy.checksum`, `checksum`, `sign`, `cicSign`, `cicSignedCA.certificate`) mind `TBD`: a `devel`-en az artefaktum NINCS aláírva, az aláírás a release-folyamat része. A `verify_release` 5. lépése csak a mezők meglétét jelenti, kriptográfiai ellenőrzést nem végez (a docstring is kimondja). Az N6 szerint egy teljesen következetes csere csak aláírás-ellenőrzéssel fogható meg. Ennek külön terve kell: mi van aláírva, mik a bizalmi horgonyok (CICSourceCA), melyik commiton/tagen fut, melyik eszköz végzi. A `devel`-en nem is lehetséges, csak a release-állapoton.
- **Reprodukálhatóságot.** Szándékosan nincs benne.

## 5. A javítás bizonyítása, amikor megvalósul
- A fenti N1–N5 esetek automatizált önteszt-ként (ideiglenes másolaton), hogy a kapu "tud bukni" tulajdonsága tartósan mérve legyen.
- A módosított CI-futás a `devel` valós állapotán (zöld), és egy szándékosan következetlen commitot tartalmazó, soha nem merge-elt ágon (piros a build előtt).
- A 2. fázisban a CI-naplóban a négy teszt `PASS`, nem `SKIP`.

## 6. Kockázatok és hatókör
- Az 1. fázis olyan PR-t buktat, amely újraépíti a WASM-ot, de a `buildHash`-t vagy a manifestet nem frissíti: ez a szándékolt jelzés. Olyan PR-t nem buktat, amely a forrást módosítja a WASM újraépítése nélkül (mint a #36).
- A CI-módosítás külön PR a modul repóban; a CI fagyasztása miatt kifejezett jóváhagyás kell. Javasolt egy angol GitHub issue a modul repóban, a mérési táblával, a PR előtt.
- Nem része: a WASM újraépítése/aláírása/kiadása, a `binding.resource_id` validáció, az aszinkron create B/C, a Factory-job állapota, az 01b-B/C, az M2, az R1, a #93.

## Revízió (az issue megnyitásakor): az ajánlás módosult
A fenti 3. szakasz "B (ajánlott)" változatát (`make verify-release` a build előtt) **visszavontam**; a korai kapuhoz a szűkebb `make wasm.integrity-verify` az ajánlott. Ok: a tulajdonosi megkötés ("ne keverjük a fejlesztési ág konzisztenciáját a release aláírásának ellenőrzésével") szerint megvizsgáltam, értelmezhető-e a `verify-release` a `devel` ágon, és két dolgot találtam (mindkettő mért, scratch másolaton):
1. **A `verify-release` 3. lépése a Go teszt-gyorsítótárból hamis PASS-t adhat.** A `check_abi_exports` `go test -run TestHostLoadABIManifestExportsPresent -v .` parancsot futtat `-count=1` nélkül, a teszt pedig a modul-könyvtáron kívüli `../project.yaml`-t olvassa, amit a Go teszt-gyorsítótár nem követ. Ugyanazon a drifted fán (egy extra `abi.exports` elem, a committolt wasm nem exportálja, a manifest frissítve): meleg gyorsítótárral `ok ... (cached)` PASS, `-count=1`-gyel vagy hideg gyorsítótárral FAIL. (Az első kísérletem a teljes `verify-release`-szel emiatt tévesen PASS-t mutatott, és ez vezetett a felfedezéshez.)
2. **A 3. lépés a `devel` PR-okat a wasm újraépítéséhez köti**: egy új exportot deklaráló PR addig bukik, amíg a wasm-ot nem építik újra. Ez lehet szándékos, de szakpolitikai döntés.
A gating 1-4. lépések egyébként nem release-specifikusak (a provenance, 5., csak tájékoztat és megengedi a `TBD`-t), és a `devel` fáján (Git tree `3463e377…`, azonos a `9b67a61`-gyel és a `9f668ce`-vel) a teljes futás PASS, exit 0. Az opcionális 1b fázis: `verify-release` a `-count=1` javítása és a csatolás tulajdonosi elfogadása után.
Egy korrekció is: a korábbi üzenetemben a "tree identical to the merged devel" sor egy fa-hash-t hasonlított egy commit-hash-hez (értelmetlen összehasonlítás); a helyes tree-vs-tree mérés: a `9b67a61`, a `9f668ce` és a mért fa mind `3463e37796a1f293e2a5cafc1e9bc30d10aead12`.

## Az issue
**cic-module-oracle-cloud#37**: "CI: Verify committed WASM artifact integrity before build and exercise fresh guest in tests" (label `enhancement`), a mérési táblával (N0-N6), a három fázissal, a határokkal és az elfogadási feltételekkel; hivatkozik a #2-re és a #36-ra. A #2-ben a bizalmi modell átalakítása (integritás a reprodukció helyett) már szerepel; az új adat: a variancia a DWARF szekciókra korlátozódik, a végrehajtható szekciók bitazonosak, és a committolt wasm forrás-commitjának (`17c8549`) újraépítése a végrehajtható részt reprodukálja.
Nem változott a workflow, a `mk/wasm.mk`, a `module.wasm`, a `project.yaml`. A CI-workflow és a `mk/wasm.mk` módosítása, a WASM újraépítése/aláírása/kiadása HOLD.
