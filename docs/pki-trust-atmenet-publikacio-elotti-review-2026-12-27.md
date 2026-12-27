# A három feature ág publikáció előtti, célzott review-ja (2026-12-27)

**Hatókör:** a `research-core`, a `.github` és a `merkle-ci` helyi `feature/trust-bundle-2027` ága, a Stamper első GO-jának végrehajthatósága. **Nem történt:** push, PR, merge, éles hook-telepítés, külső kérés. Az emulált eredmények **nem tényleges GitHub Actions eredmények**; ahol ez számít, jelölöm.

## 1. Pin- és provenance-lánc (exact commitok)

| Elem | Érték | Ellenőrzés |
|---|---|---|
| research-core alap = `origin/main` | `8c1ebc169e5e1158a8c5802705955c194d8de154` | `git fetch` után változatlan |
| research-core R1 | `2a4d77f5aee1ba4cb72b2ef73ab0ef547de6d819` | 1 commit az alap fölött |
| `.github` alap = `origin/main` | `18e9b0dc3d6f84fed80dcd04d6426845160673a3` | változatlan |
| `.github` A / B | `37609dc3d685fc0551ff1068335d9c9d65dffc4a` / `8448eee2f6d474db295c4705135f6fa5ca9c70f5` | A: `ref:` R1, `--trust-dir trusted-core/trust`; B: `-self.yml` pin A |
| merkle-ci alap = `origin/main` | `5eb0a283c24df72f3d2c98053cb64083585ec464` | változatlan |
| merkle-ci feje | `94c7fcb8de481df17477d893001ff2fd4a6661b7` | 4 commit; a workflow-pin az A-ra mutat |
| régi pin-ek (kontroll) | research-core `837a113…`, `.github` `0ee8a6de…` | mindkettő megvan a GitHubon |

Lánc: **merkle-ci `94c7fcb` → `.github` A → research-core R1.** A pin-ek commit-SHA-k, tehát tartalomhoz kötöttek. Az R1 a `837a113`-hoz képest csak ezeket érinti a verifier-bemenetekből: `verify_range.py`, `pre_push.py`, `mutations.py`, `tests/test_signing_v4.py`, `trust/cic-2027/*`; az `activation-baselines.json`, `repository.json` és `trust/cic-2026` **bájtra azonos**. A három repóban a `trust/cic-2027/{root.pem,developer-ca.pem,trust.json}` bájtra azonos.

**Trust bundle független forrásból:** a `root.pem` SHA-256 `d4549b53f1373ae8852b041e3f04f08f43e4d854f162f02fd472b9ac00b5dada` és a `developer-ca.pem` `4d42304971d75e6f20591eec5a9ed0c2d6fb8afbd76c6d38cfde5bb2a826a630` megegyezik a CA-könyvtár (`EEC/chain/2027/*.short.pem`) fájljaival; a Developer CA a gyökér alatt `openssl verify`-jal **OK**; mindkettő CA:TRUE (gyökér pathlen 3, Developer CA pathlen 0), nincs bennük privát anyag.

## 2. Melyik revízióból jön a ténylegesen végrehajtott verifier és trust bundle

| PR | A végrehajtott workflow-fájl | Verifier (kód + tesztek + mutánsok) | Trust bundle | Alany |
|---|---|---|---|---|
| research-core (head R1) | a PR saját `research-core-integrity.yml`-je | **a PR-fej saját** `tools/signing-v4` (checkout `head.sha`, `--repo .`) | **a PR-fej saját** `trust/` | R1 |
| `.github` (head B) | B `-self.yml` → **A** `signature-integrity-v4.yml` | **research-core R1** (külső pin, `trusted-core`) | **R1 `trust/`** | `.github` PR-fej (A, B) |
| merkle-ci (head `94c7fcb`) | a PR `research-integrity.yml`-je → **A** a `.github`-ból | **research-core R1** | **R1 `trust/`** | merkle-ci PR-fej |

