# A2 gap analysis — release-admission Go csomag a Relayben

**Job:** `poc-a2-release-admission-go` · **Dátum:** 2026-12-03 · **Típus:** gap analysis (nem újraimplementálás)

## 0. Rögzített identitás és eszközlánc

| Mi | Érték | Hogyan mérve |
|---|---|---|
| repository | `CentralInfraCore/CIC_Relay` | — |
| base_ref | `integration/o1` | — |
| base_commit (elvárt) | `44ec7c607488728d12a0d86150a63427d83555b9` | `git ls-remote … integration/o1` → **egyezik** |
| `main` (NEM használt) | `86ea1ab30e1f234ab294e51385f6f51bbff0aff9` | ugyanaz a parancs; fallback nem történt |
| klónozott HEAD | `44ec7c607488728d12a0d86150a63427d83555b9` | `git rev-parse HEAD` |
| feature branch | `feature/poc-a2-release-admission-go` | — |
| commit | `7a90e9221ff3041b6819299780c13ca6c3ee026a` | Vault-aláírt (`cic-my-sign-key`, `cic-tree-manifest/v4`) |
| draft PR | <https://github.com/CentralInfraCore/CIC_Relay/pull/243> | base `integration/o1`, `isDraft: true` |
| Go eszközlánc | `golang:1.26.11`, image digest `sha256:957952ae74dc010608717144399a59a2c6e82ea03d63be1c7ff6577c5a135f93`, `go version go1.26.11 linux/amd64` | `docker image inspect` + `go version` |
| mutációs eszköz | `gremlins` **v0.6.0** (`go install github.com/go-gremlins/gremlins/cmd/gremlins@v0.6.0`) | `go version -m $(command -v gremlins)` |
| reachability-eszköz | `deadcode` **v0.44.0** (a `verify.yml` pinje) | `go install golang.org/x/tools/cmd/deadcode@v0.44.0` |

A Go eszközlánc a gépen nem natív; minden Go-parancs a `workspace/docker-go.sh` burkolón
át futott, amely a fenti imaget indítja a klónra mountolva:

```sh
docker run --rm -v "$WS/CIC-Relay":/src -w /src \
  -v "$WS/.gocache":/gocache -v "$WS/.gomodcache":/gomodcache -v "$WS/.gopath":/gopath \
  -e GOCACHE=/gocache -e GOMODCACHE=/gomodcache -e GOPATH=/gopath \
  golang:1.26.11 <parancs>
```

### Boot sequence (KB)

| Lépés | Eredmény |
|---|---|
| `kb_status` | `kb_loaded: true`, build: **2026-11-21T21:26:25Z**, `stale: false`, 17658 chunk / 17658 node, `sources_dirty_now: 1`, `sources_behind_upstream: 6` |
| a KB CIC-Relay forrása | `b1b4345e2c3a` — **nem** a `44ec7c6`; a KB tehát a `pkg/releaseadmission` jelen állapotát nem tartalmazza |
| `search_nodes("axioms")` | 2 találat (`n5384 axioms.yaml`, `n6076 CICtor Axiómák`) |
| `search_nodes("symbols")` | 5 találat (`n2786 context/SYMBOLS.ALLOWPKGS`, `n4864 generateSymbols`, …) |
| `search_nodes("contract")` | 5 találat (`n1158 CONTRACT`, `n2645 iSDK API Contract (v1)`, …) |
| `search_nodes("limits")` | 5 találat (`n110 M44 — Limits / budget`, `n1160 LIMITS`, `n3437 Limits`, …) |

**`kb_focus` (a spec által kijelölt chunkok).** Mindhárom létezik, de **egyik sem a jelen
job tárgyáról szól** — a 2026-11-21-i, `b1b4345`-ön épült KB-ból valók:

| id | Tartalom | Használhatóság itt |
|---|---|---|
| `c781` | `func TestMockCabinetService_Set` (`cmd/relay/main_test.yaml`) | nem kapcsolódik a release-admissionhöz |
| `c912` | `func TestBootstrapPKI_Prod_CRL_Unparsable_Error` (`cmd/relay/pki_crl_test.yaml`) | PKI/CRL bootstrap, nem A1–A4 |
| `c927` | `func ProofArtifactFromTrace` (`cmd/relay/proof_verify.yaml`) | proof-trace konverzió, nem A1–A4 |

Egyetlen kódállítás sem a KB-ból származik: minden alábbi állítás forrásolvasásból és
mért parancskimenetből van. (Ezért a `claim-evidence` táblában nincs `Forrás: KB c####` sor.)

---

## 1. Claim-evidence tábla

Bizonyíték-szintek külön jelölve: **P** = provizórikus (vektor / Python-referencia),
**K** = komponensszintű (Go unit/mutáció), **I** = production-integrációs.

