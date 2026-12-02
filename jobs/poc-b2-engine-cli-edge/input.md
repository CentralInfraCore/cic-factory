# poc-b2-engine-cli-edge — B2: a Relay→Engine él pinelt parancssori Engine-híváson

**Függőség:** független az A2-től és a B1-től (fixture-párhuzamos); az Engine a pinelt `ba41861`.

## Ki vagy: olvasd el először

**Te vagy a végrehajtó agent.** Nem te indítottad ezt a jobot, és nincs mire várnod: a lenti munka **a te dolgod, most**. Az orchestrátor a futásod után a kimenetedet és a feature-branch-et vizsgálja; te nem döntesz merge-ről, release-ről, aláírásról.


## Tulajdonosi felhatalmazás és határok (2026-12-02)

A tulajdonos 2026-12-02-án jóváhagyta ezt a munkacsomagot. **Engedélyezett:** feature-branch a cél-repóban, fejlesztői commit, push erre az ágra, **draft PR** nyitása. **Tilos:** védett ág módosítása, merge, éles release, valódi (Vault) aláírás vagy countersign, publikáció, production aktiválás, production-pin migráció, valódi OCI, a CI- és proof-követelmények lazítása, a Baseline 01 módosítása. A tulajdonos döntése: **ne tervezz új megoldást**: a meglévő szerződést és implementációt folytasd; ha a szerződés egy ponton nyitott vagy tervezet, azt `BLOCKED`/`UNVERIFIED` jelzéssel jelentsd, ne találj ki helyette. Commit-üzenetben **nincs** `Co-Authored-By` vagy AI-utalás; a commitok a gyár hookja szerint kapnak Vault-aláírást; ha a hook nem elérhető, ezt jelentsd, `--no-verify` tilos.

## Rögzített checkout-identitás (a cic-factory-core #101 miatt a Factory sémája ezeket a mezőket még nem hordozza; itt kötelezőek)

```
repository: CentralInfraCore/CIC_Relay
base_ref: integration/o1
base_commit: 44ec7c607488728d12a0d86150a63427d83555b9
allow_main_fallback: false
feature_branch: feature/poc-b2-engine-cli-edge
engine_poc_pin: CentralInfraCore/cic-primitive-engine ba41861884c3ef8e (PR #70; a második, explicit PoC Engine-pin; a történeti production-pin érintetlen)
```

Indításkor ellenőrizd a távoli fejet; ha eltér, **állj meg és jelentsd**; `main`-re visszaesni tilos.

## Normatív bemenetek (a klónodban, `jobs/poc-b2-engine-cli-edge/ref/`)

- `ref/next-cycle-plan-2026-11-29.md`: B2 sor és 4–5. szakasz (a Relay→Engine él formája: **pinelt parancssori Engine-hívás**, nincs szolgáltatás, nincs FFI, nincs Go-függőség).
- A Relay `integration/o1`-en a `wasmcanon` minta (pinelt, reprodukálható build), és a Relay `wp3-protocol2-gate` ágán (PR #240, `9365c1c`) a `.github/workflows/engine-cross-repo-v2.yml`: `ENGINE_COMMIT` = `ba41861`, a valódi Engine-binárist építi: **ezt a mintát használd újra**.
- Az Engine `INTEGRATION-CONTRACT.md` és `docs/WP3-ACCEPTANCE.md` a pinelt commiton (olvasd a pinelt ágról, rögzítsd a commitot).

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


## Output (kötelező fájlnevek, a `jobs/poc-b2-engine-cli-edge/output/` alatt a klónodban)

- `output/report.md`: tartalmazza a **claim-evidence táblát** (oszlopok: Állítás | Státusz | Bizonyíték | Verifikációs módszer | Kockázat), a rögzített commitokat, a draft PR URL-jét, és külön szakaszokban: **mért / nem mért (UNVERIFIED) / nyitott blokkolók**.
- `output/evidence/`: a parancsok és kimenetek naplói (a negatív tesztek bevetett-hibás futásaival).
- Az **acceptance táblát** (lent) soronként töltsd ki: `PASS` / `FAIL` / `UNVERIFIED` / `BLOCKED`, bizonyítékkal.


## Nyelvi szabály

Dokumentáció, jelentés: **magyarul**. Forráskód, teszt, YAML, JSON, shell, kódon belüli komment: **angolul**.



## Git

Csak a feature branch-re pusholsz (`feature/poc-b2-engine-cli-edge` a cél-repóban, és a `cic-factory` klónban az `output/`-hoz). **Draft PR**-t nyiss a cél-repóra, `--base integration/o1` kifejezetten megadva (a `gh pr create` alapértelmezése `main`). Merge nem a te dolgod. Ne amendelj, ne rebase-elj aláírt commitot; force push tilos.

## Feladat

Valósítsd meg a Relay→Engine élt **pinelt parancssori Engine-hívásként**: a Relay a materializált objektumot és a megfigyelést adja, az **Engine adja a verdictet**; a verdict a Relay oldalán **nem újraszámolt**.

- A hívó csomag csak az Engine CLI bemeneti/kimeneti szerződését használja (a pinelt `ba41861` szerint), a binárist a pinelt commitból építi a cross-repo workflow mintájára; a pin ellenőrzése: a checkout HEAD == a pin.
- **Fail-closed:** ismeretlen verdict-szókészlet, hiányzó vagy hamis coverage, nem nulla kilépési kód, nem értelmezhető kimenet, protokollverzió-eltérés: mind elutasítás. **Nincs automatikus legacy fallback** (Protocol 1 és 2 külön szerződés).
- A Relay-saját `iac.Evaluate` referencia marad; ne írd újra és ne helyettesítsd (a paritás külön csomag).
- A teszt valódi, pinelt Engine-binárison fut. Egy hatástalan negatív eset nem bizonyíték: minden negatívnál mérd, hogy a kapu tud-e bukni.
- A production-hívó bekötése a megfigyelés-elfogadóhoz (B1) **nincs ebben a csomagban**; ezt `scaffold` státusszal és a későbbi hívási lánccal jelezd.

**Nem része:** B1 (observation-elfogadó), a Forms-pin migráció, az Engine módosítása, a production aktiválás.

## Elfogadási kapu (a job akkor `done`, ha mind PASS, vagy a FAIL/BLOCKED indokolt és jelentett)

Minden sor: bizonyíték (parancs + kimenet + `file:line`); minden negatív teszt **bevetett hibával és a megnevezett okkal** mérve.

| # | Kritérium |
|---|---|
| AC-B2-01 | a hívó a pinelt Engine-binárist építi és használja; a pin-ellenőrzés mérve (eltérő HEAD → elutasítás) |
| AC-B2-02 | pozitív: a valódi Engine verdictje változtatás nélkül jut a Relay-eredménybe (nincs újraszámolás: hívási út `file:line`) |
| AC-B2-03 | negatív, valódi binárison: ismeretlen verdict-szó, hiányzó coverage, hamis coverage, nem nulla kilépés, értelmezhetetlen kimenet, protokollverzió-eltérés: mind fail-closed, a megnevezett hibakóddal |
| AC-B2-04 | nincs legacy fallback: Protocol 1 kimenet Protocol 2 kérésre elutasított |
| AC-B2-05 | gate-érvényesség: minden negatív eset kontroll-mutációval bizonyítottan tud bukni |
| AC-B2-06 | a CI zöld a **pontos head SHA-ra**, a draft PR base `integration/o1` |
| AC-B2-07 | reachability: hívási lánc `file:line`; production-hívó nélkül `scaffold`, kimondva |
