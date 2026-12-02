# A `schemas/index.yaml` tulajdonjoga és a lejárt `validity.until` (célzott tisztázás)

**Státusz:** célzott tisztázás a tulajdonosi döntéshez; **nem** döntés, **nem** újabb architekturális projekt. Nincs commit, push, aláírás, release. Mérés: 2026-11-27; a registry `main` `3d493d5`, a base-repo `main`/`schema-registry/main`/`schemas/main`/`devel` ágai és a `schema-registry@0.1.0` tag (`f18f375`).
Jelölés: `MÉRT` = fájl-olvasás vagy futtatás; `UNVERIFIED` = nem mértem.

## 1. A kérdés

A `behavior_change` és a `security_finding` **általános CIC release-metaadat**, vagy **kizárólag registry-specifikus szerződés**? A válasz dönti el, hol éljen a meta-séma kiterjesztése. A kérdés nem a mezők alakjáról szól (az additív irány marad), hanem a **tulajdonjogról**: a következő sablonfrissítés ne írhassa felül az O-6 szerződését.

## 2. Mért tények a tulajdonjogról

| Tény | Mérés |
|---|---|
| A `schemas/index.yaml` **közös base-repo sablonfájl** | bájtra azonos (`sha256` `6d9c5cce…`) a base-repo `main`, `schema-registry/main`, `schemas/main`, `devel` ágán **és** a registryben a módosítás előtt; a `schema-registry@0.1.0` tagban is megvan |
| A registry `dependency.yaml` (tag `schema-registry@0.1.0`, `mode: remote-merge`) `imported_paths` listája | `.github/`, `Makefile`, `mk/`, `tools/`, `docker-compose.yml`, `Dockerfile`, `docs/`, `features/`, `tests/`, `project.yaml`, `project.schema.yaml`, `md.meta.schema.yaml`, `requirements.*`, `renovate.json`, `LICENSE*`, `README.md`, `feature-list.md`. **A `schemas/` nem szerepel** |
| Ki **olvassa** a dependency.yaml-t / a `remote-merge`-t? | a registryben és a base-repo-ban **nincs olvasó kód** (grep): a frissítés mechanizmusa **deklaratív/kézi, a gépi alkalmazás UNVERIFIED** |
| Helyi eltérés **már van** a sablontól | a registry `tools/infra.py`, `tools/compiler.py`, `project.yaml` **eltér** a `schema-registry@0.1.0` tag fájljaitól; a `tools/registry_validate.py`, `tools/registrylib/*`, `tools/generate_latest.py` a base tagban **nincsenek** (registry-eredetűek). A `tools/` ráadásul `imported_path` |
| Hol használja a base tooling a meta-sémát? | `project.yaml` `canonical_source_file: schemas/index.yaml`; a `tools/infra.py` betölti és ellenőrzi; a registry CLAUDE.md szerint a `compiler validate` csak ezt az örökölt sablont tölti be, a valódi `general/` tartalmat nem éri el |
| A registry per-file séma-release-ei **nem** felelnek meg neki | 667/667 hiba az aláírt release-eken, 193/193 a többi `spec`-kulcsos fájlon (a régi és az új meta-sémával azonosan): a meta-séma az örökölt bundle-modellt írja le |
| A `MANIFEST.sha256` | a `schemas/index.yaml` és a `tools/registry_validate.py` szerepel benne; a módosításuk a `sha256sum -c` ellenőrzést megbuktatta, ezért a patch **a két bejegyzést helyben frissíti** (2 sor). **Külön lelet:** az alap MANIFEST már **elavult**: **78** követett fájl nincs benne, és nincs rendezve; a `manifest-update` teljes újragenerálása 90 sort vinne be, ezt **nem** a security-fix patch végzi (külön backlog) |

### 2.1 Két mért tulajdonság, amely a megoldások választását korlátozza

