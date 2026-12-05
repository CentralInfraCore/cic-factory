# CIC Ökoszisztéma Térkép

Kanonikus referencia — agent session-ök között nem kell újra feltérképezni.
Forrás: `jobs/map-private-source`, `jobs/deep-inspect-private-repos` output-ok (2026-06-06).

---

## Mért állapot (2026-12-05)

Négy szint külön állítás: **repóban megvalósított** (a kód létezik), **ágba integrált** (melyik ágon), **publikált
release-ben elérhető**, **integrációs méréssel igazolt**. A lenti mérés a
[technológiai PoC baseline](poc-baseline-2026-12-05/README.md): szintetikus bizalom, stub szolgáltató, négy leképezett
mező, külső fél még nem reprodukálta. Egyik sor sem production-állítás.

| Komponens | Ágba integrált | Publikált release | Integrációs méréssel igazolt (pin) |
|---|---|---|---|
| CIC_Relay | `main` | nincs GitHub Release | binding, 12 kötelező claim, `o1verify` 10 (`c823610`) |
| cic-primitive-engine | `main` | nincs GitHub Release | evaluator, forrásból építve (`109d3e2`) |
| cic-primitive-forms | `main`: P1–P4 első egységek, P5-1–3 (fixture receipt), keyed listák | nincs | materializáció és keyed receipt újraszámolása (`f128017`) |
| cic-module-oracle-cloud | **`devel`**; a `main` elmarad (2026-12-05-én 79 commit) | a mért lánc nem release-t, hanem commitot pinel | megfigyelési út, committed WASM (`a59e0fc`) |
| cic-primitives | `devel`; a `main` elmarad | `primitives/@v0.2.1` tag, envelope 3 | grammar-fájlok és release-rekord, szintetikus trust alatt |
| cic-schema-registry | `main` | fájlonként aláírt rekordok; elfogadott bizalmi horgony szerinti admisszió nincs (HOLD) | a két NetworkSpace séma (`9560122`) |
| cic-factory-core | `main` | `core/@` tagek (`core/@v0.5.0`-ig); GitHub Release és stabilitási szerződés nincs | nem része a baseline mérésnek |

---

## Repo áttekintés