| # | Állítás | Státusz | Szint | Bizonyíték | Verifikációs módszer | Kockázat |
|---|---|---|---|---|---|---|
| C1 | A `44ec7c6` a `integration/o1` feje; a `main` nem tartalmazza a csomagot | implemented | — | `git ls-remote` → `44ec7c6…` == `refs/heads/integration/o1`; `main` = `86ea1ab…` | távoli fej összevetés indításkor | nincs |
| C2 | `pkg/releaseadmission` és `pkg/trustbundle` zöld a klónon | implemented | K | `01-gotest-summary.txt`: `ok centralrelay/pkg/releaseadmission 0.158s`, `ok …/trustbundle 0.039s` | `go test -count=1` | nincs |
| C3 | 149 teszteset fut, 0 FAIL, 0 SKIP a két csomagban | implemented | K | `02-gotest-verbose.txt`: `=== RUN` 149, `--- PASS` 149, FAIL/SKIP 0 | `go test -count=1 -v` + számolás | nincs |
| C4 | 21 ReleaseStatus-vektor differenciálisan egyezik a referenciával | implemented | P | `TestStatusVectorsMatchTheReference/V01…V21` mind PASS | `go test -v`, altesztnevek | a referencia scratch, nem normatív |
| C5 | **37** admission-vektor egyezik | implemented | P | `TestAdmissionVectorsMatchTheReference/AD01…AD37` mind PASS | ugyanaz | ugyanaz |
| C6 | **9** rotation-vektor egyezik | implemented | P | `TestRotationVectorsMatchTheReference/RT01…RT09` mind PASS | ugyanaz | ugyanaz |
| C7 | A vektorfájlok sha256-ja egyezik a `testdata/README.md`-vel | implemented | — | `sha256sum`: `admission-vectors.json` = `2381653ab15e1f9d…`, `status-vectors.json` = `a523d240d1e2b7ed…`, `reference-results.json` = `cd4fbbab3f8d2da2…`, `yaml-corpus.json` = `9fde3a7756caaccc…`, `yaml-corpus-python-results.json` = `76021fc9c6da3f28…` — mind az 5 a README táblájával azonos | `sha256sum` + a README táblája | nincs |
| C8 | A jobspec „33 + 7” **elavult**; a `ref/` másolat a régi | implemented | — | `ref/reference/admission-vectors.json` = `9c0cd557f59f102a…`, tartalma 33 admission + 7 rotation; a Relay `testdata`-ja 37 + 9 | `sha256sum` + JSON-elemszám | a `ref/` másolatot nem vendoroltam |
| C9 | Strict YAML: 71 eset, két független implementáció | implemented | P+K | `TestStrictYAMLProfileAgreesWithTheIndependentPythonImplementation` PASS; a teszt `require.Len(corpus, 71)`, `assert.Equal(28, accepted)`, `assert.Equal(43, refused)` | `go test -v` + a teszt forrása | nincs |
| C10 | A3: három PoC-séma | implemented | K | `a3_test.go:17`: `var a3Schemas = []string{"network-space", "subnet", "network-interface"}`; a 4 A3-teszt PASS | forrásolvasás + `go test -v` | nincs |
| C11 | `pkg/trustbundle`: pinelt bootstrap, rollback/stale/freshness/konfliktus, atomikus állapot | implemented | K | `TestNotPinned`, `TestAnUnpinnedBundleIsNotParsed`, `TestRollbackBelowTheHighWatermark`, `TestStaleBelowTheOperatorMinimum`, `TestFreshness`, `TestSameVersionDifferentContentIsAConflict`, `TestCommitFlushesTheFileBeforeAndTheDirectoryAfterTheRename`, `TestACorruptStateIsNeverAReset` — mind PASS | `go test -v`, tesztnevek | nincs |
| C12 | `pkg/enginecli`: Protocol 1+2, kötött válasz, kimeneti/időkorlát, üres környezet, process-csoport kill | implemented | K | `21-gap-row-enginecli-and-a3.txt`: 22 PASS (`TestAProtocol2AnswerIsAccepted`, `TestTheRequestIsBounded`, `TestAnOversizedResponseIsCutOffAndRefused`, `TestATimeoutKillsTheWholeProcessGroup`, `TestTheEngineGetsAnEmptyEnvironment`, `TestADescendantThatOutlivesAnExitedEngineIsKilled`, …) | `go test -count=1 -v ./pkg/enginecli/` | nincs |
| C13 | `TestRealEngine*` lokálisan SKIP | implemented | — | ugyanott: 6 `--- SKIP` (`TestTheRealEngine…`, `TestRealEngineV2…`); nincs `CIC_ENGINE_BIN` | `go test -v`, SKIP-sorok | a valódi Engine-él **nem mérve** itt (a Relay CI `engine-cross-repo` kapuja futtatja) |
| C14 | `pkg/trustbundle`-nak **van** production-hívója | implemented | I | `cmd/relay/bootstrap.go:4`, `cmd/relay/trust_bundle_load.go:12`, `cmd/o1verify/main.go:31` importálják; `trustbundle.Admit` hívás: `cmd/relay/trust_bundle_load.go:78`; belépés: `cmd/relay/main.go:831` → `loadTrustBundle` | `grep -rn … --include="*.go" \| grep -v _test.go` | nincs |
| C15 | `pkg/releaseadmission`-nak **nincs** production-importálója | scaffold | I | `grep -rn 'centralrelay/pkg/releaseadmission' --include="*.go" .` → **nulla** találat (teszttel együtt is: a tesztek a csomagon belül vannak) | grep a teljes modulon | **a csomag nincs bekötve** |
| C16 | `deadcode` szerint a csomag **minden** belépési pontja elérhetetlen | scaffold | I | `14-deadcode.txt`: `releaseadmission.go:583: unreachable func: Admit`, `:633: AcceptRotation`, `:256: CheckHead`, `:307: Applicability`, `:351: ParseBundle`, `crypto.go:45: CryptoVerifier.Verify`, `strictyaml.go:162: ContentDigest` (összesen 37 szimbólum) | `deadcode -test=false ./...` | ugyanaz |
| C17 | `pkg/enginecli` szintén nincs bekötve | scaffold | I | ugyanott: `enginecli.go:259: unreachable func: Client.Evaluate`, `:125: New` (10 szimbólum); `grep` → nulla production-importáló | grep + `deadcode` | B2 tárgya |
| C18 | `pkg/trustbundle` **ellenpróbája**: csak a `CodeOf` elérhetetlen | implemented | I | `14-deadcode.txt` egyetlen trustbundle-sora: `trustbundle.go:91:6: unreachable func: CodeOf` | ugyanaz | pozitív kontroll: a `deadcode` nem „mindent elérhetetlennek” mond |
| C19 | Mindkét csomag a teljes `mutation.yml` hatókörében van | implemented | — | `04-mutation-plan-all.txt`: chunk 5 tartalmazza `./pkg/releaseadmission`-t, chunk 4 a `./pkg/trustbundle`-t; `go_full=true` | `python3 scripts/mutation_plan.py --all --head HEAD` | ez a gap-analysis egyik UNVERIFIED pontja volt → **mérve** |
| C20 | Mutáció, `pkg/releaseadmission` (kiinduló) | implemented | K | killed **136**, lived **0**, not covered **2**, timed out **0**, not viable **0**, skipped **0**; efficacy 100.00 (kell 90.0), mutant coverage 98.55 | `scripts/gremlins_gate.py ./pkg/releaseadmission` + `gremlins unleash` | nincs túlélő |
| C21 | Mutáció, `pkg/trustbundle` | implemented | K | killed **46**, lived **0**, not covered **1**, timed out **0**, not viable **0**, skipped **0**; efficacy 100.00, mutant coverage 97.87 | ugyanaz `./pkg/trustbundle`-ra | nincs túlélő |
| C22 | A 3 `NOT COVERED` mutáns közül 2 **lefedettség-attribúciós műtermék**, nem hiány | implemented | K | bevetett hiba: `Skew = 5 / time.Minute` → `TestHeadChecksAreFailClosed` FAIL („inside the skew”, expected `OK`, actual `NOT_YET_VALID`); `MaxClockSkew = 5 / time.Minute` → `TestIssuedInTheFuture` FAIL („within the clock skew”, `BUNDLE_EXPIRED`) | bevetett hiba + `go test` | nincs |
| C23 | A 3. `NOT COVERED` mutáns **valódi hiány** volt | implemented | K | bevetett hiba: `Refusal.Error()` → `return r.Code` (prefix elhagyva) → `ok centralrelay/pkg/releaseadmission` — a csomag **zöld maradt** | bevetett hiba + `go test` | ez a job egyetlen talált hiánya |
| C24 | Az új teszt a hiányt bezárja | implemented | K | `TestARefusalRendersTheProfileAndItsCategory` PASS; utána killed **137**, lived 0, not covered **1**, coverage **99.28**; `KILLED ARITHMETIC_BASE at strictyaml.go:32:57` (előtte `NOT COVERED`) | `gremlins_gate.py` + `gremlins unleash` újramérés | nincs |
| C25 | Az új teszt **tud bukni, a megnevezett okból** | implemented | K | 3 bevetett hiba, mind a `releaseadmission_test.go:571`/`:572` üzenet-állításon bukik: `expected "CICYAMLv1: AMBIGUOUS_SCALAR"` / `actual "AMBIGUOUS_SCALAR"` (prefix elhagyva), ill. kategória elhagyva, ill. `CICYAML:` elírt profil | bevetett hiba + hibaszöveg olvasása | nincs |
| C26 | Az új teszt a **production útvonalat** hajtja meg | implemented | K | a teszt a `ContentDigest`-et hívja (`strictyaml.go:162`, a csomag exportált belépési pontja), és az általa visszaadott `error` értéken állít; nincs segédfüggvény | forrásolvasás | nincs |
| C27 | A production kód **nem változott** | implemented | — | `git diff --cached --stat`: csak `releaseadmission_test.go` (+24) és `releaseadmission_test.yaml` (+17) | staged diff | nincs |
| C28 | `ARTIFACT_HASH_MISMATCH` (szerződés 3. szakasz, A1) **sehol** nincs megvalósítva | concept | — | `13-contract-code-coverage.txt`: `prod=0 test=0 vectors=0`; `build_hash` csak teszt-fixture értékként (`"x"`) szerepel | kódonként grep a 20 szerződéses kódra | **nyitott szerződési pont**, nem vezettem be |
| C29 | `CERT_EXPIRED_AS_OF` és `UNVERIFIED_TIME` megvalósítva, vektorral fedve | implemented | P | `releaseadmission.go:561` `UNVERIFIED_TIME`, `:565` `CERT_EXPIRED_AS_OF`; AD24 → `UNVERIFIED_TIME`, AD26 → `CERT_EXPIRED_AS_OF` (a `reference-results.json` claim-jeivel) | grep + a referencia-eredmények | az időbizonyíték **szolgáltatója** nyitott |
| C30 | A Go csomag **valódi** kriptográfiát használ, a referencia **absztraktat** | implemented | K | `crypto.go:45 CryptoVerifier.Verify`, `SignedBytes`, `KeyID` (SPKI-digest); `TestRealSignaturesAreAdmittedAndEveryTamperingIsNamed/{ed25519,ecdsa,mixed}` PASS; 12 negatív altest a `TestNoSignatureCanBeClaimedValidWithoutTheCryptography`-ban | forrás + `go test -v` | a Go **túlmegy** a szerződés 9.4-én (ott „valós aláírás nincs fedve”) — ez javulás, de a szerződés nem írja le |
| C31 | Egy külső watcher **írja** a munkafát mérés közben | implemented | — | `09-worktree-watcher-drift.txt`: `kb_watch.py --source /tmp/.../factory-run` (PID 797744, 09:09-kor indult) 321 companion `.yaml`-t átírt; `.go`/`.json` drift: **0** | `ps`, `git status`, friss klón összevetés (`git clone` → tiszta, `sha256sum` eltér) | a Go-mérések érvényesek; a commitba csak staged fájl ment |

