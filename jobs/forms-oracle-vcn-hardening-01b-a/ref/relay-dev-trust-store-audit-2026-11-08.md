# CIC Relay — a dev trust store és az elfogadott identitás jogosultsága: forrásalapú biztonsági vizsgálat

Dátum: 2026-11-08. Státusz: **vizsgálat + javaslat, nem döntés.** Implementációt nem módosít, nem commitolt, nem pusholt.
Publikálási döntés: **HOLD marad** (lásd a 8. szakaszt). A válaszdokumentum az eredeti publikálási auditra:
`relay-public-audit-response-2026-11-08.md`.

## 0. Módszer és bizonyíték

- **Olvasott kód:** `CentralInfraCore/CIC_Relay` `main@f5f4704` (a repó alapértelmezett ága; a `devel` elavult), teljes klón (785 commit, 60 távoli ág).
- **Mérés:** a `main@f5f4704` `git archive`-jából készült **scratchpad-másolaton**, a helyi `golang:1.27.2` docker image-gel (a `go.mod` `go 1.26.0`-t kér). A felhasználó klónjaihoz nem nyúltam.
  Források: `relay-probe-assert-source-…go.txt`, `relay-probe-build-sign-…go.txt`, `relay-probe-pki-…go.txt`, `relay-guard-test-proposal-…go.txt`;
  kimenet: `relay-trust-probe-output-2026-11-08.txt`. A kimenetben a `TestEmbeddedTrustHasNoRepoKnownPrivateKey` **FAIL-je várt**: az őrteszt a sérülékeny fán bukik.
