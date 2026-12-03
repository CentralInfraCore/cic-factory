# M5 — Poll bizalmi határ: szerződés, hatáselemzés, negatív tesztmátrix (2026-11-08)

Csak terv. Implementáció, kód- és tesztváltoztatás NINCS. Bázis: `devel` = `afe32c8` (#40 mergelve).
Állapotosztályok: ORCH_MEASURED = ezen a gépen lefuttatva/kiolvasva a kódból; dokumentált = repo-doksiból; NOT MEASURED = nincs mérés.

## 1. Mért / olvasott tények (a forrásból, `module/provider.go` Poll, `afe32c8`)

1. A `pollRequest` = `{binding, path}`. A `path` a hívó szabad szövege; a `Poll` csak azt ellenőrzi, hogy `binding.host`, `binding.key_id` és `path` nem üres (`FieldPath: "binding/path"`).
2. A `Poll` a `path`-t VERBATIM használja: `actuateSigned("GET", binding.host, req.Path, …)`. A `binding.base_path`-t NEM fűzi hozzá (más, mint az Observe/Execute). A metódus már most fix `GET`, body nincs.
3. Nincs semmilyen formai ellenőrzés a path-on: `?`, `#`, `..`, `%2f`, szóköz, újsor, teljes URL, más gyűjtemény mind átmegy az aláírásig. Ez ugyanaz a hibaosztály, mint amit M1 az id-n, M3 a terv-lépésen zárt.
4. A válaszból csak `status` és `percentComplete` kerül ki (`pollResult`); 4xx → `ociError`; nem dekódolható törzs → `provider` hiba. Ezek szemantikáját a szerződés nem érinti.
5. A hívó a `path`-t az Execute-eredmény `work_request_id`-jából állítja össze; az Execute csak az azonosítót adja vissza (`opc-work-request-id` fejléc, változatlanul), útvonalat nem. A path-összeállítás tehát a hívó felelőssége, a modul nem segít és nem ellenőriz.

Mért/dokumentált a valós OCI-ról (`docs/design/manual-verification.md`, sor 121, 2026-08-04): a `poll` ÉLŐ `LaunchInstance` Work Requesttel `verified`; az útvonal alakja a harnessben `/20160918/workRequests/<id>` (az `OCI_POLL_PATH` példa; a verziós előtagot a hívó adja).

NOT MEASURED: a valódi Work Request OCID TÍPUS-szegmense. A repóban sehol nincs rögzítve a valós érték: a fixture-ök `ocid1.wr..a`-t használnak, a doksi példája `ocid1.workrequest…`. A típusra szűkítést (`workrequest`) ezért NEM szabad a mérés előtt szerződésbe tenni: egy rossz típus-allowlist valós Pollt tiltana le, vagy a fixture-öket törné.

## 2. Hatáselemzés (meglévő hívók és tesztek)

| Hívó / teszt | Mit ad át | M5 hatás |
|---|---|---|
| `provider_test.go` `TestPoll` | `Path: "/20160918/workRequests/ocid1.wr..a"`, `BasePath` üres | szintaktikai szabálynál változatlanul átmegy; típus-allowlistnél (`workrequest`) TÖRNE |
| `provider_test.go` `TestPollUndecodableBodyIsAnError` | ugyanaz | ugyanaz |
| `provider_test.go` 513. sor (táblázatos ABI-teszt) | `Poll` üres/hibás kéréssel | validációs hiba marad; csak az üzenet/field_path változhat |
| `module_loadtest_test.go` 254. sor | `"poll"` `{}` kéréssel a valós guestben | validációs hiba marad |
| `manual_real_oci_test.go` `TestManualRealOCIPoll` | `OCI_POLL_PATH` env, `BasePath` nincs, path a verziós előtaggal | a verziós előtag a path-ban van: id-alapú modellben a harnessnek `binding.base_path`-t és `work_request_id`-t kell adni; opt-in, CI-ben kihagyva, NEM mérve |
| `execute_*_test.go` | `work_request_id` felszínre hozva (`ocid1.wr..a/b`) | nem hívja a Pollt; nem érintett |

Változatlanul kell maradnia: a válasz szemantikája (`work_status`, `percent_complete` float→int, `terminal`, `http_status`), a 4xx-leképezés, a nem dekódolható törzs hibája.

## 3. ABI-döntés (az owner kérése: külön tisztázandó)

Két út, a hatásuk:

- **A — `Poll(path)` marad, szigorú validációval.** A path pontosan `<api-verzió>/workRequests/<id>` alakú lehet. Nincs ABI-törés. Hátrány: a modul továbbra is a hívó összeállította szöveget kapja; a „mi a verzió-előtag" a hívó dolga marad; a validátor és a hívó két helyen kódolja ugyanazt a sablont.
- **B — `Poll(work_request_id)`.** A modul építi: `binding.base_path + "/workRequests/" + id`. A bemenet az Execute-eredmény `work_request_id`-ja közvetlenül. A bizalmi határ szűkebb (nincs szabad szöveg). ABI-törés a `path` mezőnél.

**Javaslat: B, kompatibilitási aliasszal egy átmeneti ideig.**
- Új mező `work_request_id`. A `path` marad ELFOGADOTT, de csak mint elavult alias, és UGYANAZON az építőn/validátoron megy át: a `path` szigorúan `/<8 számjegy>/workRequests/<id>` alakot jelent, abból a modul kinyeri az id-t és az építőn át újraépíti az útvonalat; ha a `binding.base_path` meg van adva, a path verziós szegmensének egyeznie kell vele.
- Pontosan egyik mező kell: mindkettő vagy egyik sem → `validation`.
- Az alias kivezetése külön döntés; addig a meglévő hívók és a harness módosítás nélkül működnek.
- Miért nem csak A: a hosszú távú cél (az owner szavaival) az id-fogadás; az alias biztosítja, hogy az átmenet ne törje a meglévő hívót.

Ez ABI-döntés: az owner dönt (D-M5-1).

## 4. Szerződés (a javasolt B + alias szerint)

| Terület | Követelmény |
|---|---|
| Bemenet | pontosan egy: `work_request_id` VAGY (elavult) `path`; különben `validation`, `field_path: path` / `work_request_id` |
| Work Request id | szintaktikailag jól formált OCID (`ocid1.<típus>.<realm>[.<régió>[.<jövő>]].<egyedi>`, ≤255 bájt, szegmensek `[A-Za-z0-9_-]`, nem üres egyedi id) — a `wellFormedOCID` szabályai, DE típus-allowlist NINCS (lásd 1. NOT MEASURED és D-M5-2) |
| Útvonal | a modul építi: `<api-verzió>/workRequests/<id>`; a hívó nem ad szabad szöveget (alias esetén a szigorú `/<8 számjegy>/workRequests/<id>` alak, egyébként `validation`) |
| Metódus | fix `GET`, nincs törzs (már most így van; teszt rögzíti) |
| `host` | a path-on keresztül nem módosítható (a path nem tartalmazhat sémát/hostot); a `binding.host` maga külön szerződés (D5) |
| `base_path` | ha meg van adva, az építő azt használja, alias esetén a path verziós szegmensének egyeznie kell vele; üres `base_path` + alias: a path saját verziós szegmense érvényes (a mai viselkedés) |
| Hibás bemenet | `validation`, nulla sign, nulla actuate, a nyers bemenet NEM kerül az üzenetbe (`shortASCII`) |
| Meglévő érvényes Poll | változatlan válaszszemantika (4. pont fent) |

Nem része: annak bizonyítása, hogy a lekérdezett Work Request ehhez a tervhez/erőforráshoz tartozik (M4), a hívó jogosultsága és a host/egress-védelem (Relay). A Poll csak GET, de aláírt kérés: a határ ugyanolyan fontos, mint az írásé.

## 5. Negatív tesztmátrix (mind: `status=error`, osztály `validation`, 0 sign / 0 actuate)

A. `path` mező (alias):
1. nincs vezető `/`; dupla `//`; `//evil/x`; teljes URL `https://evil/20160918/workRequests/<id>`
2. `..` (`/20160918/workRequests/<id>/../../instances/x`), kódolt `%2e%2e`, `%2f`, `%2F`
3. `?x=1`, `#f`, `;`, backslash, szóköz, újsor, tabulátor, NUL, nem-ASCII
4. rossz gyűjtemény: `/20160918/instances/<id>`, `/20160918/workRequest/<id>`, `/20160918/WorkRequests/<id>`, csupasz `/20160918/workRequests`, üres id `/20160918/workRequests/`
5. alerőforrás: `/20160918/workRequests/<id>/errors`, `/logs`, `/<id>/x` (érvényes OCI végpontok, de nem ennek a szerződésnek a része)
6. záró perjel `/<id>/`
7. rossz verziós szegmens: `/v1/…`, `/2016091/…`, `/201609188/…`, `/20160918x/…`, hiányzó
8. verzió ≠ `binding.base_path` (`base_path=/20160918`, path `/20200101/workRequests/<id>`)
9. id: `ocid1.wr`, `ocid1.wr..` (üres egyedi), `{a}`, >255 bájt, nem OCID szöveg, szóköz az id-ben

B. `work_request_id` mező: ugyanazok az id-esetek (9.), plusz `a/b`, `a?b`, `a#b`, `a%2fb`, `..`, üres.

C. kombináció: mindkét mező megadva (egyező és eltérő értékkel is); egyik sem; `binding.host` vagy `key_id` üres (marad a mai hiba).

D. pozitív kontrollok (átmennek, 1 sign / 1 actuate): `ocid1.wr..a` (a meglévő fixture), `ocid1.workrequest.oc1..xyz`, `ocid1.coreservicesworkrequest.oc1.eu-frankfurt-1.amaaa` — mindhárom MINDKÉT mezővel; a kiküldött kérés: metódus `GET`, URL pontosan `https://<host><base_path|verzió>/workRequests/<id>`; törzs üres.

E. változatlan válasz-szemantika (a meglévő két teszt + 4xx-leképezés): SUCCEEDED/100/terminal; nem dekódolható törzs = hiba.

F. strukturális: a Poll sosem küld nem-GET kérést (a host-seam minden hívott metódusát rögzítjük a pozitív és a hibás esetekben is).

Mutáns-terv (implementációkor): az építő kicserélése a hívó path-jára; verzió-szegmens ellenőrzés kihagyása; id-ellenőrzés kihagyása; alias és mező egyidejű elfogadása; a base_path-egyezés elhagyása — mindegyiknek buknia kell.

## 6. Nyitott döntések (owner)

- **D-M5-1:** B + alias (javasolt) vagy A (path marad szigorúan)?
- **D-M5-2:** Work Request id TÍPUS-szegmens: most csak szintaktikai ellenőrzés (javasolt), a típus-allowlist egy ÉLŐ async Execute mérése után (rögzíteni a `work_request_id` tényleges típusát; ez valós OCI-hívás, külön jóváhagyás/hitelesítő kell).
- **D-M5-3:** az alias kivezetésének időpontja.

## 7. Mellékelt észrevétel (nem M5)

A #40-ben a `validateBindingResourceID` doc-kommentje a `shortASCII` segédfüggvény fölé csúszott (a kommentblokk és a függvény közé a `shortASCII` ékelődött). Funkcionálisan semmi, de félrevezető komment; kis, külön javítás (az M5 implementációs PR-ba vagy külön kis PR-ba).

## 8. Következő

Az owner döntése D-M5-1/2/3-ról → M5 implementációs Draft PR RED/GREEN-nel. Utána M4, majd a Relay. WASM-release, production-integráció HOLD.
