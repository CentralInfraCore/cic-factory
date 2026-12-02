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

## 2. Pinek és állapot (2026-12-02, GitHub GET)

| Repo | Ág / PR | Head | Megjegyzés |
|---|---|---|---|
| cic-primitive-engine | #70 `feature/wp3b-paths` | `ba41861884c3ef8e` | a PoC Engine-pin; mergeletlen; a lánc `main` ← #67 ← #69 ← #70 ← {#71, #72} |
| cic-primitive-engine | #71 / #72 | `205ee0a` / `c9a30c5` | testvér-ágak; egységes acceptance-head: lásd 4. |
| CIC_Relay | `integration/o1` (#236) | `44ec7c607488728d` | Protocol 2 kapu: #240 `9365c1c`, `ENGINE_COMMIT` = `ba41861` |
| cic-primitive-forms | #175 / #176 | `0471c1e` / `9d708e7` | `main` `c183e76`; a #175 CI a diagnózis idején piros (`proof/fuzz`, `proof-compare`) |
| cic-schema-registry | `main` | `3d493d591b86` | #167 (draft): O-6 policy-check, aláíratlan |
| cic-factory | `main` | `e805831` | |

## 3. Tulajdonosi döntések 2026-12-02

Lásd `docs/wp4/wp4-owner-decisions.md` utolsó blokkját (#2b, #4, #7, ADR 0007, #1 nyitott). Továbbá: Engine egységes
integrációs acceptance ág; Forms #175 hibáinak feltárása és javítása; A2 = Go admission csomag a Relayben; B2 =
parancssori Engine-hívás; a Factory-core migráció, a #38 és a régi Relay PR-ok backlog.

## 4. Munkacsomagok és függőségek

| Csomag | Függ | Állapot |
|---|---|---|
| Engine egységes acceptance-head (#70 + #71 + #72) | – | indítva |
| Forms #175 CI-hibák | – | indítva |
| A2 `pkg/releaseadmission` (Relay, `integration/o1` bázison) | – | jobspec |
| B2 parancssori Engine-hívás (Relay) | – | jobspec |
| `authored_absent` döntési előterjesztés | – | indítva |
| ADR 0007 külön PR | a #175 javítása | tervezett |
| WP-4 C, D (kulcsolt lista, `expected_keys`) | #1 döntés | HOLD |
| WP-4 E (capability admission) | WP-1 | HOLD |

## 5. HOLD (kifejezett engedélyig)

Merge, éles aláírás, countersign, release, production-pin migráció, valódi OCI, production aktiválás, a Baseline 01
módosítása. A commitok Vault-aláírásúak (`commit-msg` hook); a hook hiányzó tokennél fail-closed, ezt nem kerüljük meg.