---

## 2. AC-A2-G1 — a gap-analysis minden sora újramérve

A `ref/gap-analysis-2026-12-02.md` minden állítása újramérve a klónban. **Eltérést nem találtam.**

| Gap-analysis sor | Újramérve | Parancs | Kimenet | Egyezik? |
|---|---|---|---|---|
| `pkg/releaseadmission` `ok` | igen | `go test -count=1 ./pkg/releaseadmission/` | `ok centralrelay/pkg/releaseadmission 0.158s` | **igen** |
| 21 ReleaseStatus-vektor | igen | `go test -v` | `TestStatusVectorsMatchTheReference/V01…V21`, 21 PASS | **igen** |
| 37 admission-vektor | igen | ugyanaz + `json` elemszám | `AD01…AD37`, 37 PASS; `len(admission) == 37` | **igen** |
| 9 rotation-vektor | igen | ugyanaz | `RT01…RT09`, 9 PASS; `len(rotation) == 9` | **igen** |
| valódi aláírások | igen | `go test -v` | `TestRealSignaturesAreAdmittedAndEveryTamperingIsNamed/{ed25519,ecdsa,mixed}` PASS | **igen** |
| strict YAML 71 eset, két független implementáció | igen | `go test -v` + forrás | `TestStrictYAMLProfileAgreesWithTheIndependentPythonImplementation` PASS, `require.Len(corpus, 71)`, 28 accepted / 43 refused | **igen** |
| A3 három séma | igen | forrásolvasás + `go test -v` | `a3_test.go:17` a három séma; 4 A3-teszt PASS | **igen** |
| `pkg/trustbundle` `ok`, pinelt bootstrap, rollback/stale/freshness/konfliktus, atomikus állapot | igen | `go test -count=1 -v ./pkg/trustbundle/` | `ok … 0.039s`; a C11 tesztnevek mind PASS | **igen** |
| `pkg/enginecli` `ok`, Protocol 1+2, kötött válasz, kimeneti/időkorlát, üres környezet, process-csoport kill | igen | `go test -count=1 -v ./pkg/enginecli/` | `ok … 4.566s`, 22 PASS; minden felsorolt viselkedés nevesített teszttel | **igen** |
| `TestRealEngine*` lokálisan SKIP | igen | ugyanaz | 6 `--- SKIP`, nincs `CIC_ENGINE_BIN` | **igen** |
| „33 + 7 elavult”, `ref/` másolat sha256 `9c0cd557…` | igen | `sha256sum`, JSON-elemszám | `9c0cd557f59f102a…`, 33 + 7 | **igen** |
| hatályos vektorfájl sha256 `2381653ab15e1f9d…` | igen | `sha256sum` + `testdata/README.md` | `2381653ab15e1f9de623f87cfb8c0a6b237715e76110b00db7f5d2ee697e6c58` | **igen** |
| `pkg/trustbundle` production-hívói: `cmd/relay/bootstrap.go`, `cmd/relay/trust_bundle_load.go`, `cmd/o1verify/main.go` | igen | `grep -rn … \| grep -v _test.go` | pontosan ez a három fájl | **igen** |
| `pkg/releaseadmission` és `pkg/enginecli`: nincs production-importáló → `scaffold` | igen | grep + `deadcode -test=false ./...` | nulla importáló; 37 ill. 10 unreachable szimbólum | **igen** |

A gap-analysis két **UNVERIFIED** pontja ezzel lezárva:
- *„a teljes `mutation.yml` hatóköre nincs ellenőrizve”* → **mérve** (C19): mindkét csomag a tervben van.
- *„a `trust-bundle-implementation-contract` és az O-6 döntések egyezése a mai kóddal”* → **részben**, lásd a 7. szakaszt (C28, C30 nevesített eltérés).

---

## 3. AC-A2-G3 — a korábbi AC-A2-03..06 leképezése a meglévő tesztekre

Az eredeti AC-k szövege a jobspec első változatából (`cic-factory` `2b856cd`).

### AC-A2-03 — A1: a saját beágyazott root nem elegendő; nem jogosult aláíró elutasított; a bundle (nem a rekord) adja a kibocsátói jogot

| Követelmény-elem | Meglévő teszt | Mért eredmény | Fedett? |
|---|---|---|---|
| a saját beágyazott root nem elegendő | `pkg/releaseadmission/crypto_test.go:120` — altest `chain not ending at an anchor`, a lánc `[]string{"leaf", "root-EMBEDDED"}` | `UNTRUSTED_ANCHOR`, `res.Admitted == false` | **igen** |
| nem jogosult aláíró elutasított | `crypto_test.go:117` — `a valid signature by a key the bundle does not authorise` | `SIGNER_NOT_AUTHORIZED` | **igen** |
| hamisított aláírói identitás | `crypto_test.go:114` — `signer id forged to the authorised key, another key presented` | `SIGNATURE_INVALID` | **igen** |
| a bundle (nem a kulcs) adja a jogot | `crypto_test.go:134` `TestTheAuthorityOfAKeyComesFromTheBundleNotFromTheKey` — a szerepek felcserélve a bundle-ban, ugyanazokkal az érvényes aláírásokkal | `SIGNER_NOT_AUTHORIZED` | **igen** |
| a bundle (nem a rekord) adja a *kibocsátói* jogot | `releaseadmission_test.go:280` (`validateRecord`) és `:361` (`checkChain`) — a rekord `issuer.key`-t `k-other`-re állítva | `INVALID_ISSUER` | **igen** |

**Fedetlen sor: nincs.** AC-A2-03 = **PASS**.

### AC-A2-04 — A3: replay, fork, stale (határértékek: `valid_until == now`, `age == max_age`, ±1 s)

