# Következő fejlesztési ciklus: terv (O-6 séma-befogadás ‖ O-2 szemantikai pipeline)

**Státusz:** terv az O-1 TEST BASELINE CLOSED után (Relay `61bdc03`, 21 pass / 0 fail). Nem implementáció. A két szál fixture-rel egymástól függetlenül haladhat; az interfészeket az elfogadott szerződések szerint kezeli. Éles aláírás, countersign, release, valódi OCI, merge és production aktiválás **HOLD**. Tesztkulcsok és stub transport.

## 0. Amit a tervezés során ténylegesen találtam (nem feltételezés)

- **O-6:** az aláírás nélküli előkészítés **scratch-ben kész** (`patches/registry-policy-change-and-meta-schema.patch`, 55 registry + 28 státusz-verifier teszt, 33/33 mutáns, három aláíratlan jelölt, 21 ReleaseStatus-vektor). **Nincs registry-repóban, nincs CI-n.** A finding tartalmi elfogadása PENDING, aláírása HOLD, a Forms-pin migráció BLOCKED.
- **O-6 admission:** a közös A1–A4 szerződés (`release-admission-contract-draft.md`) **tervezet**, a production forma „külön döntés". Az O-1 trust bundle már megvalósítja ugyanezt a mintát (operátori digest-pin, minimum-verzió, freshness, anti-rollback, konfliktus) egy másik artifacttípusra.
- **O-2:** az Engine mint osztályozó hatóság elfogadott irány; a Relay-nek **nincs** Forms/Engine függősége (E4), a `normalizeObserved` nem-teszt hívója 0 (E5), a Relay-saját `iac.Evaluate` és az Engine között nincs paritás-bizonyíték (E12).
- **A modul oldalán** az `observe` kimenete és az identitás-ellenőrzés kész, de **nincs observation-elfogadó komponens**, amelyhez kapcsolódnának.

## 1. A szál: O-6 séma-befogadás (E1, E22, E23)

| WP | Tartalom | Bemenet | Acceptance | Függőség |
|---|---|---|---|---|
| **A1** | A scratch registry-patch (V-1…V-7 policy-change ellenőrzés, additív meta-séma) **feature-ágra a cic-schema-registry-be**, a pinelt builderben, draft PR | `patches/registry-policy-change-and-meta-schema.patch`, a `cic-schema-registry-builder` image | a registry saját CI-kapui zöldek a **pontos head SHA-ra**; a 81 célzott teszt és a mutánsok a hivatalos útvonalon; a meglévő tartalmon 0 új hiba | nincs |
| **A2** | **Release-admission Go-csomag a Relay-ben** (`pkg/releaseadmission`): A1 hitelesség (külső trust anchor, aláíró-jogosultság), A2 identitás (content/artifact digest), A3 frissesség (`ReleaseStatusHead`, rollback/replay), A4 alkalmazhatóság (`ReleaseStatus`); a **meglévő `pkg/trustbundle`-ra épít** | `release-admission-contract-draft.md`, a 21 vektor, a Python referencia-verifier | a 21 vektor Go-ban **differenciálisan** egyezik a Python referenciával; negatívok: A1/A2, prioritás, időhatár, bootstrap, rotáció; mutációs ratchet; tesztkulcsok | A1 nem szükséges (fixture) |
| **A3** | A három PoC-séma (`network-space` v0.1.1, `subnet` v0.1.1, `network-interface` v0.4.5) **alkalmazhatósága**: a státusz-rekord és a befogadás a használt sémákra | a három aláíratlan jelölt | a befogadás az **alkalmazhatóság nélkül elutasít**, azzal elfogad; aláírás nélkül, tesztkulccsal | A2 |

**Kimarad (HOLD / BLOCKED):** a finding aláírása és accepted státusza, countersign, release-aláírás, Forms-pin migráció.

## 2. B szál: O-2 szemantikai pipeline (E2, E4, E5, E12)

