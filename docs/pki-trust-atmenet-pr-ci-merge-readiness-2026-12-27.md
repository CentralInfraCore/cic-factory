# A három draft PR tényleges CI-eredménye és merge-readiness jelentés (2026-12-27)

**Állapot:** három **draft** PR nyitva, a tényleges GitHub Actions lefutott. **Nem történt:** merge, ruleset-módosítás, éles hook-telepítés, TSA-küldés. A három ág publikálása és a PR-nyitás a tulajdonos GO-jára történt.

## 1. PR-ok és az exact HEAD-hez tartozó ellenőrzések (valódi Actions)

| PR | Exact head | Ellenőrzések (mind az exact head-re, `pull_request` esemény) | GitHub állapot |
|---|---|---|---|
| `research-core#22` | `2a4d77f5aee1ba4cb72b2ef73ab0ef547de6d819` | `integrity` **pass** (111 teszt OK; 18+2 mutáns); `signature-integrity-v4` **pass** (31 teszt, 12 mutáns KILLED, `PASS: 1 introduced commit(s)`) | draft, MERGEABLE, CLEAN |
| `.github#8` | `8448eee2f6d474db295c4705135f6fa5ca9c70f5` | `governance` **pass**; `signature-integrity-v4 / signature-integrity-v4` **pass** (31 teszt, 12 mutáns KILLED, `PASS: 2 introduced commit(s)`: A és B) | draft, MERGEABLE, CLEAN |
| `merkle-ci#26` | `94c7fcb8de481df17477d893001ff2fd4a6661b7` | `integrity` **pass** (1 p 15 mp); `signature-integrity-v4 / signature-integrity-v4` **pass** (31 teszt, 12 mutáns KILLED, `PASS: 4 introduced commit(s)`) | draft, MERGEABLE, CLEAN |

A `signature-integrity-v4` **a ruleset által nem kötelezővé tett** kapu; mindháromnál lefutott és zöld. Az emulált eredmény (31 teszt, 12 mutáns, 1/2/4 commit PASS) a valódi futással **egyezik**.

## 2. A ténylegesen végrehajtott verifier- és workflow-pinek (a futásnaplókból)

| PR | Végrehajtott workflow-fájl (naplóból) | Verifier (checkout) | `--trust-dir` |
|---|---|---|---|
| `research-core#22` | a PR saját workflow-ja | a PR-fej (`HEAD is now at 2a4d77f`) | alapértelmezett `trust/` (a PR-fejből) |
| `.github#8` | `…/signature-integrity-v4.yml@37609dc3d685fc0551ff1068335d9c9d65dffc4a` (`Uses:` sor) | `repository: CentralInfraResearch/research-core`, `ref: 2a4d77f5aee1ba4cb72b2ef73ab0ef547de6d819` | `trusted-core/trust` |
| `merkle-ci#26` | `…/signature-integrity-v4.yml@37609dc3d685fc0551ff1068335d9c9d65dffc4a` (`Uses:` sor) | `research-core` `ref: 2a4d77f5…` | `trusted-core/trust` |

A régi pinek (`837a113…`, `0ee8a6de…`) a futásokban **nem szerepelnek**. A `.github#8` alanya a PR-fej `8448eee…`, a merkle-ci#26-é `94c7fcb…` (`ref:` a naplóban).

## 3. A gitleaks-találat dokumentálva

A pusholt commitokra (1, 2 és 4) a gitleaks `v8.30.0`, a Relay-nél használt alapszabályokkal, **0 találat**. A `.github` teljes történetében 1 régi találat van: `generic-api-key`, `fixture/live-result.json` 3. sor, commit `e370d11a55e3166860ccdf81276e4fcf87ab3556` (már az `origin/main`-en), a mező `api_sha256` (egy SHA-256 digest): **hamis pozitív**, a PR-ok nem érintik. A szabályokat nem módosítottam, allowlistet nem adtam hozzá. Pozitív kontroll: egy elültetett kulcsot a szkenner kimutatott.

## 4. Merge-readiness repónként

Technikai állapot: **mindhárom zöld, de egyik sem merge-ready**, amíg a kötelező kézi feltételek nem teljesülnek (lásd `backlog-repo-ruleset-es-elfogadasi-feltetelek-2026-12-27.md`; a GitHub ezeket nem kényszeríti ki):

| Feltétel | research-core#22 | .github#8 | merkle-ci#26 |
|---|---|---|---|
| `signature-integrity-v4` zöld az exact head-re (valódi Actions) | **teljesült** | **teljesült** | **teljesült** |
| független emberi review | **nyitott** | **nyitott** | **nyitott** |
| `main` nem mozdult az alap óta | ellenőrizendő a merge előtt | ellenőrizendő | ellenőrizendő |
| csak merge-commit, az ág megmarad | előírva | előírva | előírva |
| előfeltétel-PR beolvadt | – (első) | `research-core#22` | `research-core#22`, `.github#8` |

Javasolt sorrend a merge-nél: `research-core#22` → `.github#8` → `merkle-ci#26`. Ha a `main` bármelyik repóban mozdul, a GitHub által készített merge-commit nem lesz tartalom nélküli, és a v4-aláírás nélküli merge-commit a `push` eseményen elbukna; ilyenkor a pineket újra kell számolni. A merge és az aktiválás **HOLD**.

## 5. Nyitott pont a bizalmi átmenetnél
A `research-core#22` CI-je önbizonyítás (a verifier és a bundle a PR-ból jön); a `.github#8` a saját ellenőrzésének pinjét módosítja. Mindkettő a két review (a research-core kód és a bundle digestek a CA-könyvtárral egyeztetve) emberi ellenőrzésére épül.