| Követelmény-elem | Meglévő teszt | Mért eredmény | Fedett? |
|---|---|---|---|
| replay | `releaseadmission_test.go:331` | `REPLAY` (`HighWaterSequence: 10` vs `sequence: 9`) | **igen** |
| fork | `releaseadmission_test.go:332` | `FORK` (azonos sorszám, más root) | **igen** |
| ugyanaz a head újra / újabb head | `:333`, `:334` | `OK`, `OK` | **igen** |
| `valid_until == now` (inkluzív) | `:327` | `OK`, „valid until now, inclusive” | **igen** |
| `valid_until` −1 s | `:326` (`11:59:59Z`, `now = 12:00:00Z`) | `STALE_EXPIRED` | **igen** |
| `age == max_age` | `:329` (`MaxAge: 6h`, kor pontosan 6h) | `OK`, „exactly the maximum age” | **igen** |
| `age > max_age` | `:328` (`MaxAge: 5h59m`) | `STALE_AGE` | **igen** |
| skew-határ | `:325` (`issued_at == now + 5m`) / `:324` (`+6m`) | `OK` / `NOT_YET_VALID` | **igen** |
| minimum-sorszám határ | `:337` / `:336` | `OK` („exactly the minimum”) / `UNVERIFIED_FRESHNESS` | **igen** |
| A3-kód tovább esik az alkalmazhatóságra | `:375` | `FAIL_CLOSED:REPLAY` | **igen** |

A `±1 s` követelményt nem elégíti ki önmagában a perc-granularitású `:324`/`:328`
állítás, ezért **bevetett hibával megmértem**, hogy az 1 másodperces elcsúszás
elbukik-e, és **a megnevezett okból** (`evidence/12-seeded-one-second-boundary.txt`):

| Bevetett hiba | Bukik? | Melyik teszt, milyen okból |
|---|---|---|
| `now.Sub(issued) > pol.MaxAge` → `> pol.MaxAge+time.Second` | **igen** | `TestAdmissionVectorsMatchTheReference/AD20`, `actual: "ADMIT"` a várt `STALE_AGE` helyett |
| `issued.After(now.Add(Skew))` → `now.Add(Skew+time.Second)` | **igen** | `TestAdmissionVectorsMatchTheReference/AD22`, `actual: "ADMIT"` a várt `NOT_YET_VALID` helyett |
| `now.After(validUntil)` → `now.After(validUntil.Add(time.Second))` | **igen** | `TestHeadChecksAreFailClosed`, `actual: "OK"` a várt `STALE_EXPIRED` helyett |

Pozitív kontroll: a bevetés nélküli fán ugyanaz a négy teszt `ok`.
**Fedetlen sor: nincs.** AC-A2-04 = **PASS**.

### AC-A2-05 — több egyidejű hiba: determinisztikus eredmény, minden állítás kiértékelve

| Követelmény-elem | Meglévő teszt | Mért eredmény | Fedett? |
|---|---|---|---|
| a kód a legmagasabb prioritású sikertelen állítás kódja | `releaseadmission_test.go:212` (`TestInvariants`, `:195`) | mind a 37 admission-vektorra PASS | **igen** |
| **minden** állítás kiértékelve, korábbi hiba után is | `releaseadmission_test.go:214` — `assert.Len(res.Claims, len(ClaimOrder))` | PASS, 5 claim minden vektorra | **igen** |
| befogadás csak ha minden állítás `OK` | `releaseadmission_test.go:209` | PASS | **igen** |
| van-e egyáltalán **több egyidejű** hiba a korpuszban? | mérve a `reference-results.json`-ból | hisztogram: 0 hiba: 10, 1: 15, **2: 10, 3: 1, 4: 1** vektor — azaz **12 vektor** ≥2 egyidejű hibával (pl. `AD13`: `bundle`+`authenticity`+`freshness`+`applicability`, kód `BUNDLE_STALE`) | **igen** |
| a 12 negatív kriptó-altest determinisztikus elsőbbsége | `crypto_test.go:123-128` — `assert.Equal(c.want, res.Code, "the authenticity claim is the first failing one")` | 12/12 PASS | **igen** |

**Fedetlen sor: nincs.** AC-A2-05 = **PASS**.

### AC-A2-06 — a trust bundle nem hitelesítheti önmagát a benne lévő gyökérrel (bootstrap, pinelt digest)

| Követelmény-elem | Meglévő teszt | Mért eredmény | Fedett? |
|---|---|---|---|
| nincs pin → nem „fogadj el bármit” | `pkg/releaseadmission/releaseadmission_test.go:469` (`bundleClaim(b, Operator{})`) | `BUNDLE_NOT_PINNED` | **igen** |
| hamis pin legyőzi bármely verziót | `:468` | `BUNDLE_NOT_PINNED`, „not pinned wins over any version” | **igen** |
| nincs bundle ≠ önmagát hitelesítő bundle | `:413` | `BUNDLE_NOT_PINNED`, „no bundle at all is not a bundle that vouches for itself” | **igen** |
| `minimum_bundle_version` határ | `:465` / `:467` | `OK` („exactly the minimum”) / `BUNDLE_STALE` | **igen** |
| a beágyazott root nem horgony | `crypto_test.go:120` (`root-EMBEDDED`) | `UNTRUSTED_ANCHOR` | **igen** |
| `pkg/trustbundle` ellenpróbái | `trustbundle_test.go:102` `TestNotPinned` (4 állítás: más bundle, nincs pin, hibás pin, nagybetűs pin), `:111` `TestAnUnpinnedBundleIsNotParsed` (nem JSON, hibás `kind`) | mind `BUNDLE_NOT_PINNED` | **igen** |
| első befogadás a `min_head_sequence`-szel | `releaseadmission_test.go:336`, `:337` | `UNVERIFIED_FRESHNESS` / `OK` | **igen** |

**Fedetlen sor: nincs.** AC-A2-06 = **PASS**.

> **Következtetés:** a négy korábbi AC egyetlen eleme sem fedetlen. A job nem talált
> hiányt az AC-A2-03..06 leképezésénél — a hiány a mutációs mérésből jött (6. szakasz).

---

## 4. AC-A2-G5 — reachability

**`pkg/releaseadmission` státusza: `scaffold`. Kimondva: nincs production-hívója.**

```
$ grep -rn 'centralrelay/pkg/releaseadmission' --include="*.go" .
(no match)
$ grep -rn 'centralrelay/pkg/releaseadmission' --include="*.go" . | grep -v '_test.go'
(no match)
$ for s in Admit AdmitRelease Decide Evaluate; do grep -rn "releaseadmission.$s" --include="*.go" . | grep -v '_test.go'; done
(no match)
```

(A tesztek a csomagon **belül** vannak — `package releaseadmission` —, ezért a
csomagot semmi nem importálja; a teszt-fájlokat kizáró grep ugyanazt adja.)

`deadcode -test=false ./...` (a `verify.yml` pinje, v0.44.0) ugyanezt mondja, szimbólumonként — részlet:

```
pkg/releaseadmission/releaseadmission.go:583:6: unreachable func: Admit
pkg/releaseadmission/releaseadmission.go:633:6: unreachable func: AcceptRotation
pkg/releaseadmission/releaseadmission.go:256:6: unreachable func: CheckHead
pkg/releaseadmission/releaseadmission.go:307:6: unreachable func: Applicability
pkg/releaseadmission/releaseadmission.go:351:6: unreachable func: ParseBundle
pkg/releaseadmission/crypto.go:45:23:  unreachable func: CryptoVerifier.Verify
pkg/releaseadmission/strictyaml.go:162:6: unreachable func: ContentDigest
```

