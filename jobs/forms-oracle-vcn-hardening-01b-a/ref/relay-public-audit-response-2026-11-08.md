# Válasz a „CIC Relay — publikálás előtti biztonsági audit"-ra

Dátum: 2026-11-08. Vizsgált állapot: `CentralInfraCore/CIC_Relay` `main@f5f4704` (teljes klón, 785 commit, 60 távoli ág); a repó **privát**.
Részletes vizsgálat a dev trust storéról: `relay-dev-trust-store-audit-2026-11-08.md` (mérések, forrásfájlok és kimenet ugyanitt, `relay-*-2026-11-08.*`).
Nem módosítottam implementációt, nem commitoltam, nem pusholtam. **Publikálási döntés: HOLD marad.**

Az audit a feltöltött ZIP-et vizsgálta; én a távoli fejet. A ZIP-elemszámot (1 149) és a ZIP tartalmát nem hasonlítottam össze a `main` fájlfájával.

## 1. Állításonként

| Audit állítása | Eredmény | Hogyan |
|---|---|---|
| 18 privát kulcsfájl a snapshotban | **megerősítve** (18 `.key`, a `main` fán és a history-ban is) | `git ls-files`, history-szkript |
| az `embedded/pki` README tesztkulcsként dokumentálja | **megerősítve** (`embedded/pki/README.md`, „DEVELOPMENT ONLY") | olvasott |
| a kulcsok eredete/használata bizonyítandó | **részben bizonyítva, és súlyosbodik**: 17 kulcshoz „Test"/„Example" tárgyú tanúsítvány tartozik; ezek közül az `Embedded Test Root CA` **megbízott gyökér a dev trust store-ban** | SPKI-párosítás, P1 |
| Docker-socket, `VAULT_TOKEN`, `CIC_TRUST_MODE` alapértelmezett `dev` | **megerősítve** (`docker-compose.yml:205,215,219`) | olvasott |
| ProofTrace aláírás nélkül letiltva indulhat | **megerősítve** (a compose komment maga rögzíti, `:184,212`) | olvasott |
| nincs egyértelmű éles token a mintákban | **megerősítve a history-ra is**, saját regexekkel (lásd 2.) | history-szkript |
| teljes Git-history titokellenőrzés hiányzik | **elvégezve részben** (lásd 2.), független eszközzel még megismétlendő | |
| Go coverage kapu teszthibánál továbbmegy | **megerősítve a `verify.yml`-ben, javítandó** (lásd 3.) | olvasott |
| mutáció manuális | **megerősítve** (`mutation.yml`: `workflow_dispatch`) | olvasott |
| Actions verziótaggel hivatkozottak | **megerősítve** (0 SHA-ra rögzített `uses:`) | olvasott |
| Renovate írási jogosultság + külön token | **megerősítve** (`contents: write`, PAT) | olvasott |
| nincs `SECURITY.md`/`CODEOWNERS` | **megerősítve** | `git ls-files` |
| `.mcp.json` helyi útvonalak | **megerősítve** (`/home/sinkog/...`) | olvasott |
| licenc CC BY-NC-SA 4.0 | nem vizsgáltam újra; a GitHub „Other"-ként jelzi | |

## 2. A Git-history eredménye (az audit „nem auditált" tétele)

Módszer: `git rev-list --objects --all` (6854 objektum, 3310 blob) összes blobja, saját regexekkel: privátkulcs-blokk, `hvs.`/`s.` Vault-token, GitHub-, AWS-, Slack-, OpenAI-minták, nem üres `VAULT_TOKEN`-értékadás.

- **Privátkulcs-blokk:** a 18 `.key` mindegyikének **egyetlen** blobverziója van, a mai útvonalán; **törölt vagy cserélt kulcs nincs a history-ban**. Két további találat hamis literál (`bootstrap_test.go`: `YWJjZGVmZw==`; `module/src/lib.rs`: `bogus`), nem kulcs. A törölt `.pem` fájlok (két `*.sync-conflict-*.pem`) tanúsítványok.
- **Tokenek:** GitHub-, AWS-, Slack-, OpenAI- és `hvs.` token **nincs**.
- **`VAULT_TOKEN`:** egy találat a `.env.example`-ön: **hamis pozitív** (a minta az üres `VAULT_TOKEN=` utáni újsorral átcsúszott a következő kulcsnévre; az érték üres).
- **Korlát:** a saját regexeim nem helyettesítik a `gitleaks`/`trufflehog`-ot (nincs telepítve); a GitHub rejtett `refs/pull/*` ágait nem húztam le. A titokmentességet ezért **nem** nyilvánítom bizonyítottnak.

## 3. Korrekció a coverage-megállapításhoz

Az első válaszomban a coverage-állítást „téves"-nek minősítettem. **Ez a minősítés hibás volt.** Csak a `Makefile`-t, a `mk/`-t és a `scripts/`-et néztem, a `.github/workflows/`-t nem. A reviewer pontosítása helyes:

- `.github/workflows/verify.yml:140`: `go test -coverprofile=/tmp/pkg_cover.out "$p" > /dev/null 2>&1 || continue` — egy **bukó csomag kimarad a csomagonkénti coverage-mérésből**, ez a kapu nem bukik rajta.
- A `Makefile` `coverage-check-pkgs` célja külön útvonal: ott a `continue` fix csomagkizárás, és a `set -e` miatt a bukó `go test` leállítja a kapút (fail-closed).
- A két kapu nem ugyanaz. A hiba **a CI-kapuban** van. A PR teljes tesztfutása a bukó tesztet külön elkaphatja; én ezt a lépést nem ellenőriztem.
- Külön, nem tesztelt gyanú a `Makefile` célon: ha egy csomagnak nincs tesztfájlja, a `/tmp/cover.out` az előző csomagé maradhat.

## 4. Új leletek, amelyek az audit leírását módosítják

1. **A teszt-CA kulcsa és a megbízott gyökér összetartozik.** `EmbeddedTestRootCA.pem` a `go:embed` révén a binárisban van, dev módban `Roots`-ba kerül; a privát kulcsa (`embedded/pki/root_ca.key`) a repóban. Mért: a committolt kulccsal kiállított `CodeSigning` lánc a dev trust store szerint **2026-09-22-ig érvényes lett volna**, ma kizárólag a **lejárat** miatt elutasított. Prod módban elutasított. Az alapértelmezett mód `dev`. A repó saját specifikációja (`features/feature-008/spec.md:183-198`) ezt a kapcsolatot nem látja.
2. **A bizalmi határ ma nem az X.509-láncon múlik.** Mért: aláíratlan és hibás-PEM-es modul betölt; `source_assertion` nélkül `asserted=true` (még mindent elutasító verifier mellett is); a `metadata.sign` kriptográfiailag sehol nem ellenőrzött; a `/v1/schema/compile` hitelesítés nélküli, és a Vault-kulccsal (ami ugyanaz, mint a ProofTrace recorderé) aláírja a támadó által befolyásolt tartalom hash-ét. Részletek, feltételek és a nem bizonyított pontok a részletes vizsgálatban (3.1).
3. **A feltételek:** a compile-aláírás Vault-konfigurációt és elérhető portot igényel; a teszt-gyökér ma lejárt. Ezek **enyhítők**, nem megoldások.

## 5. Frissített publikálás előtti lista

Kötelező, sorrendben: **(1)** `EmbeddedTestRootCA.pem` eltávolítása az embedded trust mappából + az őrteszt (mért: a tesztek zöldek maradnak, az őrteszt a sérülékeny fán bukik); **(2)** a modulbetöltés, az assertion és a compile végpont fail-closed viselkedésének döntése (M2–M4 a részletes vizsgálatban); **(3)** független history-ellenőrzés (`gitleaks`/`trufflehog`), a `refs/pull/*` ágakkal együtt; **(4)** dev és production konfiguráció szétválasztása (docker.sock, `VAULT_TOKEN`, alapértelmezett `dev`, nyitott 8080); **(5)** `verify.yml:140` fail-closed javítása; **(6)** `SECURITY.md`, `CODEOWNERS`, branch protection (a privát repón a GitHub nem engedi: `403 Upgrade to GitHub Pro or make this repository public`); **(7)** `.mcp.json` mintára cserélése, Actions SHA-pinning, Renovate-jogosultságok; **(8)** licenc és harmadik fél tartalmának ellenőrzése.

## 6. Nem állítom

Nem állítom, hogy a Relay ma kihasználható; a Vault-ot, a futó Relay-t és a hálózati elérhetőséget nem mértem. Nem állítom, hogy a history titokmentes. Nem állítom, hogy a felsorolt trust-fogyasztók teljes körűek. A publikálási döntés a tulajdonosé; az én ajánlásom: HOLD.
