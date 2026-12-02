# poc-a2-release-admission-go — A2: a release-admission Go csomag a Relayben (A1–A4, differenciális vektorok)

**Függőség:** nincs (fixture-alapú); a `pkg/trustbundle` az `integration/o1`-en van.

## Ki vagy: olvasd el először

**Te vagy a végrehajtó agent.** Nem te indítottad ezt a jobot, és nincs mire várnod: a lenti munka **a te dolgod, most**. Az orchestrátor a futásod után a kimenetedet és a feature-branch-et vizsgálja; te nem döntesz merge-ről, release-ről, aláírásról.


## Tulajdonosi felhatalmazás és határok (2026-12-02)

A tulajdonos 2026-12-02-án jóváhagyta ezt a munkacsomagot. **Engedélyezett:** feature-branch a cél-repóban, fejlesztői commit, push erre az ágra, **draft PR** nyitása. **Tilos:** védett ág módosítása, merge, éles release, valódi (Vault) aláírás vagy countersign, publikáció, production aktiválás, production-pin migráció, valódi OCI, a CI- és proof-követelmények lazítása, a Baseline 01 módosítása. A tulajdonos döntése: **ne tervezz új megoldást**: a meglévő szerződést és implementációt folytasd; ha a szerződés egy ponton nyitott vagy tervezet, azt `BLOCKED`/`UNVERIFIED` jelzéssel jelentsd, ne találj ki helyette. Commit-üzenetben **nincs** `Co-Authored-By` vagy AI-utalás; a commitok a gyár hookja szerint kapnak Vault-aláírást; ha a hook nem elérhető, ezt jelentsd, `--no-verify` tilos.

## Rögzített checkout-identitás (a cic-factory-core #101 miatt a Factory sémája ezeket a mezőket még nem hordozza; itt kötelezőek)

```
repository: CentralInfraCore/CIC_Relay
base_ref: integration/o1
base_commit: 44ec7c607488728d12a0d86150a63427d83555b9   # PR #236 feje; a main (86ea1ab) NEM tartalmazza a pkg/trustbundle csomagot
allow_main_fallback: false
feature_branch: feature/poc-a2-release-admission-go
```

Indításkor ellenőrizd a távoli fejet; ha eltér, **állj meg és jelentsd**; `main`-re visszaesni tilos.

## Normatív bemenetek (a klónodban, `jobs/poc-a2-release-admission-go/ref/`)

- `ref/release-admission-contract-draft.md`: az A1–A4 szerződés (3. és 9. szakasz irányadó); **tervezet**: ahol nyitott, ott te sem döntesz.
- `ref/reference/`: a Python referencia-modell (`admission.py`, `admission_scenarios.py`, `verify_status.py`) és a vektorok (`admission-vectors.json`: 33 admission + 7 rotation; `vectors.json`: 21 ReleaseStatus). A referencia **absztrakt aláírást** használ: a valós kriptográfia és a normatív kanonizálás **nincs** a modellben.
- `ref/trust-bundle-implementation-contract-2026-11-28.md`: a már megvalósított `pkg/trustbundle` szerződése (a Relay `integration/o1` ágán). Erre építs, ne duplikáld.
- `ref/next-cycle-plan-2026-11-29.md` (A2 sor), `ref/meta-schema-ownership-and-validity.md`.

## Boot sequence (a KB használata és határai)

1. `mcp__cic-graph__kb_status`: rögzítsd a build idejét és a `stale` jelzőt. Ha nem elérhető: `NOT MEASURED`, folytasd a kódolvasással.
2. `search_nodes` az `axioms`, `symbols`, `contract`, `limits` kifejezésekre (az eredményt akkor is rögzítsd, ha üres).
3. A KB **tájékozódás, nem bizonyíték**: kódállításhoz a forrást olvasd. Minden KB-ból vett állítás a `claim-evidence` táblában külön jelölést kap (`Forrás: KB c#### (file_path)`).


## Forrás: konkrét helyek

A CIC-Relay helyi példánya: `${CIC_RELAY_PATH}` (csak olvasásra, tájékozódáshoz); a munkát a **saját klónodban**, a `workspace/` alatt végezd. A Go-eszközlánc a gépen nem natív: **docker**-en át futtasd (`golang` image; a Relay `go.mod` verziójával), és rögzítsd a pontos parancsot és verziót a jelentésben.


## Tiltott rövidítések: ezek NEM bizonyítékok

- ❌ „a fájl létezik” / „a teszt zöld” / „zöld CI” ≠ implemented · ❌ exit code 0 ≠ sikeres mérés (olvasd a kimenetet) · ❌ százalék a nevező és a parancs nélkül.
- ❌ **Olyan teszt, amely nem tud elbukni.** Minden új negatív tesztről mérd meg bevetett hibával, hogy elbukik-e, **és hogy a megnevezett okból bukik-e**: egy elutasítás csak akkor bizonyíték, ha a várt hibakóddal/üzenettel történik.
- ❌ Teszt, amely a production útvonalat megkerülő segédfüggvényt hajt meg. ❌ A production viselkedés megváltoztatása a teszt kedvéért. ❌ „symbol létezik + teszt zöld” ≠ implemented: **reachability** kell.
- ❌ Provizórikus (vektor/referencia), komponensszintű és production-integrációs bizonyíték összemosása: a jelentésben **külön oszlopban** jelöld.


## Háromszintű státusz és reachability