1. **A "közös meta-séma + registry-kiterjesztés" kompozícióval nem érhető el.** Draft-07 alatt a base `metadata.additionalProperties: false` kizárja az új mezőket akkor is, ha egy másik séma definiálja őket: az `allOf: [base, registry-extension]` a jelölt dokumentumra **ugyanazt a hibát adja** (`Additional properties are not allowed ('behavior_change', 'security_finding')`), mint a base önmagában. Kompozícióhoz a **base-nek kell változnia** (pl. engedélyezett kiterjesztési névtér), vagy a registry külön, teljes meta-sémát tart.
2. **A helyi módosítás felülírása nem csendes.** Ha a sablonfrissítés a kiterjesztett `schemas/index.yaml`-t a base változattal cserélné (másolaton szimulálva), a **55 új tesztből 10 bukik** (a jelölés-érvényesítés és a meta-séma-tesztek), és a `registry_validate` elutasítja a jelölést hordozó fájlt ("extend the meta-schema first"). A CI tehát hangosan jelezné a felülírást; ez enyhíti, de nem szünteti meg a kockázatot (az első jelölt release előtt a `registry_validate` önmagában nem bukna).

## 3. Opciók

| Opció | Mi történik | Mért következmény | Értékelés |
|---|---|---|---|
| **A. Helyi módosítás** (a jelenlegi patch) | a registry a közös fájlt módosítja | működik; **eltér a base-repo négy ágától**; a felülírás nem csendes (10 teszt bukik); gépi frissítési mechanizmus nincs, így a tényleges kockázat UNVERIFIED | rövid távon elfogadható, **a felülírási kockázat nyitott** |
| **B. A base-repo közös meta-sémája** tartalmazza a mezőket | a változás a base-repo-ban, minden flavorra | indokolt, ha **általános** release-szerződés; több repót érint | csak az "általános" válasz esetén |
| **C. Közös meta-séma + registry-kiterjesztés** | a base változatlan, a registry külön fájlban bővít | **nem működik** a mostani `additionalProperties: false` mellett (2.1/1.) | a base módosítása nélkül kizárt |
| **D. Registry-tulajdonú, a sablonfrissítésből kizárt meta-séma** | a registry külön, teljes meta-sémát tart (pl. `schemas/registry-index.yaml`); a közös `index.yaml` érintetlen | tiszta felelősségi határ; a sablon-drift a saját másolatra vonatkozik; kettős karbantartás | elfogadható, ha a felelősségi határ ezt indokolja |