- A merkle-ci `integrity` job-ja külön, változatlanul a `fe0ea0da…` research-core pillanatképet használja; ehhez nem nyúltam. A merkle-ci saját `tools/signing-v4` és `trust/cic-2027` másolata csak a **helyi pre-push**-ban él, a CI nem használja.
- **Mért tény:** a research-core PR-ban a verifier és a trust bundle **ugyanabból a PR-ból** jön, vagyis a CI-zöld ott önbizonyítás. A független kontroll: emberi review és a fenti, a CA-könyvtárral egyeztetett digestek. Ez a meglévő modell is (a régi pin sem védett a saját PR ellen), csak most látszik.
- A `.github` PR-ben a verifier **kívülről** (R1) jön, de a pin maga a PR-ban van: a PR a saját ellenőrzésének pinjét módosítja. Az R1 viszont a research-core külön PR-jában átnézett kód, tehát ez a lépés **két külön review-n** alapul, nem egy önellenőrzésen.

## 3. Körkörös függőség a bootstrapban

A függőségi gráf **körmentes:** research-core CI → (semmi külső); `.github` CI → research-core R1; merkle-ci CI → `.github` A → research-core R1. A research-core CI **nem** hívja a `.github` workflow-t, így nincs kör. A valódi kötöttségek:

1. **Elérhetőség:** a `.github` CI csak akkor tud checkoutolni, ha R1 már a GitHubon van; a merkle-ci CI csak akkor, ha A van. Push-sorrend: research-core → `.github` → merkle-ci.
2. **Megőrzés:** a pin-ek csak akkor maradnak feloldhatók, ha a SHA elérhető marad. Squash vagy rebase merge új SHA-t ad, az ágtörlés elérhetetlenné teheti őket. **Csak merge-commit**; a GitHub által készített merge-commit akkor tartalom nélküli (a fa megegyezik az egyik szülővel), ha a `main` közben nem mozdult. Ha mozdul, a merge-commit v4-aláírás nélkül bukna a `push` eseményen.
3. **Önbizonyítás:** az 2. pontban leírt research-core PR.
4. **Hatás:** a három PR nem ugyanabban a pillanatban lesz zöld, hanem ebben a sorrendben.

## 4. A módosított workflow nem gyengít kaput vagy elfogadási feltételt

- A `.github` workflow-diff **három sor:** `ref:` (R1), `--trust-dir` (a teljes `trust/`), a `-self.yml` pinje; a merkle-ci diff **egy sor** (pin). Lépések, jogosultságok, időkorlát, concurrency, repository-azonosság-ellenőrzés, a `before=0` → aktiválási baseline logika **változatlan**.
- A verifier-diff (`837a113` → R1) kizárólag: a bundle-halmaz olvasása, a bundle kiválasztása a signer SPKI szerint (pontosan egy), a `verify_one` ennek megfelelő átvezetése és két alapértelmezett útvonal. A lejárat-, lánc-, provenance- és v4-ellenőrzés **nem módosult**. Új elfogadási út: csak a `cic-2027` bundle által engedélyezett SPKI-ra, a saját gyökerével.
- **Meglévő, nem általam okozott hiányosságok (jelzem, nem javítom):** (a) a három repó `cir-main-v1` ruleset-je a `main`-re PR-t és (research-core, merkle-ci) a `integrity` státuszt írja elő, 0 jóváhagyással; a **`signature-integrity-v4` check nem szerepel a kötelezők között**, és a `.github`-nak nincs kötelező ellenőrzése. A GitHub tehát nem kényszeríti ki az aláírás-ellenőrzés zöld voltát vagy az emberi review-t; ezt a merge előtt a tulajdonosnak kell végignéznie. (b) Az 1. pontban leírt bootstrap emberi review-ra épül.
- **Az emulált CI nem Actions-eredmény:** ez 15 lépésről-lépésre eset és 15 pre-push eset (előző doksi); az Actions-specifikus részeket (a `uses:` SHA-feloldása, a `checkout` SHA-ref, a `workflow_call` jogosultság) csak az első valódi futás igazolja.

## 5. A publikálandó történet integritása és titokellenőrzése