Minden állítás `implemented` / `scaffold` / `concept`, módszerrel bizonyítva. **Reachability artifact kötelező** minden „bekötött” állításhoz: a production hívási lánc `file:line` formában (`grep -rn "<Szimbólum>" --include="*.go" | grep -v "_test.go"`) **vagy** `deadcode ./...` kimenet; a bizonyítást a kimenetben mutasd.


## Output (kötelező fájlnevek, a `jobs/poc-a2-release-admission-go/output/` alatt a klónodban)

- `output/report.md`: tartalmazza a **claim-evidence táblát** (oszlopok: Állítás | Státusz | Bizonyíték | Verifikációs módszer | Kockázat), a rögzített commitokat, a draft PR URL-jét, és külön szakaszokban: **mért / nem mért (UNVERIFIED) / nyitott blokkolók**.
- `output/evidence/`: a parancsok és kimenetek naplói (a negatív tesztek bevetett-hibás futásaival).
- Az **acceptance táblát** (lent) soronként töltsd ki: `PASS` / `FAIL` / `UNVERIFIED` / `BLOCKED`, bizonyítékkal.


## Nyelvi szabály

Dokumentáció, jelentés: **magyarul**. Forráskód, teszt, YAML, JSON, shell, kódon belüli komment: **angolul**.



## Git

Csak a feature branch-re pusholsz (`feature/poc-a2-release-admission-go` a cél-repóban, és a `cic-factory` klónban az `output/`-hoz). **Draft PR**-t nyiss a cél-repóra, `--base integration/o1` kifejezetten megadva (a `gh pr create` alapértelmezése `main`). Merge nem a te dolgod. Ne amendelj, ne rebase-elj aláírt commitot; force push tilos.

## Feladat

Valósítsd meg a **tulajdonos által eldöntött formát: Go csomag a Relayben** (`pkg/releaseadmission`), a meglévő `pkg/trustbundle`-ra építve, a `release-admission-contract-draft.md` A1–A4 felosztása szerint (A1 hitelesség/aláíró-jogosultság a trust bundle-ből, A2 identitás, A3 frissesség/head, A4 alkalmazhatóság).

- A Python referencia **differenciális orákulum**: mind a 21 + 33 + 7 vektor Go-ban ugyanazt az eredményt adja (kód, `ADMIT`/`REFUSE`/`FAIL_CLOSED`), vektoronként. A vektorokat vendorold manifesttel védett másolatként, a referenciával együtt, és a CI futtassa.
- A befogadás csak akkor sikeres, ha **minden** kötelező állítás sikeres (a szerződés 3. szakaszának invariánsa); az első hibakód kiválasztása diagnosztikai, nem helyettesíti az összes állítás kiértékelését.
- **Nem találsz ki** semmit a szerződés nyitott pontjaira: a normatív kanonizálás (A2 `CONTENT_DIGEST_UNDETERMINED`), a valós aláírás-ellenőrzés és a bundle/státusz wire formátuma `BLOCKED`/`UNVERIFIED`; ahol a referencia placeholdert használ, ugyanazt a placeholder-szemantikát kövesd, és jelöld.
- Új trust-bundle szerep vagy mező (pl. `release-status:issue`) a szerződés-kiegészítés, **tulajdonosi döntés**: ha a megvalósításhoz kell, ne vezesd be; jelentsd, mi kell és miért.
- Tesztkulcsok, nincs Vault, nincs valódi release-artifact. A csomag production-hívója nincs bekötve (a production aktiválás HOLD): ezt **kimondva** jelezd `scaffold` státusszal, és add meg a hívási láncot, amelybe később kerül.

**Nem része:** a Registry- és Forms-oldali verifier; wire formátum; valós aláírás; Forms-pin migráció; új szerep/mező a bundle-ben.

## Elfogadási kapu (a job akkor `done`, ha mind PASS, vagy a FAIL/BLOCKED indokolt és jelentett)

Minden sor: bizonyíték (parancs + kimenet + `file:line`); minden negatív teszt **bevetett hibával és a megnevezett okkal** mérve.

| # | Kritérium |
|---|---|
| AC-A2-01 | a 21 ReleaseStatus-vektor Go-ban egyezik a Python referenciával (vektoronként, differenciálisan) |
| AC-A2-02 | a 33 admission és 7 rotation vektor egyezik |
| AC-A2-03 | az A1: a saját beágyazott root nem elegendő; nem jogosult aláíró elutasított; a bundle (nem a rekord) adja a kibocsátói jogot |
| AC-A2-04 | az A3: replay, fork, stale (határértékek: `valid_until == now`, `age == max_age`, ±1 s) |
| AC-A2-05 | több egyidejű hiba: determinisztikus eredmény, **minden** állítás kiértékelve |
| AC-A2-06 | a trust bundle nem hitelesítheti önmagát a benne lévő gyökérrel (bootstrap, pinelt digest) |
| AC-A2-07 | gate-érvényesség: minden negatív esetre mutáció/bevetett hiba, amely bizonyítja, hogy a teszt tud bukni; a mutációs eredmény külön oszlopban, killed/survived/timeout/non-viable bontásban |
| AC-A2-08 | reachability: a csomag hívási lánca `file:line`; ha nincs production-hívó, `scaffold` és ez kimondva |
| AC-A2-09 | a CI zöld a **pontos head SHA-ra** (check-run `headSha` == a push SHA), a draft PR base `integration/o1` |
| AC-A2-10 | UNVERIFIED/BLOCKED lista: a nyitott szerződési pontok név szerint |
