# A2 gap analysis — összefoglaló

**Részletes jelentés:** [`report.md`](report.md) · **Bizonyítékok:** [`evidence/`](evidence/) (22 napló)

## Eredmény egy bekezdésben

A `pkg/releaseadmission` és a `pkg/trustbundle` a Relay `integration/o1` fején
(`44ec7c6`) **megvan és zöld**; a gap-analysis minden sora újramérve, **eltérés
nincs**. A négy korábbi AC (A1 jogosultság, A3 határértékek, többhiba, bootstrap)
mind a 31 követelmény-eleme **fedett** a meglévő tesztekkel. A mutációs mérés
**0 túlélőt** adott mindkét csomagban (efficacy 100%). A csomagoknak **egyetlen**
valódi lefedettségi hiánya volt (`Refusal.Error()`), ehhez teszt készült, bevetett
hibával igazolva. A `pkg/releaseadmission` státusza **`scaffold`**: nincs
production-hívója, és a híd bekötése a rekord/head **wire formátum** hiánya miatt
**BLOCKED**.

## Rögzített identitás

| Mi | Érték |
|---|---|
| base_commit | `44ec7c607488728d12a0d86150a63427d83555b9` (a távoli `integration/o1` fejével egyezik) |
| commit | `7a90e9221ff3041b6819299780c13ca6c3ee026a` (Vault-aláírt) |
| draft PR | <https://github.com/CentralInfraCore/CIC_Relay/pull/243> (base `integration/o1`, `isDraft: true`) |
| eszközlánc | `golang:1.26.11` (`sha256:957952ae74dc…`), gremlins v0.6.0, deadcode v0.44.0 |

## Mért számok

| Mérés | Eredmény |
|---|---|
| vektorok | 21 ReleaseStatus + **37** admission + **9** rotation, mind PASS; sha256 egyezik a `testdata/README.md`-vel |
| tesztesetek a két csomagban | 149 RUN / 149 PASS / 0 FAIL / 0 SKIP |
| mutáció, `pkg/releaseadmission` | killed 136 → **137**, lived **0**, timed out 0, not covered 2 → **1**, not viable 0; efficacy 100.00, coverage 98.55 → **99.28** (nevező 138) |
| mutáció, `pkg/trustbundle` | killed 46, lived **0**, timed out 0, not covered 1, not viable 0; efficacy 100.00, coverage 97.87 (nevező 47) |
| lefedettség | 96.6% / 95.9% (a `verify.yml` küszöbe 80) |
| reachability | `grep`: **0** production-importáló; `deadcode`: **37** elérhetetlen szimbólum (köztük `Admit`, `AcceptRotation`) |

## Az egyetlen talált hiány

`gremlins` `NOT COVERED` a `strictyaml.go:32`-n (`Refusal.Error`). Bevetett hibával
igazolva: a `"CICYAMLv1: "` prefix elhagyása után a **csomag zöld maradt**. Új teszt:
`TestARefusalRendersTheProfileAndItsCategory` (a production `ContentDigest` belépési
pontot hajtja meg); 3 bevetett hiba mind a megnevezett okból bukik; a mutáns
`NOT COVERED` → **`KILLED`**. **Production kód nem változott.**

A másik két `NOT COVERED` mutáns (`Skew`, `MaxClockSkew` — `const` deklarációk)
**equivalent / attribúciós műtermék**: bevetett hibával a meglévő tesztek
elbuktatják őket. Teszt nem kellett.

## Acceptance

| # | Verdikt |
|---|---|
| AC-A2-G1 | **PASS** — 14 sor újramérve, eltérés nincs; a gap-analysis 2 UNVERIFIED pontja lezárva ill. nevesítve |
| AC-A2-G2 | **PASS** — 21 + 37 + 9 differenciálisan; mind az 5 sha256 egyezik |
| AC-A2-G3 | **PASS** — AC-A2-03..06, 31 követelmény-elem `file:line`-nal; **fedetlen sor nincs** |
| AC-A2-G4 | **PASS** — csomagonkénti bontás; `lived = 0`; a 3 `NOT COVERED` osztályozva; a gap-hez teszt bevetett hibával mérve |
| AC-A2-G5 | **PASS** — `scaffold` kimondva, `grep` + `deadcode` + pozitív kontroll; a híd helye `cmd/relay/module_admission.go:394` (NEM bekötve) |
| AC-A2-G6 | **FAIL (indokolt, jelentett)** — SHA-kötés és draft-PR base PASS; 14 success, 1 skipped, **1 failure**: a `rust`/`cargo-deny` *yanked crate* kapuja a bázis **változatlan** `Cargo.lock`-ján (`pin-project-lite 0.2.17`). Az ág **0** Rust bemenetet érint; a bázis 2026-11-30-i futása zöld volt. Minden Go-oldali kapu zöld. |
| AC-A2-G7 | **PASS** — O1–O9 nyitott szerződési pont, D-A..D-D nevesített eltérés, U1–U6 nem mért / blokkoló |

## Amit a tulajdonosnak el kell döntenie (nem döntöttem helyette)

1. **D-A:** a szerződés `ARTIFACT_HASH_MISMATCH` kódja (`build_hash` a `release:` előtti bájtokra) **sehol nincs megvalósítva**. Vagy a szerződés mondja ki, hogy ez a release-idejű kapuk dolga, vagy a csomag **új bemeneti mezőt** kap. Új mezőt nem vezettem be.
2. **D-B:** a Go csomag **valódi** kriptográfiát végez, a szerződés 9.4 szerint ez „nincs fedve”. A szerződést frissíteni kell, különben szétcsúszik a kódtól.
3. **D-C:** a szerződés 9.3 mérési sora (33 + 7, „73 teszt”) elavult: 37 + 9 (+21) és 149 teszteset.
4. **D-D:** a **CICYAMLv1** strict YAML profil a mai tartalmi identitás alapja, de a szerződés nem ismeri. Ki kell mondani, hogy ez a normatív kanonizálás-e.
5. **O8 (blokkoló):** a rekord/head **wire formátuma** nélkül a híd nem bekötható — a Relayben nincs production-forrása a `ReleaseStatus` rekordoknak és a head-nek.
6. **U6 (blokkoló, külön job):** a `rust` CI-kapu a bázison `pin-project-lite 0.2.17` yanked állapota miatt bukik.

## Mérési integritási megjegyzés

A `kb_watch.py --source /tmp/.../factory-run` KB-watcher a klónban **321 companion
`.yaml` sidecart átírt** mérés közben. Mérve, hogy `.go`/`.json` driftet **nem**
okozott (0 fájl), és friss klónnal igazolva, hogy a drift a watcheré. A commitba
csak a két szándékolt fájl került. Napló: `evidence/09-worktree-watcher-drift.txt`.