Összesen **37** elérhetetlen szimbólum a `pkg/releaseadmission`-ban és **10** a
`pkg/enginecli`-ben. **Pozitív kontroll** (hogy a `deadcode` nem mindent mond
elérhetetlennek): a `pkg/trustbundle`-ból egyetlen szimbólum szerepel,
`trustbundle.go:91:6: unreachable func: CodeOf` — a csomag többi része **elérhető**.

### Hová kerül a híd (megnevezve, NEM bekötve)

A production artifact-befogadás mai lánca:

| Lépés | `file:line` |
|---|---|
| belépés | `cmd/relay/main.go:831` → `loadTrustBundle(pkiAssets, logger, time.Now())` |
| az operátori bundle befogadása | `cmd/relay/trust_bundle_load.go:35` `loadTrustBundle` → `:78` `trustbundle.Admit(raw, pol, st, now)` → `:82` `trustbundle.Commit` |
| modul-artifact betöltés | `cmd/relay/bootstrap.go:470` → `:521` `loadModule` |
| **a modul-artifact bizalmi állapotának eldöntése** | `cmd/relay/bootstrap.go:623` → `cmd/relay/module_admission.go:394` `admitModuleArtifact` |

**A híd helye: `cmd/relay/module_admission.go:394` (`admitModuleArtifact`),** a
`cmd/relay/bootstrap.go:623` hívási pontból. Ott ma az A1 (aláíró-lánc) és az A2
(digest) dől el a Relay saját PKI-útján; az A3 (frissesség) és az A4
(alkalmazhatóság) **nem**. A bundle-oldali bemenet már rendelkezésre áll
(`trust_bundle_load.go:78` admitted bundle-je).

**Amiért a híd ma nem bekötható** (nem az én döntésem, mérés):

```
$ grep -rn 'ReleaseStatusHead\|ReleaseStatus\b' --include='*.go' . \
    | grep -v '_test.go' | grep -v 'pkg/releaseadmission'
pkg/trustbundle/trustbundle.go:49:  // RoleReleaseStatusIssue is the authority a key must hold to issue ReleaseStatus records and heads (O-6)
```

Azaz a Relayben **nincs production-forrása** a `ReleaseStatus` rekordoknak és a
head-nek — csak a szerep-konstans létezik. A rekord/head **wire formátuma** a
szerződés 9.4 szerint nyitott, és a jobspec szerint nem része ennek a jobnak.
Ezért a híd bekötése **BLOCKED**, nem elfelejtett.

---

## 5. AC-A2-G4 — mutációs eredmény, csomagonként, bontásban

Eszköz: a Relay sajátja — `scripts/gremlins_gate.py` (per-package ratchet,
`.mutation-baseline.json`), `gremlins` v0.6.0. Hatókör-ellenőrzés:
`scripts/mutation_plan.py --all --head HEAD`.

Parancs (a pinelt imagen, a klónra mountolva):

```sh
GOFLAGS="-mod=mod -trimpath" python3 scripts/gremlins_gate.py ./pkg/releaseadmission
GOFLAGS="-mod=mod -trimpath" python3 scripts/gremlins_gate.py ./pkg/trustbundle
GOFLAGS="-mod=mod -trimpath -count=1" gremlins unleash --workers 6 ./pkg/<csomag>
```

**Nevező:** `killed + lived + not covered + timed out`. Egyik csomag sincs a
`.mutation-baseline.json`-ban (12 bejegyzés, egyik sem ez a kettő), ezért mindkettőre
a **default 90.0 / 90.0** küszöb érvényes.

| Csomag | killed | lived (túlélő) | timed out | not covered | not viable | skipped | **nevező** | efficacy | mutant coverage | küszöb | verdikt |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `./pkg/releaseadmission` (kiinduló) | 136 | **0** | 0 | 2 | 0 | 0 | **138** | 100.00 | 98.55 | 90.0 / 90.0 | `ok` |
| `./pkg/releaseadmission` (az új teszt után) | **137** | **0** | 0 | **1** | 0 | 0 | **138** | 100.00 | **99.28** | 90.0 / 90.0 | `ok` |
| `./pkg/trustbundle` | 46 | **0** | 0 | 1 | 0 | 0 | **47** | 100.00 | 97.87 | 90.0 / 90.0 | `ok` |

**Túlélő (`lived`) mutáns: 0 mindkét csomagban.** Ezért „túlélő osztályozása”
helyett a három `NOT COVERED` mutánst osztályoztam — ezek a csomagok egyetlen
lefedettségi rései, és a `gremlins` ezeket nem számolja az efficacy-be.

| Mutáns | Operátor | Kód ott | Osztály | Indoklás a kódból + bevetett hiba |
|---|---|---|---|---|
| `releaseadmission.go:41:11` | `ARITHMETIC_BASE` | `Skew = 5 * time.Minute` (`const` blokk) | **equivalent / attribúciós műtermék** | `const` deklaráció: a Go lefedettség-profil nem rendel sort hozzá, ezért „not covered”. Bevetett hiba (`5 / time.Minute` → `Skew == 0`): `TestHeadChecksAreFailClosed` **FAIL**, `expected "OK"` / `actual "NOT_YET_VALID"`, üzenet „inside the skew”. Tehát a viselkedés **fedett**, csak a mutáns nem attribuálható. Teszt nem szükséges. |
| `trustbundle.go:58:24` | `ARITHMETIC_BASE` | `const MaxClockSkew = 5 * time.Minute` | **equivalent / attribúciós műtermék** | ugyanaz az ok. Bevetett hiba (`5 / time.Minute`): `TestIssuedInTheFuture` **FAIL**, `BUNDLE_EXPIRED: issued_at 2026-11-28T12:05:00Z is in the future`, üzenet „within the clock skew”. Teszt nem szükséges. |
| `strictyaml.go:32:57` | `ARITHMETIC_BASE` | `func (r *Refusal) Error() string { return "CICYAMLv1: " + r.Code }` | **GAP** | `Refusal.Error()` a `*Refusal` `error`-interfész-megvalósítása; a `ContentDigest` ezt adja vissza elutasításkor (`strictyaml.go:59` `refuse`). A meglévő tesztek a `r.Code` **mezőt** olvassák (`releaseadmission_test.go:492`, `:523`), a **megjelenített üzenetet** egy sem. Bevetett hiba (prefix elhagyva): a teljes csomag **zöld maradt** → valódi hiány. **Teszt hozzáadva.** |

### A gap-hez adott teszt, és a mérése

`pkg/releaseadmission/releaseadmission_test.go:553` —
`TestARefusalRendersTheProfileAndItsCategory`. A **production belépési pontot**
(`ContentDigest`) hajtja meg, és az általa valóban visszaadott `error`-on állít
(nem segédfüggvényen, nem kézzel épített `Refusal`-on), négy elutasítási
kategóriára, pozitív kontrollal.

| Bevetett hiba | Bukik? | A megnevezett ok |
|---|---|---|
| pozitív kontroll (romlatlan fa) | nem | `ok centralrelay/pkg/releaseadmission 0.002s` |
| D1: `return r.Code` (a profilnév elhagyva) — **ez a `gremlins` NOT COVERED mutánsa** | **igen** | `releaseadmission_test.go:571`, `:572`: `expected "CICYAMLv1: AMBIGUOUS_SCALAR"`, `actual "AMBIGUOUS_SCALAR"` (és a másik 3 kategóriára ugyanígy) |
| D2: `return "CICYAMLv1: "` (a kategória elhagyva) | **igen** | ugyanazon a két állításon, `actual "CICYAMLv1: "` |
| D3: `return "CICYAML: " + r.Code` (elírt profilnév) | **igen** | ugyanazon a két állításon |