**Az "általános vagy registry-specifikus" kérdés szempontjai (nem döntés):** a `security_finding` a registry `findings/` tárára és a V-5 orákulumra hivatkozik, a `behavior_change` a **séma-dokumentumok** `policy_surface` szűkítését jelöli; a modul/WASM és a sablon release-ek más release-rekordot használnak (`project.yaml` `metadata`, #162). A **ReleaseStatus** ötlete viszont általános lehet (modulokra is), de az még nem meta-séma kérdés. Ha más flavor is bevezet finding-modellt, a B opció indokolt; addig a **D vagy az A** a kisebb hatókörű.

## 4. Célzott tulajdonosi kérdések

1. **Általános release-metaadat (B) vagy registry-specifikus (A/D)?**
2. **Hol él a frissítési szerződés?** Szerepeljen-e a `schemas/` a `dependency.yaml` `imported_paths` listájában (és mi a `remote-merge` tényleges alkalmazása)? Ez a sablontulajdonos feladata, a gépi alkalmazás ma UNVERIFIED.
3. **A `validity.until` jelentése** (4. fejezet).

## 5. A lejárt `validity.until`

| Tény | Mérés |
|---|---|
| Értéke | `schemas/index.yaml` `metadata.validity: from 2025-11-12T00:00:00Z, until 2026-11-12T00:00:00Z` (a mai dátum 2026-11-27: **lejárt**) |
| Mit mond a meta-séma a mezőről | "Defines the support lifecycle for this schema version"; `until`: "The date until which this schema version is supported. After this date, it should be considered deprecated." |
| Hol fordul elő | a registryben **csak** a `schemas/index.yaml`-ban; **egyetlen** per-file séma-release sem hordoz `metadata.validity`-t (és ezt a meta-séma "required"-ként várná: a baseline hibák egyike) |
| Ki ellenőrzi? | **senki**: a registry és a base-repo eszközeiben nincs `validity`-t olvasó vagy kényszerítő kód (grep); minden kapu PASS a lejárat után is |
| Összekeverendő, de **más** objektum | a cic-primitives compiler `DeveloperCommitment.validity` mezője (a fejlesztői vállalás időablaka) **kikényszerített** ("not valid today"), és a bundle `validity` mező: nem ugyanaz az állítás |

**Értelmezés (mért alapon, nem döntés):** a mező a **sablon-meta-séma saját támogatási idősávját** állítja (egy lifecycle-állítás), nem kriptográfiai érvényességet, és **ma nincs hozzá ellenőrző mechanizmus**. A lejárat ezért jelenleg hatástalan, és nem is jelez.

**Nem történt és nem is javasolt automatikus dátumhosszabbítás.** Előbb tulajdonosi válasz kell három pontra: (a) **mit állít** a mező (a meta-séma `v0.1.dev` verziójának támogatását, a sablont, vagy az általa leírt SchemaFile-formátumot); (b) **ki állítja** (ki jogosult a támogatási idősáv meghosszabbítására); (c) **mi ellenőrzi** (ha semmi, a mező tájékoztató; ha kell kikényszerítés, az külön, tanácsadó jellegű ellenőrzés a base-repo-ban, nem ebben a munkacsomagban).

## 6. Mi része és mi nem része az aktuális munkacsomagnak

| Tétel | Státusz |
|---|---|
| Az új jelölésekre vonatkozó célzott ellenőrzés (`check_marking_fields`) | **kötelező, kész** |
| A meglévő meta-séma-hibák (667/193 és a hét `network-space` baseline hiba) teljes remediationje | **külön backlog**; a teljes meta-séma-validáció bekapcsolása önálló migrációs feladat |
| A lejárt `validity.until` rendezése | **külön, tulajdonosi tisztázás után**; dátumhosszabbítás nincs |
| A MANIFEST.sha256 elavulása (78 nem listázott fájl) | **külön backlog** |
| A `schemas/index.yaml` tulajdonjoga és a frissítési szerződés | **nyitott**, a 4. fejezet kérdései |


---

## 7. Döntési irány (negyedik kör, 2026-11-27)

**Meta-séma tulajdonjog:** a `behavior_change` és a `security_finding` **általános CIC release-metaadat**; a közös meta-séma a **base-repo** felelősségi körébe tartozik; a V-1–V-7 **registry-specifikus** marad; a jelenlegi lokális patch **átmenetileg megmarad**; **új registry-meta-sémát nem hozunk létre**; a közös szerződés módosítása **külön, szűk munkacsomag** (`base-repo-release-metadata-work-package.md`). A 2. fejezet C és D opciója ezzel elesik, az A (átmenet) és a B (cél) marad.

**`validity.until`:** a mezőt **nem módosítjuk**. Nem hozunk létre utólag új jelentést egy olyan mezőhöz, amelyet jelenleg egyetlen fogyasztó sem értelmez. **Három külön időfogalmat** kell szétválasztani, és nem szabad egyetlen `validity.until` mezőben összevonni:

| Időfogalom | Mit jelent | Hol él (ma) |
|---|---|---|
| **Kriptográfiai érvényesség** | tanúsítvány, aláírói jogosultság | a tanúsítványok `notAfter`-je, az admission A1 (`CERT_EXPIRED_AS_OF`, `UNVERIFIED_TIME`) |
| **Alkalmazhatósági érvényesség** | az artifact jelenleg befogadható-e | a `ReleaseStatus` és a head (A3/A4) |
| **Felülvizsgálati határidő** | mikor kell egy szerződést újraértékelni | **nincs** hozzá mechanizmus; a `validity.until` esetleg ide tartozhatna, de ez nem igazolt |

A `validity.until` tisztázása (mit állít, ki jogosult kiállítani, milyen következménnyel jár a lejárata) **külön backlog**, a base-repo szerződéséhez tartozó tulajdonosi feladat. **Az O-6 admission nem támaszkodik erre a mezőre**: sem a registry policy-ellenőrzés (`policy_change.py`), sem az admission referencia-modell (`admission.py`) nem olvassa a `metadata.validity`-t (grep); az admission időfogalmai a fenti első két sorból valók (tanúsítvány-idő, head-frissesség). Ezért **nem O-6 blokkoló**.

**Scope-határ:** a teljes MANIFEST-remediation (78 nem listázott fájl), a meglévő meta-séma-hibák (667/193 és a hét `network-space` baseline hiba) és a `validity.until` rendezése **külön backlog**. A MANIFEST-nak a mostani patch által módosított fájlokra vonatkozó bejegyzéseinek helyreállítása (2 sor) a megfelelő scope.