| WP | Tartalom | Bemenet | Acceptance | Függőség |
|---|---|---|---|---|
| **B1** | **Observation-elfogadó a Relay-ben:** az `observe` válaszát (1) a provider-séma ellen validálja (kész), (2) a `CheckObservation`-nel (resource + scope identity, **kész, nincs bekötve**) ellenőrzi, (3) `normalizeObserved`-del coverage-et állít elő; **csak ezután** lesz „elfogadott megfigyelés" | `pkg/realization`, a modul `observed.go`, az Engine `observation` bemeneti szerződése | fixture-alapú: a nem egyező resource/scope **nem** válik állapottá; a `normalizeObserved` nem-teszt hívója ≥1 (`deadcode`/hívási út); mutációs ratchet | nincs |
| **B2** | **Relay → Engine él (E4)** vékony, **parancssori** interfésszel (az O-1 `wasmcanon` mintája: nincs szolgáltatás, nincs FFI, pinelt, reprodukálható build); a Relay a materializált objektumot és a megfigyelést adja, az Engine **verdictet** ad | Engine `INTEGRATION-CONTRACT.md`, Forms materializáció | a verdict a Relay oldalán **nem újraszámolt**, hanem az Engine hatósága; negatívak: hamis/hiányzó coverage, ismeretlen verdict-szókészlet fail-closed | B1 (fixture-rel párhuzamos) |
| **B3** | **Forms materializáció fixture-lánc (E2):** deklarált intent → Forms → materializált objektum → Engine bemenet, a **pinelt** Forms/registry commiton | `forms/tools/p5/engine-harness-go`, a Forms pinek | a lánc egy rögzített commit-halmazon fut; a pin ↔ registry-main eltérés (`UNVERIFIED` a mátrixban) mérve | B2 |
| **B4** | **Paritás (E12):** a Relay-saját `iac.Evaluate` és az Engine verdictje **differenciálisan**, a v1 fixture-ökön; a Relay-saját út referencia marad | a két megvalósítás szókészlete | a kimenetek egyeznek vagy a különbség **nevesített** | B2 |
| **B5** | **Állapot- és evidence-rögzítés (E10, E11, E17):** az elfogadott megfigyelés → osztályozás → aláírt állapot-commit (tesztkulcs, helyi git) és V2 evidence, **production útvonalon** (`RecordDrift` nem csak a demóból) | `core/nexus/{drift,recorder}`, a V2 forrás | a drift-rögzítő út a `cmd/relay`-ből hívott; a rekord a független verifierrel ellenőrizhető | B2 |

## 3. Közös acceptance

| Mérföldkő | Tartalom |
|---|---|
| **M1 — fixture-alapú teljes megfigyelési pipeline** | deklarált intent → Forms → (stub) observe → identitás-ellenőrzött, coverage-es megfigyelés → Engine verdict → rögzített állapot + V2 evidence → **független verifier**; pozitív és negatív ellenpróbák (hamis identitás, hamis coverage, nem alkalmazható séma, hamis principal/context) |
| **M2 — folyamat-szintű Relay futás (külön mérföldkő)** | **a `cmd/relay` bináris tényleges indítása** konfigurációval (`CIC_TRUST_BUNDLE*`, `CIC_ABI_*`, `CIC_REALIZATION_CONTEXT*`, `CIC_TRACE_V2_DIR`, `CIC_API_*`), HTTP API-n át hívott workflow, a `/v1/proof/verify`-tól független ellenőrzés; ez az első **folyamat-szintű** bizonyíték (eddig összeállított komponensek) |
| **M3 — valódi OCI** | **külön tulajdonosi engedély**; a `CheckObservation` valódi válaszon, a provider-oldali IAM-állítás |

## 4. Interfészek a két szál között

- **O-6 → Relay admission:** a `releaseadmission` ugyanazt az operátori trust bundle-t használja (új szerep vagy új bundle-mező: **szerződés-kiegészítés, tulajdonosi döntés**, mint a `profile:sign` esete).
- **O-6 → B3:** a Forms **pinelt** registry-commitot használ (BLOCKED: a pin migrációja HOLD); a B3 az **aktuális pinen** fut, a migráció nélkül.
- **B1 → B2/B5:** az elfogadott megfigyelés típusa (coverage + identitás-bizonyíték) a közös interfész; B1 rögzíti.

## 5. Tulajdonosi döntések, amelyek a tervet érintik (javaslattal)

1. **Az admission production formája (A2):** javaslat **Go-csomag a Relay-ben**, a meglévő trust bundle-re építve, a Python referencia differenciális orákulum. (Alternatíva: külön szolgáltatás: a terv nem javasolja.)
2. **A Relay → Engine él formája (B2):** javaslat **pinelt parancssori Engine-hívás** (O-1 `wasmcanon` minta), nem Go-függőség és nem szolgáltatás. A Go-függőség a Relay `go.mod`-ját és a CI-t kötné az Engine kiadási ritmusához.
3. **Új trust-bundle szerep/mező a release-admissionhöz** (pl. `release-status:issue`, a draft 9.2 szerint): szerződés-kiegészítés.

## 6. Nem cél ebben a ciklusban

Az O-1 általános bővítése; teljes artifact-governance; rollback (O-3, külön aktív fázis); aláírt build-attesztáció; kulcséletciklus; a D5-2 teljes realization context; valódi OCI.
