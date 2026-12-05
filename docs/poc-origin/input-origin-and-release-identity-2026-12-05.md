<!-- SPDX-License-Identifier: CC-BY-NC-SA-4.0 -->
# A workflow input eredete és a primitive/grammar release identitása — 2026-12-05

**Státusz: felmérés; a javaslatok elfogadva (4. szakasz), implementáció ettől a dokumentumtól külön.** Kód nem változott. A 2. szakaszban két helyi mérés van, a többi statikus olvasás.
CIC_Relay `main` `06d72d6` (ORIGIN-2 benne), cic-primitives `primitives/@v0.2.1` (`d661523`), cic-primitive-forms `f128017`.

## 1. A workflow input: három külön követelmény

| Követelmény | Mi van ma | Hiány |
|---|---|---|
| **eredeti bájtok megőrzése** | a bemenetet egészben olvasó lépés `input_digest`-je és a megőrzött **kanonikus** bájtok (`pkg/stepinput` `Canonical`, IC-8..11) | a kliens által küldött bájtok nem maradnak meg: a `Setx` dekódolt térképet kap; a számok eredeti írásmódja sem (`NO_RAW_EVIDENCE`) |
| **hitelesített eredet és jogosultság** | a materializációs jegyzék a szerzői dokumentumot és az értelmezési környezetet fedi | a workflow input többi tagját (erőforrás, observed kind, scope, registry commit, verifier-leírások, binding) senki nem írja alá; a context `principal` tagja a Relay állítása, nem a kibocsátó aláírása |
| **végrehajtáshoz kötés** | authorization record `input_digest`, lánchash, composition: a kiértékelt bemenet tagjai a reference lépés `input_digest`-jéig visszavezethetők | az execution context v3 mezői (`workflow_id`, `trust_mode`, `principal`, `realization_context_digest`, `execution_id`) között nincs bemenet-digest; a kötés lépésenkénti |

### Javaslat (WI-D1): nem új artifact-formátum

A materializációs jegyzék **új verziója** (`cic-materialization-manifest/2`) kapjon egy tagot: `workflow_input_digest`, a teljes workflow input kanonikus digestje. Az aláíró, a jogosultság (`approves`) és az aláírási bemenet (CICRELSIGv1, `artifact:sign`) változatlan, a bundle-ben az új verziót kell jóváhagyni.

`workflow_input_origin` ekkor pontosan akkor igazolt, ha (a) a jegyzék hitelesített, (b) az artifactban van a bemenetet egészben olvasó, sikeres lépés, amelynek `input_digest`-je a jegyzék értéke, (c) a megőrzött bájtok ezt adják, és (d) a `step_input_composition` igazolt, tehát a kiértékelt bemenet minden hívói tagja innen származik.

Körkörösség nincs: a bemenet tartalmazza a receiptet, de a receipt nem hivatkozik a jegyzékre, ezért a szerző aláírás előtt determinisztikusan kiszámolhatja.

**Amit ez sem állít:** a kanonikus alakot hagyja jóvá, nem a küldött bájtokat; nem köti a jóváhagyást egyetlen `execution_id`-hez (ugyanaz a jóváhagyott bemenet újra futtatható: Replay HOLD); időbizonyíték nincs.

Az eredeti bájtok megőrzése ettől független egység: a bejáratnál (API) kellene a kapott törzset megőrizni és a kanonikus alakhoz kötni. A PoC-hoz javaslat: külön, nem kötelező claimként nyitva hagyni (a `composition_source_tokens` mintájára), amíg nincs döntés.

## 2. Primitive és grammar release

A jegyzék `release` tagjai (`primitive_release`, `primitive_source_commit`, `primitive_build_hash`, `grammar_sha256`, `grammar_schema_sha256`) ma **hitelesített szerzői állítások**.

| Mérés | Eredmény |
|---|---|
| a Forms `cic-primitives-73ae469-6a188078` grammar pin 12 fájlja a `release/cic-primitives-v0.2.1.yaml` `artifacts.files` digestjeivel | **12/12 bájtra azonos** |
| a rekord `provenance.grammar_sha256` / `grammar_schema_sha256` | `check_grammar.py` / `instance-grammar.schema.yaml` digestje (base64) |
| `pkg/registryrelease.Verify` a rekordra, üres policyval | `content_integrity: UNSUPPORTED_ENVELOPE` (envelope 3), minden további pont `NOT_EVALUATED` |