- **Nem mért:** a valódi Vault, a futó Relay, a hálózati elérhetőség, a CIC-Schemas oldali aláírás-ellenőrzés, a `cic_sign` fogyasztói. Ahol csak kódot olvastam, jelölöm („olvasott").

Három kategória végig: **BIZONYÍTOTT** (mérés vagy egyértelmű kód), **FELTÉTELES** (a feltétel megnevezve), **HIPOTÉZIS** (nem tesztelt).

## 1. Trust mode feloldása és a trust store betöltése

| Lépés | Forrás | Eredmény |
|---|---|---|
| `CIC_TRUST_MODE` üres vagy nincs beállítva → **`dev`** | `cmd/relay/pki_bootstrap.go:20-27` | **mért** (P0): `resolveTrustMode = "dev"` |
| a compose alapértéke is `dev` | `docker-compose.yml` (`CIC_TRUST_MODE=${CIC_TRUST_MODE:-dev}`) | olvasott |
| `dev` → a `//go:embed embedded` FS `embedded/pki` mappájának **összes** `CERTIFICATE` blokkja; önaláírt CA → `Roots` | `bootstrap.go:594-` (`:650` `Roots.AddCert`) | **mért** (P1): 2 gyökér: `CN=Embedded Test Root CA` és `CN=CIC Root CA` |
| `prod` → csak a `CIC_PLATFORM_CA_BUNDLE` tartalma, az embedded gyökerek **nem** | `pki_bootstrap.go:52-` | **mért** (P3): 1 gyökér; ismeretlen bundle nélkül hiba (olvasott) |
| `TrustStoreLoaded=false` → az aláírás-ellenőrzés **kimarad** (`certVerify=nil`, a modul betöltődik) | `bootstrap.go:544`, `:72` | olvasott |

**A spec és a mérés ellentmond.** `features/feature-008/spec.md:183-198` azt állítja: a runtime csak nyilvános `.pem`-et ágyaz be, és „a repóbeli privát kulcsok nem a runtime kulcsai" (a repó-gyökér `embedded/pki/` egy offline openssl-munkamappa). Az első fele igaz. A mérés viszont azt mutatja,
hogy a beágyazott, **megbízott** `EmbeddedTestRootCA.pem` nyilvános kulcsa **egyezik** a repóbeli `embedded/pki/root_ca.key`-jével (SPKI-egyezés, a kulcs tartalmát nem közöltem). A spec érvelése tehát nem fedi le, hogy egy megbízott horgony kulcsa a repóban van.

Fontos kontraszt: a **valódi** horgonyok (`rootCA2026.pem`, `CICDeveloperCA2026.pem`, `embedded/pki/cic-source-ca.pem`) kulcsa **nincs** a fán (a fán lévő PEM tanúsítványok és a 18 `.key` nyilvános kulcsának SPKI-párosítása).

## 2. Tanúsítványvalidáció

- **Olvasott:** `core/cabinet/pki_verify.go:85` a `crypto/x509` `cert.Verify`-t hívja `CurrentTime` nélkül (tehát a falióra), `KeyUsages=[CodeSigning]` a hívóktól; a CRL és az SPKI-pin opcionális, az SPKI-pin sehol nincs beállítva a hívókban (`bootstrap.go:72-77,547-552`).
- **Mért (P2a):** a **committolt** gyökérkulccsal kiállított, `CodeSigning` EKU-s lánc a **produkciós** `VerifyCertificateChain`-nel ma: `x509: certificate has expired … current time 2026-11-08 is after 2026-09-22T17:44:35Z`. **Elutasítva, kizárólag a lejárat miatt.**
- **Mért (P2b):** ugyanaz a trust store, `CurrentTime=2026-09-01` (a `crypto/x509` paraméterével; a produkciós függvénynek nincs ilyen): **elfogadva**. Tehát **2026-09-22-ig a repó nyilvánossá tétele esetén bárki a repóból érvényes láncot állíthatott volna ki**, amelyet a dev trust store elfogadott.
- **Enyhítő, törékeny:** a védelem ma csak a lejárat. A tanúsítvány újrakiadása ugyanazzal a kulccsal (pl. mert a tesztek lejárat miatt bukni kezdenek) **újra megnyitná**. Egy időalapú védelem nem biztonsági kontroll.
- **Nincs name constraint, nincs path length korlát, nincs SPKI-pin** a láncon; a CA-korlát és az EKU érvényesül (Go-szemantika, olvasott).

## 3. Hol lesz az elfogadott láncból jogosultság

| Felhasználó | Mit ad egy elfogadott lánc | Mért / olvasott |
|---|---|---|
| **modul betöltés** `loadModule` (`bootstrap.go:486`) | a lánc **elutasítása** megállítja a betöltést (`:555`). **De** aláíratlan modul (nincs `.pem`, `:526`), érvénytelen PEM (`:533`), nem parse-olható cert (`:537`) és betöltetlen trust store (`:544`) **mind betöltődik**; a „verified" csak naplót és a cic-flow kötés kapuját adja | **mért** (P4, P4b): nincs `.pem` és „not a pem" fájl esetén `loadModule err=<nil>`, a modul a cabinetben |
| **cic-flow képesség** (`sign`/`actuate`, Vault OCI-kulcs, egress) | **második kapu**: a cert a `CIC_SOURCE_CA_BUNDLE` (CICSourceCA) alá is láncoljon (`bootstrap.go:570`, `pki_companion.go` `verifyCICFlowProvenance`). A teszt-gyökér ezen **nem** megy át, hacsak az operátor bundle-jébe nem kerül | olvasott; a `cic_flow_integration_test.go` fedi, nem futtattam újra |
| **schema source assertion** `cic.source.assert` (`bootstrap.go:72`) | `certVerify` a `Roots` ellen. De lásd lent | mért (P-A, P-B) |

### 3.1 A tanúsítványlánc elfogadása önmagában ma kevés többletjogot ad, mert a környező kapuk is nyitottak

Ez a vizsgálat legfontosabb, az eredeti kérdésen túlmutató eredménye. A teszt-gyökér kérdése valós és javítandó, de **önmagában nem a leggyengébb pont** a bizalmi úton:

1. **BIZONYÍTOTT, P-A:** `source_assertion` nélküli kérés **`asserted=true`**-t kap, **még egy mindent elutasító verifier mellett is** (`schemacompile.go:69` „No assertion provided — pass through in stub mode"). A verifier ilyenkor nem hívódik.
2. **BIZONYÍTOTT, P-B:** a `metadata.sign` mezőt a kód csak **nem üresnek** ellenőrzi (`schemacompile.go:~88`), **kriptográfiailag sehol** (a nem-teszt kódban nincs aláírás-ellenőrző primitív a `core`, `cmd`, `pkg` alatt, csak a láncépítés). Egy **nyilvános, láncolódó tanúsítvány privát kulcs nélkül** (a probe-ban a kulcsot eldobtam), `sign="not-a-signature"`, helyes checksum → **`asserted=true`**. Üres `sign` elutasított; a nem megbízott CA kontrollja elutasított.
3. **BIZONYÍTOTT, P-5 + olvasott:** `asserted` után a build lépés **stub-ágban** az attacker-féle `schema` és `version` értéket **formázatlanul** egy YAML-sztringbe illeszti (`schemacompile.go:217`), és a sign lépés `sha256`-ját a **Vault-kulccsal** aláírja (`:324`). Egy `\n`-t tartalmazó `schema` bájtjai bekerülnek az aláírt tartalomba (P5 kimenet). **Nem bizonyított:** hogy érvényes, tetszőleges `spec`-et tartalmazó YAML állítható elő; az én próbapayloadom érvénytelen YAML lett (`spec` parse = nil).
4. **BIZONYÍTOTT (olvasott):** a `/v1/schema/compile` (`main.go:194`, `compile_handler.go:28`) **hitelesítés nélküli**; a kezelő lánc csak sebesség- és párhuzamosság-korlát (`middleware.go:81`). A compose a 8080-as portot a hostra publikálja (`docker-compose.yml:194`, alapértelmezetten minden interfészen).
5. **FELTÉTELES:** az aláíró a `VAULT_TOKEN` esetén él, és **ugyanaz a Vault-kulcs, mint a ProofTrace recorderé** (`main.go:629` komment). Vault nélkül `cic_sign="unavailable"`.

**Következmény a két kérdésre.** (a) A teszt-gyökér kulcsa a dev trust store-on keresztül **ma nem ad egyedül tényleges, kihasználható többletjogot** (lejárt, és a legerősebb kapuk nem rajta múlnak). (b) Viszont a trust boundary **jelenleg nem az X.509-láncon múlik**: aláíratlan modul betölt, az assertion aláírását senki nem ellenőrzi, a compile végpont nyitott. Ha csak a teszt-gyökeret javítjuk, a publikálási kockázat lényegében megmarad.

## 4. Dev és production trust boundary közötti átjárások

| # | Átjárás | Állapot |
|---|---|---|
| X1 | az alapértelmezett mód `dev` (kód és compose is), figyelmeztetéssel, nem hibával | BIZONYÍTOTT (P0) |
| X2 | ugyanaz a bináris viszi mindkét módot; a test-gyökér a bináris része (`go:embed`), `prod` csak figyelmen kívül hagyja | BIZONYÍTOTT (P1, P3) |
| X3 | `TrustStoreLoaded=false` → ellenőrzés kihagyva, betöltés | BIZONYÍTOTT (olvasott kód; a P4 a betöltött-store ágat méri) |
| X4 | `prod` bundle az **operátor** tartalma: ha az embedded gyökerekből másol, a teszt-gyökér belép | FELTÉTELES |
| X5 | a `cic-source-ca.pem` a binárisba beágyazva (`embedded/pki/source_ca.go`), a komment szerint „never embedded"; a használata nincs végigkövetve | HIPOTÉZIS / nem követve |
| X6 | a compose dev-konfigurációja (`docker.sock`, `VAULT_TOKEN`) és a nyitott 8080 | BIZONYÍTOTT (olvasott) |

## 5. Besorolás

**BIZONYÍTOTT:** X1–X3, X6; P1 (a teszt-gyökér a dev trust store tagja); P2b (a committolt kulccsal kiállított lánc 2026-09-22-ig elfogadott lett volna); P3 (prod elutasítja); P4/P4b (aláíratlan és hamis-PEM-es modul betölt); P-A, P-B, P-5; hitelesítés nélküli compile végpont.

**FELTÉTELES:** a teszt-gyökér újra kihasználható, ha a tanúsítványt újrakiadják vagy a validációs idő nem falióra; a compile-aláírás Vault-konfigurációt és elérhető portot igényel; közös Vault-kulcs a recorder és az artifact-aláírás között; X4.

**HIPOTÉZIS (nem tesztelt):** hogy bárki támaszkodik a `cic_sign`-ra; hogy érvényes YAML-injekció tetszőleges `spec`-et ad; hogy a modul-könyvtár írható valakinek, aki nem operátor; hogy a Relay ténylegesen kívülről elérhető; a pipeline-, proof-verify- és operator-token útvonalak nincsenek végigkövetve.

## 6. Javaslat: minimális javítás és negatív tesztek (nem implementált)

**M1 (a vizsgált lelet minimális javítása):** az `EmbeddedTestRootCA.pem` **eltávolítása** a `cmd/relay/embedded/pki` mappából.
- **Mért (scratchpad):** utána a `go test ./cmd/relay` és a `./core/...` **mind zöld**; a fájlra egyetlen Go-fájl sem hivatkozik (csak `features/feature-008/spec.md:193`).
- **Őrteszt** (`relay-guard-test-proposal-…go.txt`): „az embedded trust mappa egyetlen tanúsítványához sincs privát kulcs a repóban". **Mért:** a sérülékeny fán **bukik** (megnevezi a tanúsítványt és a kulcs útvonalát), a javított fán **átmegy**. Egy őrtesztnek bizonyítottan tudnia kell buknia; ez tud.
- **Három alternatíva:** (1) eltávolítás (javasolt: legkisebb, mért hatás nélkül); (2) explicit teszt-CA injektálás a tesztekben (a tesztek már `testdata/pki`-t használnak, a mérés szerint az embedded teszt-gyökérre nincs szükség); (3) indításkor generált, nem commitolt dev PKI (nagyobb változás, külön döntés).
- **Ne** újítsd meg ugyanazzal a kulccsal a tanúsítványt. A `embedded/pki/{root,intermediate}_ca.key` útvonalat át kell gondolni (a spec szerint offline scratch; ha nincs rájuk szükség, törlendők, a history-ban úgyis megmaradnak).

**Külön leletek, amelyeket a bizalmi út követése hozott (a teszt-gyökértől függetlenül, külön tételek):**

| ID | Javítás iránya | Negatív teszt |
|---|---|---|
| M2 | modulbetöltés **fail-closed** `prod`-ban: aláíratlan, hibás PEM, parse-hiba → elutasítás (`dev`-ben explicit engedéllyel) | aláíratlan modul `prod`-ban `err != nil`; garbage `.pem` `prod`-ban `err != nil` |
| M3 | `assertSourceImpl`: `source_assertion` kötelező (a stub-átjárás explicit jelzővel), a `metadata.sign` ellenőrzése a cert nyilvános kulcsával a CIC-Schemas aláírt formátuma szerint (ezt **nem olvastam**) | assertion nélkül elutasítás; hamis `sign` elutasítás; kulcs nélküli nyilvános cert elutasítás |
| M4 | `/v1/schema/compile` hitelesítés (mTLS vagy token); a compose alapértelmezetten loopback; `schema` és `version` formátumvalidáció (a Sprintf előtt) | hitelesítés nélkül 401; `\n` a `schema`-ban 400 |
| M5 | az artifact-aláíró kulcs különüljön a ProofTrace recorder kulcsától | a két aláíró eltérő kulcsnév |
| M6 | `CIC_TRUST_MODE` alapértelmezése hiba (explicit érték kötelező), a `TrustStoreLoaded=false` ne legyen csendes kihagyás `prod`-ban | üres env → hiba; `prod` üres store → hiba |

## 7. Amit ez a vizsgálat nem állít

Nem állítom, hogy a Relay ma kihasználható: a teszt-gyökér lejárt, és a Vault/hálózati feltételeket nem mértem. Nem állítom, hogy az M3 aláírás-formátuma megoldható a Relay oldalon önmagában (a CIC-Schemas oldalát nem olvastam). Nem állítom, hogy a felsorolt útvonalak az összes trust-fogyasztót lefedik.

## 8. Publikálási döntés

**HOLD marad.** Az eredeti auditban szereplő tételek mellé ide tartozik M1 (a teszt-gyökér), M2–M4 (a bizalmi határ nem az X.509-láncon múlik). Public előtt: M1 és az őrteszt, M2, M3, M4 döntése; a history független titokellenőrzése (`gitleaks`/`trufflehog`); a korábbi lista többi tétele.
