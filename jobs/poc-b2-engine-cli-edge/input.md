# poc-b2-engine-cli-edge — B2 (gap analysis): a Relay→Engine él pinelt parancssori Engine-híváson

**Függőség:** független az A2-től és a B1-től (fixture-párhuzamos); az Engine PoC-pinje: `ba41861` (PR #70) a Relay #240 kapujában, `109d3e2` (Engine #73 egységes acceptance-head, `engine/src` azonos) a Relay #241-ben; a pint ez a job nem mozgatja.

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
engine_poc_pin: CentralInfraCore/cic-primitive-engine ba41861884c3ef8e (PR #70; a második, explicit PoC Engine-pin; a történeti production-pin érintetlen); a Relay #241 a pint 109d3e2b57b7b21b-re mozgatja (Engine #73), a klónban mindig a workflow aktuális ENGINE_COMMIT értéke az irányadó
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

## Feladat (gap analysis, nem újraimplementálás)

1. **Ellenőrizd a gap-analysist a klónodban** (`ref/gap-analysis-2026-12-02.md`); eltérésnél állj meg és jelentsd.
2. **Valódi Engine-bináris:** építsd a binárist az Engine **pinelt** commitjából a Relay `scripts/engine_cross_repo_v2.sh` szerint, és futtasd a `TestRealEngine*` tesztet (a lokális `SKIP` nem bizonyíték). A pin: a Relay `engine-cross-repo-v2.yml` `ENGINE_COMMIT` értéke a klónban; a #241 az `109d3e2`-re mozgatja, az a job nem módosítja.
3. **Acceptance-összevetés:** az AC-B2 sorokat képezd le a MEGLÉVŐ tesztekre (`file:line`); a fedetlen sor a valódi hiány. Csak azt egészítsd ki.
4. **Mutációs mérés** a `pkg/enginecli` csomagra (gremlins, a Relay eszközével), killed/survived/timeout/non-viable bontásban; a túlélők osztályozva, gap-hez csak teszt.
5. **Reachability:** a `pkg/enginecli`-nek nincs production-hívója (`scaffold`); nevezd meg a hiányzó hidat (B1 observation-elfogadó, a Relay runtime), **ne kösd be**.

**Nem része:** B1, a Forms-pin migráció, az Engine módosítása, a production aktiválás, a Relay-saját `iac.Evaluate` cseréje.

## Elfogadási kapu (a job akkor `done`, ha mind PASS, vagy a FAIL/BLOCKED indokolt és jelentett)

| # | Kritérium |
|---|---|
| AC-B2-G1 | a gap-analysis minden sora újramérve; eltérés jelentve |
| AC-B2-G2 | valódi, pinelt Engine-binárison a `TestRealEngine*` **fut és PASS** (nem SKIP); a bináris sha256-ja és a pin rögzítve |
| AC-B2-G3 | az AC-B2-01..05 soronként a meglévő tesztre leképezve `file:line` (pin-ellenőrzés, nincs újraszámolás, fail-closed esetek, nincs legacy fallback, gate-érvényesség); a fedetlen megnevezve |
| AC-B2-G4 | mutációs eredmény a `pkg/enginecli`-re bontásban; minden túlélő osztályozva; gap-hez teszt, bevetett hibával mérve |
| AC-B2-G5 | reachability: production-hívó hiánya `grep` kimenettel; `scaffold`, kimondva |
| AC-B2-G6 | a CI zöld a **pontos head SHA-ra**, a draft PR base `integration/o1`; ha nincs változás, a jelentés ezt mondja ki és nincs PR |