A mutáns állapota a teszt után: `KILLED ARITHMETIC_BASE at strictyaml.go:32:57`.

**A production kód nem változott** (C27).

---

## 6. AC-A2-G6 — CI a pontos head SHA-ra

| Mi | Érték |
|---|---|
| push-olt head SHA | `7a90e9221ff3041b6819299780c13ca6c3ee026a` |
| `git ls-remote origin refs/heads/feature/poc-a2-release-admission-go` | `7a90e9221ff3041b6819299780c13ca6c3ee026a` |
| draft PR | #243, `isDraft: true` |
| PR `baseRefName` | **`integration/o1`** (kifejezetten megadva: `gh pr create --base integration/o1`) |
| PR `headRefOid` | `7a90e9221ff3041b6819299780c13ca6c3ee026a` — **egyezik** a push SHA-val |
| check-run `headSha` egyezés | **mind a 16 check-run** `head_sha`-ja `7a90e922…`: `[".. unique"] == ["7a90e9221ff3041b6819299780c13ca6c3ee026a"]` |
| check-run összegzés | **14 success, 1 skipped, 1 failure** |

A változás **nem üres** (egy valódi gap-et zár be), ezért PR van.

### A CI végállapota a `7a90e922…` SHA-ra

| Check | Eredmény |
|---|---|
| `verify`, `coverage`, `python`, `ffi`, `go (chunk 0)`, `docgate`, `manifest`, `baseline-guard`, `plan`, `completeness`, `mutation-pr`, `object-evidence`, `evaluator-boundary`, `producer-to-admission` | **success** (14) |
| `rust (shard ${{ … }})` | `skipped` (mátrix-helykitöltő, a `plan` nem adott shardot) |
| **`rust`** | **failure** — lásd alább |

Ez **FAIL, indokolva**: a `docgate` zöld (az U1 lokális nem-mérést a CI lezárta), a
`coverage`, a `verify` és a `go (chunk 0)` — azaz minden Go-oldali kapu — zöld.

**A `rust` bukás nem ettől a változástól van.** Mérve:

| Mérés | Eredmény |
|---|---|
| a bukó lépés | `cargo-deny (advisories/licenses/bans/sources)`; `advisories FAILED, bans ok, licenses ok, sources ok` |
| a hibaüzenet | `error[yanked]: detected yanked crate (try `cargo update -p pin-project-lite`)` |
| a teljes diff a bázishoz | `pkg/releaseadmission/releaseadmission_test.go`, `pkg/releaseadmission/releaseadmission_test.yaml` — **2 fájl** |
| Rust bemenet, amit ez az ág érint (`Cargo*`, `*.lock`, `deny.toml`, `rust-toolchain.toml`, `crates/**`) | **0 fájl** |
| a bázis (`44ec7c6`) saját `verify.yml` futása 2026-11-30-án | **success** (run `46490351263`) |
| a bázis commitolt `Cargo.lock`-ja | `pin-project-lite` **0.2.17** (ezt az ág nem módosítja) |
| a crates.io mai állapota | `0.2.19 ok`, **`0.2.18`, `0.2.17`, `0.2.16`, `0.2.15`, `0.2.14`, `0.2.13`, `0.2.12` mind `yanked`** |

Azaz a kapu bemenete a **registry külső állapota**, ami 2026-11-30 és 2026-12-03
között változott; a bázis változatlan lockfile-ja ma yanked verzióra mutat. A
javítás (`cargo update -p pin-project-lite`, Rust lockfile-módosítás) **nem ennek a
jobnak a tárgya**, és a felhatalmazás kifejezetten tiltja a CI- és
függőségi állapot lazítását vagy módosítását. Nem módosítottam, és
`--no-verify`/kapu-kikerülés nem történt. **Ez a Relay egy nyitott, mérve
reprodukált CI-blokkolója, amely minden ma nyitott PR-t érint ezen a bázison.**

### Helyi kapuk a push előtt

| Kapu | Parancs | Eredmény |
|---|---|---|
| formázás | `gofmt -l pkg/releaseadmission/` | üres (tiszta) |
| `go vet` | `go vet ./pkg/releaseadmission/` | hiba nélkül |
| csomagteszt | `go test -count=1 ./pkg/releaseadmission/ ./pkg/trustbundle/` | `ok`, `ok` |
| lefedettség | `go test -count=1 -cover` | `releaseadmission` **96.6%**, `trustbundle` **95.9%** (a `verify.yml` `*)` ága: `min=80`) |
| szimbólum-drift | `go run ./tools/symbolsgen context/SYMBOLS.ALLOWPKGS context/SYMBOLS.md && git diff --exit-code context/SYMBOLS.md` | `NO SYMBOL DRIFT` |
| mutációs ratchet | `scripts/gremlins_gate.py ./pkg/releaseadmission` | `ok … efficacy 100.00 (need 90.0), coverage 99.28 (need 90.0)` |
| `docgate` | `python3 tools/docgate/docgate.py` | **NOT MEASURED lokálisan**: `docgate: ERROR: Rust files are present but cargo is not on PATH`, exit 2 (fail-closed a környezet miatt, nem a változás miatt). A `docgate` tervezetten **kihagyja a teszt-fájlokat**, a változás pedig csak teszt. A CI `docgate` kapuja méri. |

### Companion YAML

A repó konvenciója szerint minden `.go`-hoz tartozik companion `.yaml`. A
`releaseadmission_test.yaml`-be **kézzel** vettem fel az új teszt bejegyzését
(+17 sor), mert a repó saját generátora (`tools/go.meta.gen.py`) a saját
`py-builder` imagén kívül futtatva **romlott kimenetet** ad: a `--merge` futás
4 sort adott és **36-ot törölt** (pl. az `abstractVerifier.Verify` metódust és a
csomagon belüli hívásokat: `Decode`, `ParseTS`, `Applicability`). A romlott
kimenetet visszaállítottam, nem commitoltam; a napló: `20-companion-generator-lossy.txt`.
A kézi bejegyzés érvényes YAML (`yaml.safe_load` ellenőrizve, 31 objektum).

---

## 7. AC-A2-G7 — UNVERIFIED / BLOCKED: a nyitott szerződési pontok, név szerint

A `ref/release-admission-contract-draft.md` **tervezet**. Ahol nyitott, ott én sem
döntöttem. Név szerint:

### Nyitott szerződési pontok (a tervezet maga mondja ki)