| ID | Helyi path | Remote | Szerep |
|---|---|---|---|
| `cic-relay` | `${CIC_RELAY_PATH}` | `CIC_Relay.git` | Runtime végrehajtó (Go 1.26), kötési és elfogadási lánc, önálló verifier (`o1verify`) |
| `cic-schemas` | `.../CIC-Schemas` | `CIC_Schemas.git` | Schema compiler + Vault signing (Python) |
| `cic-schemas/postgresql` | `.../schemas/postgresql` | `CIC_Schemas.git` (branch: postgresql) | PostgreSQL schema példa + signed release |
| `cic-schemas/template` | `.../schemas/template` | `CIC_Schemas.git` (branch: template) | Meta-schema sablon |
| `cic-basic-knowledge` | `.../MCPs/private/source/CentralInfraCore/CIC-basic-knowledge` | `github_private.git` | Fogalmi KB forrás (NDJSON + MD + YAML) |
| `cic-mcp-private` | `.../MCPs/private` | (private) | KB indexáló + MCP szerver (Python, 25 tool) |
| `cic-schema-registry` | `${CIC_SCHEMA_REGISTRY_PATH}` | `cic-schema-registry.git` | Konszolidált séma-repó — publikus, `base-repo` `schema-registry/main` flavorjából ágazva (2026-09-09) |
| `cic-primitives` | `.../primitives-group/primitives` | `cic-primitives.git` | Meta-séma réteg: 7 atom + aggregate-k (saját repó marad, a kernel bundle-je is átkerült a `cic-schema-registry`-be) |
| `cic-compute` | *(archivált)* | `cic-compute.git` | **Archivált 2026-09-09** — tartalma migrálva: `cic-schema-registry/general/compute/` |
| `cic-kubernetes` | *(archivált)* | `cic-kubernetes.git` | **Archivált 2026-09-09** — tartalma migrálva: `cic-schema-registry/general/kubernetes/` |
| `cic-network` | *(archivált)* | `cic-network.git` | **Archivált 2026-09-09** — tartalma migrálva: `cic-schema-registry/general/network/` |
| `cic-storage` | *(archivált)* | `cic-storage.git` | **Archivált 2026-09-09** — tartalma migrálva: `cic-schema-registry/general/storage/` |
| `cic-yang` | *(archivált)* | `cic-yang.git` | **Archivált 2026-09-09** — tartalma migrálva: `cic-schema-registry/standards/yang/` |
| `cic-primitive-forms` | `.../CentralInfraCore/cic-primitive-forms` | `cic-primitive-forms.git` | Séma-vezérelt primitív-feldolgozó könyvtár (Rust + Go, közös corpus); materializáció és fixture receipt. Nem hoz jogosultsági döntést, nem második engine |
| `cic-primitive-engine` | `.../CentralInfraCore/cic-primitive-engine` | `cic-primitive-engine.git` | Conformance, drift, digest és receipt-ellenőrzés (Rust + Go); a Forms eredményét nem értelmezi újra |
| `cic-module-oracle-cloud` | `.../CentralInfraCore/cic-module-oracle-cloud` | `cic-module-oracle-cloud.git` | OCI provider-modul (WASM); a képesség a `devel` ágon él |
| `base-repo` | `.../base` | `base-repo.git` | Sablon repo: Makefile, CI, docs struktúra |
| `ois-github` | `.../OpenIntentSign/github` | `OpenIntentSign/.github.git` | OIS trust modell spec (nem implementáció) |
| `cic-factory` | `${CIC_WORKDIR}` | `cic-factory.git` | Agent factory (ez a repo) |

**Megjegyzés:** Az öt `cic-compute`/`cic-kubernetes`/`cic-network`/`cic-storage`/`cic-yang`
domain-repó 2026-09-09-én migrálva lett a `cic-schema-registry`-be és archiválva
lett a forrás (mindegyik `main`-je előre mutató jelzést kapott). A `cic-primitives`
NEM archiválva — önálló repóként fejlődik tovább, a kernel bundle-je párhuzamosan
él a `cic-schema-registry/general/primitives/`-ben is. **Ez a bekezdés
2026-09-10-i utólagos regisztráció** — a `cic-schema-registry` és az öt archiválás
sosem ment át a factory job-pipeline-en (lásd `docs/*` egyéb szakaszainál is: a
`cic-primitives — 7 irreducibilis atom` és `Adatfolyam` szekciók még a régi,
2026-06-06-i állapotot tükrözik, ezt a passzt szándékosan nem bővítettem rájuk).

---

## Adatfolyam

```
github_private (NDJSON gráf + MD docs)
    │ make_source.py indexálja
    ▼
cic-mcp-private/kb_data/pkl/     ← FAISS + BM25 + graph_nodes + graph_edges
    │ MCP stdio protokoll
    ▼
AI asszisztens (Claude) ←→ fejlesztő

CIC_Schemas (Python compiler + Vault signing)
    │ aláírt YAML artifact-ok
    ▼
CIC_Relay/core/cabinet  ← betöltés + ValidateSchema()
    │ wazero WASM végrehajtás
    ▼
ProofTrace (chain_hash + Vault Transit signature)
```

---

## CIC-Relay architektúra — amit agenteknek tudni kell

**A relay stateless végrehajtó motor. Nem hajt végre kódot közvetlenül.**

