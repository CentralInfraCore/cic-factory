# PoC fejlesztésirányítás — tartós kontextus (2026-12-02)

Pillanatkép, nem élő állapot. A job-állapot kanonikus forrása a `jobs/index.yaml`, a repo-állapoté a GitHub. Minden
állítás a feltüntetett SHA-ra és dátumra vonatkozik; a különböző headeken mért eredmények nem összegezhetők.

## 1. Hol van a PoC-anyag

| Anyag | Hely | Megjegyzés |
|---|---|---|
| PoC integrációs review-csomag | `~/sync/claude_factory/CIC/poc-integration-2026-11-27/` (lokális, **nem git**) | `sha256sum -c MANIFEST.sha256` mind OK (2026-12-02); `MANIFEST.sha256` sha256: `983edd8cf890af2f499ff2d4e5c3e2832b40744283d689fdfbbba281fcaf8372` |
| A 2026-11-30-i review-csomag | `…/review-package-2026-11-30.tar.gz` | sha256: `800a94768e320540fa5848b1139bf1a9d875867af006d3cbc6378ffbf0a2251e` |
| Tulajdonosi irány-döntések | `…/review-package-2026-11-30/owner-decisions-record-2026-11-30.md` | D1–D4, `authored_absent` |
| WP-4 döntési kérdések és acceptance | `docs/wp4/` (ez a repo) | `wp4-owner-decisions.md` a hét kérdés teljes szövege |
| Publikált Baseline 01 | `github.com/CentralInfraCore/cic-demonstrations` `main` `269ef5f` | a tarball sha256 `a45e918d3c635fe986d0a6d1e7ec01799f88c4b3a88fe789915a55b44a2d4b74`; a `baseline-01-2026-11-30` annotált tag a Relay (`2db0cbb`), a modul (`6f59c5e`) és az Engine (`1501043`) repóban él; változatlan |

A csomag **nincs** a repóban: az aláíratlan jelöltek és a teszt-változatok nem release-ek, a `session/` napló utólagos
rekonstrukció, és repóba kerülése előtt tartalmi és adatvédelmi review kell.

## 2. Verziókészlet (PoC acceptance) — 2026-12-02 késő

Minden sor egy mért vagy GitHubról olvasott head; a CI-oszlop csak az adott headre kötött futást jelenti.

| Repo | Ág / PR | Head | CI ugyanazon a headen |
|---|---|---|---|
| cic-primitive-engine | #73 `integration/wp3-acceptance` (#70+#71+#72) | `fd11d8f` (kód: `109d3e2`) | `109d3e2`: gate, docgate, mutation (324/3/0/28) zöld; `fd11d8f` csak doksi |
| CIC_Relay | #240 `wp3-protocol2-gate` | `9365c1c` (`ENGINE_COMMIT` `ba41861`) | zöld a korábbi mérésben |
| CIC_Relay | #241 `chore/engine-pin-wp3-acceptance` | `cdcaf9a` (`ENGINE_COMMIT` `109d3e2`) | **nincs**; lokálisan a kapu PASS |
| CIC_Relay | `integration/o1` (#236) | `44ec7c6` | változatlan |
| cic-primitive-forms | #175 `feature/wp4a-elemid-vectors` | `897d2f1` | mind zöld (p1, p1-proof, docgate, corpus, proof-plan) |
| cic-primitive-forms | #176 `feature/wp4b-numeric-profile` | `6500f77` (aláírt merge a #175-tel) | **nincs**; lokálisan Go zöld, Rust 272/0 |
| cic-primitive-forms | #178 `feature/adr0007-path-of-phase` | `2647bc4` | docgate, corpus, proof-plan zöld; p1/p1-proof futott a mérés idején |
| cic-primitive-forms | #179 `docs/finding-noncharacter-parse-parity` | lásd PR | csak doksi |
| cic-primitive-forms | #180 `feature/wp4cd-materialize-keyed` | `94be0b5` | futásban a rögzítés idején; a pontos fej CI-eredménye a PR-ban és a lenti jegyzetben |
| cic-factory | #100 / #101 / #102 | `8ad9a0d`+ / MERGELVE `2e601dd` (fej `4ffedb8`) / A2-B2 `config_dir` javítás | #101 gate zöld; #102 nyitva |
| cic-primitives (bemenet) | pin | `73ae4692f0680a31` | – |
| cic-schema-registry (bemenet) | pin | `6db77d4dca4ce3af` | – |

Forms vektorpinek: `elemid-vectors.pin` = Engine `ba41861`, `numeric-profile-vectors.pin` = `6d4f178`; a két vendorolt fájl sha256-ja azonos az Engine `109d3e2` fájljaival (mérve), tehát a pin-mozgatás tartalmilag nem változtat; a production `engine-pin.txt` (`a6a0680`) érintetlen (HOLD).

## 3. Tulajdonosi döntések 2026-12-02

Lásd `docs/wp4/wp4-owner-decisions.md` (#1 `authored_absent`: `wp4-authored-absent-decision.md`; #2b, #4, #7 lezárva) és a `docs/poc-merge-review-factory-101.md`. Továbbá: Engine egységes integrációs acceptance ág; Forms #175 javítás; A2/B2 a Factory `run-job.sh`-val (a #101 merge a tulajdonosé); a Go–Rust `Parse`-eltérés külön finding (Forms #179); a Factory-core migráció, a #38 és a régi Relay PR-ok backlog.

## 4. Munkacsomagok

| Csomag | Állapot |
|---|---|
| Engine egységes acceptance-head | kész, CI-mért; az equivalent-ellenőrzés dokumentálva (egy mutáns elérhetetlen védőfeltétel, nem szigorúan ekvivalens) |
| Forms #175 CI-hibák | javítva, CI zöld |
| ADR 0007 (#178) | PR nyitva |
| WP-4 C, D | 1b objektum-alak, háromszintű teljesség, kulcsolt receipt (Go+Rust, bájtazonos) a #180-ban; L2 acceptance: `l2-engine` kapu a #180-ban |
| WP-4 E (capability admission) | HOLD (WP-1) |
| A2, B2 | #101 mergelve; első `run-job.sh` indítás tiszta klónban megállt (`agent.config_dir` `~` nem bővül); javítás: cic-factory #102, A2/B2 a merge után |
| Relay Engine-pin (#241) | PR nyitva, CI-ra vár |

## 5. HOLD (kifejezett engedélyig)

Merge, éles aláírás, countersign, release, production-pin migráció, valódi OCI, production aktiválás, a Baseline 01
módosítása. A commitok Vault-aláírásúak (`commit-msg` hook); a hook hiányzó tokennél fail-closed, ezt nem kerüljük meg.