| Repó | Commitok | Titokminta a hozzáadott sorokban | `git fsck` | AI/Co-Authored-By sor, helyi útvonal |
|---|---|---|---|---|
| research-core | 1 | 0 | tiszta | 0 / 0 |
| `.github` | 2 | 0 | tiszta | 0 / 0 |
| merkle-ci | 4 | 0 | tiszta | 0 / 0 |

Mintakészlet: privát kulcs-fejlécek, `hvs.`, `ghp_`, `github_pat_`, AWS, Slack, jelszó/token értékadás. Nincs `gitleaks`/`trufflehog` a gépen, ezért ez minta-ellenőrzés, nem teljes kereső. A PEM-ek nyilvános tanúsítványok (`PRIVATE` találat 0). A commitok mind v4-aláírtak, és a három repóban a teljes pre-push és CI-emuláció átment (előző doksi). A pusholandó objektumhalmaz = az alap fölötti commitok, a meglévő `origin/main` változatlan.

## 6. GO/NO-GO javaslat, exact HEAD-hez kötve

| Repó | HEAD | Javaslat | Feltétel / megjegyzés |
|---|---|---|---|
| research-core | `2a4d77f5aee1ba4cb72b2ef73ab0ef547de6d819` | **GO a feature ág pusholására** | első; a push a helyi pre-push-on megy át |
| `.github` | `8448eee2f6d474db295c4705135f6fa5ca9c70f5` | **GO a feature ág pusholására** | a research-core ág után; előtte R1 elérhető legyen |
| merkle-ci | `94c7fcb8de481df17477d893001ff2fd4a6661b7` | **GO a feature ág pusholására** | a `.github` ág után |
| bármelyik PR merge-e | – | **NO-GO most** | tényleges Actions-futás és független review után; csak merge-commit; ágat nem törlök |

Ha a `main` bármelyik repóban mozdul, a HEAD-ek érvénytelenek (a base-ek és a pinek újra számolandók). A **push határideje 2026-12-31 13:22:39 UTC** (utána a helyi hook új refet fail-closed elutasít). Javasolt időpont: 2026-12-29.

## 7. A Stamper első GO-jának végrehajthatósága a változatlan, pinelt csomagon

- **A tényleges feltétel nem HEAD-egyezés.** A kézi eljárás szerint a `package_commit` létezzen, **őse legyen a HEAD-nek**, a csomag (`docs/pki-time-evidence`, `docs/commit-idobelyegzes-*`) a GO-commit óta **ne változzon** és a csomag-útvonalak **tiszták** legyenek. Ez nem lazult.
- **Mért (a hálózati rész nélkül, szintetikus GO-rekorddal, a Stamper-oldalak letöltése és a küldés NEM futott):** a helyi kapuk **átmennek** az élő workdir `d7563ee` HEAD-jén és egy `a1ca698`-ra rögzített külön worktree-ben; a negatív kontrollok **megállnak**: `approved: false`, a `package_commit` nem őse, a csomag a GO-commit előtti állapotból változott, szennyezett csomag. A csomag `a1ca698` óta bájtra azonos (`git diff` üres; a manifest `3d3ee027…6e0a`, a kérés `46c72d4d…f6ebf` változatlan).
- A pinelt worktree-hez az eljárás `WD=` sorát kell átírni; ezt csak tartaléknak tekintem, mert az eljárás szövegét módosítja (az ellenőrzések nem változnak). Alapértelmezett a jelenlegi élő workdir.
- **Fail-closed kockázatok:** (1) bármely későbbi, a csomag útvonalait érintő commit; (2) a `main` rebase-e (a `main` 12-vel előrébb és 223-mal hátrébb van az `origin/main`-től): a rebase az `a1ca698` ősiséget megszünteti, ezért **merge-et használj, ne rebase-t**, vagy a pinelt worktree-t; (3) a hálózati rész (Stamper-oldalak pinjei) csak a küldés pillanatában derül ki.
- Az új anyag (498-as jelölt, átmenet) a csomag útvonalain kívül van: a csomag nem sérül.

## 8. Következő döntés a tulajdonosnál

A három ág publikálására külön GO. Merge, kapuk megkerülése, éles hook-telepítés HOLD.