| Réteg | Csomag | Funkció |
|---|---|---|
| HTTP API | `cmd/relay` | `:8080`, `/set`, `/v1/schema/compile`, `/v1/schemas/pipeline`, `/v1/repo/ci`, `/v1/proof/verify`, `/healthz` |
| Végrehajtó | `core/cabinet` | Schema/module/workflow registry, wazero WASM, ProofTrace |
| Natív modulok | `core/modules/` | `certselfsigned`, `cibuild`, `schemacompile`, `schemapipeline` |
| GitOps | `core/nexus/git` | ExecGitOps, RepoRegistry, git host functions WASM-nak |
| IaC betöltő | `core/nexus/iac` | FileSource, GitSource, IaCLoader, IaCValidator |
| Crypto | `core/nexus/crypto` | Vault Transit signing (ProofTrace) |
| Operator | `core/nexus/operator` | PollingWatcher, Lifecycle, Operator |
| Recorder | `core/nexus/recorder` | GitStateRecorder → Vault-signed audit commit |

### A relay mint CI-végrehajtó (2026-07-26 óta)

A relay kap egy **git repót és egy commit id-t**, végigviszi a buildet, és
aláírt artifactot ad vissza. Két útvonal:

| Útvonal | Workflow | Mire |
|---|---|---|
| `POST /v1/repo/ci` | `cic.repo.ci` | bármely repó, amiben van `Makefile` |
| `POST /v1/schemas/pipeline` | `cic.schemas.pipeline` | CIC-Schemas repók |

A build **a builder konténerben** fut (`docker exec <builder> make <target>`),
nem a relay folyamatában — a toolchain abban a konténerben marad, amit az
üzemeltető felügyel. Indítás: `make relay.up`, futtatás: `make relay.ci`
(lásd a relay repó `docs/{en,hu}/pipeline/relay-container.md`).

**Mit attesztál a kimenet:**

| Érték | Mit jelent |
|---|---|
| `build_hash` | `sha256(raw_artifact)` — **tiszta tartalom-digest**; két különböző commit azonos kimenettel azonos értéket ad, és ez helyes |
| `verification_root` | a verification manifest Merkle-gyökere — **ez azonosítja a buildelt revíziót** |
| `source_ref` / `source_tree_digest` | a klónozott repó commitja és fatörzs-digestje |