Tehát az identitás igazolásának helye **a már aláírt `PrimitiveRelease` rekord** (envelope 3, `cic-primitives` `docs/en/RELEASE-RECORD-CONTRACT.md`), új formátum nem kell:

1. a verifier a rekordot a pinelt trust policy szerint fogadja el (a `registryrelease` envelope 3 támogatása, a szerződés konformancia-vektoraival);
2. a jegyzék öt `release` tagja a rekordból következik (`version`, `provenance.source_commit`, `release.build_hash` és a két provenance digest `sha256:` hex alakban);
3. a Forms grammar pin minden fájlja szerepel az `artifacts.files` listában ugyanazzal a digesttel.

Ez új claim (`grammar_release_identity`); hogy kötelező-e, döntés. Korlát: valódi elfogadáshoz valódi trust policy kell (HOLD); a fejlesztői tanúsítvány **2026-12-31 13:22:59 UTC**-kor lejár, a rekordhoz külső időbizonyíték nincs (T3 HOLD). A Forms a grammar pint maga is ideiglenes P0 kompatibilitási profilnak mondja; a 12/12 egyezés ezt nem változtatja meg.

## 3. Döntést igénylő pontok

| # | Döntés | Javaslat |
|---|---|---|
| WI-D1 | `workflow_input_digest` a jegyzék `/2` verziójában | igen; a `/1` jelentése változatlan |
| WI-D2 | az eredeti küldött bájtok megőrzése a PoC kötelező része-e | nem; külön, nyitott, nem kötelező claim |
| PR-D1 | `grammar_release_identity` claim a `PrimitiveRelease` rekord alapján; kötelező-e a teljes acceptance-hez | claim igen; kötelező: igen, szintetikus rekorddal mérve |

A `/2` jegyzék a `ProviderCorrespondence` digestjének (M-D1) is a helye lehet: a `/1` a nem `null` értéket elutasítja, és ez szabály, amelynek változása új azonosítót kíván.

## 4. Döntések (tulajdonos, 2026-12-05)

| # | Döntés |
|---|---|
| WI-D1 | **IGEN.** A `workflow_input_digest` még a Relay #295 integrációja előtt kerül a végleges `cic-materialization-manifest/2` szerződésbe. A `/2`-ben kötelező, a `correspondence_digest` viszont digest **vagy** `null`: a megfeleltetés szüksége és a workflow input hitelesítése független. A `/1` jelentése és bájtjai változatlanok. A korábbi kísérleti `/2` vektorok az új követelmény teljesítése nélkül nem fogadhatók el. |
| WI-D2 | **IGEN.** Az eredeti kliensbájtok megőrzése külön, nem kötelező claim. A kanonikus bemenet veszteségmentes és egyértelmű értelmezése követelmény marad: a veszteséges vagy többértelmű dekódolás elutasítása nem opcionális. |
| PR-D1 | **IGEN.** `grammar_release_identity` kötelező claim, a meglévő `PrimitiveRelease` envelope 3 szerződés alapján, szintetikus aláíróval mérve. A ténylegesen használt grammar-fájlok identitását kell ellenőrizni, nem csak a release rekord állításait. |
| `provider_correspondence` | **IGEN**, kötelező claim. Megfeleltetés nélkül akkor igazolt, ha a hitelesített jegyzék nem nevez meg megfeleltetést, és a tényleges kiértékelés sem használ. |
| valódi hálózati séma | külön munkaszál: a `NetworkSpaceOracleCloud` nem kulcsos listája a meglévő Primitives, Forms és Engine szemantikából; mezőelhagyás, mesterséges kulcs, implicit listakonverzió nem elfogadott |

A teljes acceptance fail-closed; a szintetikus és a valódi bizalmi környezet eredménye elkülönül. Éles aláírás, élő OCI, Root CA, T3 és Replay **HOLD**.