| # | Pont | Hol | Állapot a mai kódban |
|---|---|---|---|
| O1 | **A kanonikus forma nyelvfüggetlen kanonizálása** (a digestek és a root alapja) | 2. szakasz, 7.4 pont | **UNVERIFIED** — a Go `CanonicalDigest` (`canonical.go:20`) a referencia **placeholder** formáját reprodukálja; a csomag doc-comment-je ezt kimondja („not a normative one”). Normatív kanonizálás nincs. |
| O2 | **A lánc-hibák a frissesség előtt álljanak-e** | 3. szakasz, „Nyitott” | **UNVERIFIED** — a Go a referenciát követi (a lánc előbb): `CheckHead` `:259` `checkChain` a timestamp-ellenőrzés **előtt**. Nem döntöttem helyette. |
| O3 | A hat szerződéses elem és a lépés-sorrend (A1..A4) **elfogadása** | 7.1 | **BLOCKED** — tulajdonosi döntés. |
| O4 | A **trust bundle formája és terjesztése** | 7.2, 9.2 („tervezet”) | **UNVERIFIED** — a `pkg/trustbundle` egy konkrét wire-alakot megvalósít, de a szerződés 9.2-je tervezet, a 9.4 a wire formátumot kifejezetten nem fedi. |
| O5 | A `release-status:issue` **képesség formája** (tanúsítvány-attribútum vagy aláírt jogosultsági jegyzék) | 7.3 | **UNVERIFIED** — a Go a bundle `authorities[].roles` listájából olvassa (`releaseadmission.go:442` `Bundle.holds`), ami a „aláírt jogosultsági jegyzék” ág; a döntés nincs rögzítve. |
| O6 | Az **időbizonyíték formája és hatósága** (A1) | 7.5, 9.4 | **UNVERIFIED** — a kód `UNVERIFIED_TIME` (`:561`) és `CERT_EXPIRED_AS_OF` (`:565`) kódot ad, AD24/AD26 fedi, de a **szolgáltató** nincs kiválasztva (a 9.4 szerint ez nem előfeltétel). |
| O7 | A **production-integráció formája fogyasztónként** | 7.6, 9.5 | **BLOCKED** — ezért `scaffold` a csomag; a híd helye megnevezve (4. szakasz), bekötés nélkül. |
| O8 | A **rekord/head wire formátuma** | 9.4 | **BLOCKED** — a Relayben nincs production-forrása a rekordoknak/head-nek (4. szakasz grep). Ez blokkolja a hídat. |
| O9 | A trust bundle **terjesztése és frissítése** | 9.4 | **UNVERIFIED** — a védelem az operátori `minimum_bundle_version`; a terjesztés nincs szerződésben. |

### Nevesített eltérés a szerződés és a mai kód között (nem én vezettem be)

| # | Eltérés | Mérés | Mit kell dönteni és miért |
|---|---|---|---|
| D-A | A szerződés 3. szakasza az A1-hez **`ARTIFACT_HASH_MISMATCH`** kódot ír („a `build_hash` a `release:` előtti bájtokra”). A kódban **nincs**: `prod=0 test=0 vectors=0`; a `build_hash` csak teszt-fixture értékként (`"x"`) jelenik meg. | `13-contract-code-coverage.txt` | **Szükséges döntés:** vagy a szerződés mondja ki, hogy a `build_hash` összevetése nem a release-admission dolga (a release-idejű V-1..V-7 kapuk feladata), vagy a csomagnak **új bemeneti mezőt** (`build_hash` + a `release:` előtti bájthatár) és új kódot kell kapnia. **Új mezőt nem vezettem be** — jelentem. |
| D-B | A szerződés 9.3/9.4 szerint az A1 aláírás **absztrakt** a modellben, valós kriptográfia nincs fedve. A Go csomag **valódi** kriptográfiát végez (`crypto.go`: Ed25519 + ECDSA P-256, SPKI-digest kulcsidentitás, `CICRELSIGv1`-szerű domain-szeparáció), és a `Signature.Verified` mezőt szándékosan **nem** fogadja el a hívótól. | `crypto.go:29-45`, `TestRealSignaturesAreAdmittedAndEveryTamperingIsNamed`, 12 negatív altest | A kód **túlteljesíti** a szerződést. **Szükséges döntés:** a szerződés 9.4-ét frissíteni kell, hogy a valós aláírás-ellenőrzés a Relay-oldalon megvalósított, különben a szerződés és a kód szétcsúszik. Nem módosítottam a szerződést. |
| D-C | A szerződés 9.3 „Mérés” sora **33 + 7 vektort** és „73 teszt PASS”-t rögzít. A hatályos korpusz **37 + 9** (+21 státusz), és a két Go csomagban **149** teszteset fut. | `sha256sum`, `go test -v` | **Szükséges döntés:** a szerződés 9.3 mérési sorának frissítése. (A gap-analysis ezt már jelezte; itt megerősítve.) |
| D-D | A szerződés nem ismeri a **CICYAMLv1 strict YAML profilt**, amely a mai Go-kódban a **tartalmi identitás** alapja (`strictyaml.go`), két független implementációval és 71 esetes korpusszal. | `strictyaml.go:12-24`, `TestStrictYAMLProfileAgreesWithTheIndependentPythonImplementation` | **Szükséges döntés:** a CICYAMLv1 a 2. szakasz „nyitott kanonizálás” pontjának **részleges** válasza (csak a `spec` tartalmi digestjére). Ki kell mondani, hogy ez a normatív kanonizálás-e, vagy továbbra is placeholder. Nem döntöttem. |

### Nem mért (UNVERIFIED) ebben a futásban

| # | Mi | Miért |
|---|---|---|
| U1 | ~~`docgate` helyben~~ **LEZÁRVA** | a `golang:1.26.11` imagen nincs `cargo`, ezért lokálisan fail-closed volt; a CI `docgate` check-runja a `7a90e922…` SHA-ra **success**. |
| U2 | `TestRealEngine*` (valódi Engine) | nincs `CIC_ENGINE_BIN`; 6 teszt `SKIP`. A Relay CI `engine-cross-repo(-v2)` kapuja futtatja. |
| U3 | A `mutation.yml` **teljes** lefutása (46 Go csomag + Rust workspace) | csak a két tárgybeli csomagot mutáltam; a hatókör-ellenőrzés (C19) viszont megtörtént. A `mutation.yml` nem `pull_request`-en fut, ezért nem is kötelező status check. |
| U4 | Rust mutáció, FFI | nincs `cargo` a használt imagen; nem tárgya a jobnak. |
| U5 | A KB egyezése a `44ec7c6`-tal | a KB `b1b4345`-ön épült (2026-11-21); nem építettem újra. A kódállítások forrásolvasásból vannak. |
| U6 | **Nyitott blokkoló (nem ennek a jobnak a tárgya):** a `rust` CI-check `cargo-deny advisories` lépése bukik a bázis `Cargo.lock`-jában pinelt **`pin-project-lite 0.2.17`** *yanked* állapota miatt | a crates.io a `0.2.12`–`0.2.18` verziókat yanked-re tette 2026-11-30 után; a bázis 2026-11-30-i futása még zöld volt. Javítás: `cargo update -p pin-project-lite` (Rust lockfile), **tulajdonosi/külön job tárgya**; a felhatalmazás tiltja, hogy itt módosítsam. Minden ma nyitott PR-t érint ezen a bázison. |

### Határok, amelyeket betartottam

Nem módosítottam production kódot, CI-t, workflow-t, a Baseline 01-et, a
`.mutation-baseline.json`-t. Nem vezettem be új trust-bundle szerepet, mezőt vagy
wire-formátumot. Nem kötöttem be a csomagot. Nem vendoroltam a `ref/` elavult
vektorfájlját. Nem volt valódi release-aláírás, countersign, publikáció, OCI,
Forms-pin migráció, merge vagy védett ág módosítása. `--no-verify` nem történt: a
commitot a repó saját `commit-msg` hookja (`tools/git_hook_commit-msg.sh`,
`tools/init-hooks.sh`-sal telepítve) Vault Transittal aláírta.

---

## 8. Mérési integritási megjegyzés (fontos)

Egy **külső folyamat írta a munkafát mérés közben**: a
`kb_watch.py --source /tmp/.../factory-run` (PID 797744, 09:09-kor indult) a KB-watcher,
amely a klónban **321 companion `.yaml` sidecart** átírt (és 13 újat létrehozott).