CI-attesztációhoz a `verification_root`-ot kell nézni, nem a `build_hash`-t.
2026-07-25 előtt a provenance elveszett a láncon, és két különböző commit
megkülönböztethetetlen volt (CIC_Relay#96/#97).

**Szándékosan elérhetetlen:** a `ci.build@1.0` modul regisztrált, de egyik
workflow `Steps[]`-jében sincs — a relay saját folyamatában futtatna make-et,
ami felszámolná az izolációt. Sorsa: CIC_Relay#101.

**Plugin rendszer:** A valódi végrehajtók `.so` fájlok (Go plugin, `plugin.Open()` + `Lookup()`). A WASM modulok iSDK (guest) + host frame (executor) kettőssel futnak.

**Amit NEM csinál a relay core:**
- ❌ nem hajt végre Terraform-ot közvetlenül
- ❌ nem ír kódot `core/nexus/` alá sem domain logikát — az pluginokban él
- ❌ nem az agenteknek kell `.go` fájlokat írni a `core/` alá új domain logikáért

---

## CIC-Schemas architektúra

```
CIC_Schemas/
  tools/compiler.py          — schema compiler CLI
  tools/releaselib/
    vault_service.py         — VaultService.sign() → vault:v1:... signature
    git_service.py           — release commit-ok
  tools/schemalib/validator.py — séma validáció
  docs/en/
    architecture.md          — schema compiler architektúra
    workflow.md              — fejlesztői workflow
  schemas/postgresql/        — PostgreSQL schema példa (branch: postgresql)
  schemas/template/          — meta-schema sablon (branch: template)
```

**Signing lánc:** `VaultService.sign(digest_b64, key_name)` → `vault:v1:...` — a privát kulcs soha nem kerül ki a Vault-ból.

---

## cic-primitives — 7 irreducibilis atom

`Shape`, `Role`, `Behavior`, `Contract`, `Address`, `Identity`, `Event`

Minden domain objektum (compute, kubernetes, network, storage, yang) ebből vezethető le. Nem IaC tool, nem YANG leíró — meta-séma réteg.

Elérési út: `schemas/atomic/` (7 atom YAML), `schemas/aggregate/`, `schemas/domain/`, `schemas/adapters/`, `schemas/examples/`

---

## PoC demo fázisok — CIC szerepe

| Fázis | Terraform | CIC szerepe |
|---|---|---|
| 8.1 | Kézzel futtatja a fejlesztő | Observer/recorder — figyel, rögzít |
| 8.2 | Kézzel futtatja a fejlesztő | Observer/recorder |
| 8.3 | Kézzel futtatja a fejlesztő | Observer/recorder |
| 8.4 | CIC triggereli | Aktív beavatkozás: `intent/` branch push → OIS check → Terraform apply |

**Kritikus:** 8.1–8.3-ban a CIC nem avatkozik be a végrehajtásba. Ne tervezz CIC→Terraform triggert ezekbe a fázisokba.

---

## MCP (cic-graph) KB lefedettség

A `cic-graph` MCP szerver 25 tool-lal érhető el. KB tartalmaz:
- `context/CONTRACT.md`, `SYMBOLS.md`, `LIMITS.md` — kanonikus axiómák (rule-bonus prioritizálva)
- Relay architektúra fogalmak (ProofTrace, cabinet, nexus)
- Domain objektum sémák (primitives, compute, kubernetes, network, storage, yang)
- PROMPTMAP.yaml task-ok minden repo `ai/` könyvtárából

**MCP konfig:** `CIC/.mcp.json` (stdio mód) — Agent tool örökli a session config-ot. `run-job.sh` nem örökli (explicit `--mcp-config` flag szükséges).

---

## Vault — keresztülívelő függőség

| Repo | Vault szerepe | Kulcsnév |
|---|---|---|
| CIC_Schemas | Schema artifact signing (Transit) | `cic-my-sign-key`, `cic-dev-sign-key` |
| CIC_Relay | ProofTrace signing, PKI bootstrap | `cic-root-ca-key` |
| cic-factory | Commit-msg hook signing | `cic-my-sign-key` |

**PKI lánc:** `Root CA → Intermediate CA → CIC Source CA → Developer cert`
(`CN=Gabor Zoltan Sinko`, `email:sgz@centralinfracore.hu`)

**Scaffold figyelmeztetés:** `pki_verify.go` bekötése scaffold — CA lánc üzemeltetési infrastruktúrája (Vault PKI engine) még nem bootstrapped.

---

## repo-specifikus AI kontextus fájlok

Minden repóban (ahol van) az `ai/` könyvtár tartalmaz:
- `ONBOARDING.md` — hogyan állj neki
- `SYSTEM_CONTEXT.md` — kötelező session kontextus
- `PROMPTMAP.yaml` — task-ok listája (MCP-n keresztül elérhető)
- `DECISIONS.md` — döntési log
- `ROADMAP.md` — milestone térkép

Ezeket az agent **olvashatja a klónból** — nem kell MCP-n keresztül előkeresni.

---

## Háromszintű státusz (emlékeztető)

| Státusz | Jelentés |
|---|---|
| **implemented** | kódban él, tesztek fedik, CI zöld |
| **scaffold** | kódban van, szándékosan bekötetlen — előfeltétel hiányzik |
| **concept** | dokumentált, nincs runtime megfelelő |

Scaffold nem hiba — szándékos és előfeltételhez kötött.

---

*Frissíteni: ha új repo csatlakozik, vagy architektúrális döntés változik. Forrás: `jobs/map-private-source/output/repos.yaml` + `jobs/deep-inspect-private-repos/output/`.*