- **Mérve, hogy nem érinti a Go-eredményeket:** `git diff --name-only | grep -cE '\.(go|json)$'` → **0**. Egyetlen `.go` forrás és egyetlen `testdata/*.json` vektorfájl sem változott; a vektorok sha256-ja a README-vel egyezett (C7).
- **Igazolva friss klónnal:** egy `--depth 1` friss klón `git status` szerint **tiszta**, és a `pkg/trustbundle/trustbundle.yaml` sha256-ja `ae34696c…`, míg a munkafában `bc9bcdeb…` — tehát a drift a watcheré, nem a repóé.
- **Kezelés:** commit előtt minden sidecart visszaállítottam (`git checkout --`), és **csak a két szándékolt fájlt** stageltem. A commit tartalma pontosan 2 fájl / +41 sor.
- **Napló:** `09-worktree-watcher-drift.txt`.

Ez a gyár környezeti sajátossága, nem a Relay hibája — de bármely jövőbeli
mérésnél ugyanígy jelen lesz, ezért rögzítem.

---

## 9. Elfogadási kapu

| # | Kritérium | Verdikt | Bizonyíték |
|---|---|---|---|
| AC-A2-G1 | a gap-analysis minden sora újramérve (parancs + kimenet); eltérés jelentve | **PASS** | 2. szakasz, 14 sor újramérve, **eltérés nincs**; a két UNVERIFIED pont lezárva (C19) ill. nevesítve (7. szakasz) |
| AC-A2-G2 | a 21 + 37 + 9 vektor differenciális egyezése; a vektorfájl sha256 egyezik a `testdata/README.md`-vel | **PASS** | C4–C7: `V01…V21`, `AD01…AD37`, `RT01…RT09` mind PASS; mind az 5 sha256 egyezik |
| AC-A2-G3 | AC-A2-03..06 soronként meglévő tesztre leképezve `file:line`; a fedetlen sor megnevezve | **PASS** | 3. szakasz: 4 AC, 31 követelmény-elem, mind fedett; **fedetlen sor nincs** (ez maga a mért eredmény) |
| AC-A2-G4 | mutációs eredmény csomagonként, bontásban; minden túlélő osztályozva; gap-hez teszt, bevetett hibával mérve | **PASS** | 5. szakasz: `lived = 0` mindkét csomagban; a 3 `NOT COVERED` osztályozva (2 equivalent, 1 gap); a gap-hez teszt, 3 bevetett hibával, mind a megnevezett okból bukik |
| AC-A2-G5 | reachability: production-hívó hiánya `file:line`/`grep` kimenettel; `scaffold` kimondva | **PASS** | 4. szakasz: grep (nulla találat) + `deadcode` 37 szimbólum + pozitív kontroll; `scaffold` kimondva; a híd helye `module_admission.go:394`, bekötés nélkül |
| AC-A2-G6 | CI zöld a pontos head SHA-ra; draft PR base `integration/o1` | **FAIL (indokolt, jelentett)** | SHA-kötés **PASS**: mind a 16 check-run `head_sha`-ja == a push SHA (`7a90e922…`); draft PR #243 base **`integration/o1`** — **PASS**. CI: 14 success, 1 skipped, **1 failure** (`rust`). A bukás a `cargo-deny` *yanked crate* kapuja a bázis változatlan `Cargo.lock`-ján (`pin-project-lite 0.2.17`, ma yanked); az ág **0** Rust bemenetet érint, és a bázis 2026-11-30-i futása zöld volt. Minden Go-oldali kapu zöld. 6. szakasz. |
| AC-A2-G7 | UNVERIFIED/BLOCKED lista: a nyitott szerződési pontok név szerint | **PASS** | 7. szakasz: O1–O9 nyitott pont, D-A..D-D nevesített eltérés, U1–U5 nem mért |

---

## 10. Bizonyíték-index (`output/evidence/`)

Minden napló a parancsot és a nyers kimenetet tartalmazza, abban a sorrendben,
ahogy a mérés történt.

| Fájl | Mit bizonyít | Hivatkozó szakasz |
|---|---|---|
| `01-gotest-summary.txt` | a két (+`enginecli`) csomag `ok` a klónon | C2, 2. |
| `02-gotest-verbose.txt` | 149 teszteset nevesítve; a 21 + 37 + 9 vektor alteszt-névvel | C3–C6, C11, 2. |
| `03-reachability-grep.txt` | nulla production-importáló a `releaseadmission`-ra és az `enginecli`-re; a `trustbundle` három importálója | C14, C15, C17, 4. |
| `04-mutation-plan-all.txt` | mindkét csomag a teljes `mutation.yml` tervben (chunk 5 / chunk 4), `go_full=true` | C19, 5. |
| `05-mutation-releaseadmission.txt` | `gremlins_gate.py` verdikt: killed 136, lived 0, not covered 2, efficacy 100.00 | C20, 5. |
| `06-mutation-trustbundle.txt` | `gremlins_gate.py` verdikt: killed 46, lived 0, not covered 1 | C21, 5. |
| `07-mutation-per-mutant.txt` | a három `NOT COVERED` mutáns pontos helye, és hogy `Lived: 0`, `Not viable: 0`, `Timed out: 0` | 5. |
| `08-seeded-notcovered.txt` | a három `NOT COVERED` mutáns bevetett hibával: kettő elbuktatja a meglévő teszteket (equivalent), egy **nem** (gap) | C22, C23, 5. |
| `09-worktree-watcher-drift.txt` | a `kb_watch.py` watcher 321 sidecart átírt; `.go`/`.json` drift 0 | C31, 8. |
| `10-ac-mapping-grep.txt` | az AC-A2-03..06 leképezése `file:line`-nal | 3. |
| `11-multifailure-vectors.txt` | a hibaszám-hisztogram: 12 vektor ≥2 egyidejű hibával, `AD13` néggyel | AC-A2-05, 3. |
| `12-seeded-one-second-boundary.txt` | a `±1 s` határ három bevetett hibája, mind a megnevezett okból bukik | AC-A2-04, 3. |
| `13-contract-code-coverage.txt` | a 20 szerződéses eredménykód jelenléte production / teszt / vektor bontásban; `ARTIFACT_HASH_MISMATCH` = 0/0/0 | C28, C29, D-A, 7. |
| `14-deadcode.txt` | `deadcode -test=false ./...`: 37 + 10 elérhetetlen szimbólum, és a `trustbundle` pozitív kontrollja | C16–C18, 4. |
| `15-bridge-point.txt` | a mai production artifact-befogadási lánc `file:line`-nal, és hogy nincs `ReleaseStatus` forrás | 4. |
| `16-new-test-run.txt` | `gofmt`, `go vet`, az új teszt verbose futása, a két csomag `ok` | C24, C26, 6. |
| `17-seeded-new-test.txt` | az új teszt 3 bevetett hibája + pozitív kontroll; a bukás helye és oka | C25, 5. |
| `18-mutation-after-newtest.txt` | a mutáns `NOT COVERED` → `KILLED`; killed 137, coverage 99.28 | C24, 5. |
| `19-local-gates.txt` | szimbólum-drift (`NO SYMBOL DRIFT`), `docgate` lokális fail-closed oka, lefedettség 96.6% / 95.9% | 6., U1 |
| `20-companion-generator-lossy.txt` | a repó companion-generátora a `py-builder`-en kívül 36 sort törölt → kézi bejegyzés indokolva | 6. |
| `21-gap-row-enginecli-and-a3.txt` | az A3 három sémája; a `pkg/enginecli` 22 PASS + 6 `SKIP` (`TestRealEngine*`) | C10, C12, C13, 2. |
| `22-ci-checks-7a90e9221ff3041b6819299780c13ca6c3ee026a.txt` | mind a 16 check-run `head_sha` == a push SHA; 14 success / 1 skipped / 1 failure; a `rust` bukás mért oka | AC-A2-G6, 6. |
