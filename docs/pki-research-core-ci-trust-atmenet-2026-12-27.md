# research-core és központi CI: kétbundle bizalmi átmenet: előkészítés, mérések, publikációs sorrend + a 498 helyi commit jelöltje (2026-12-27)

**Állapot:** minden **helyi, feature ágon, v4-aláírt (2027-es kulcs) commitban**, **push, PR, merge és éles hook-telepítés nélkül**. Nem küldtem semmit külső TSA-nak. A Stamper első manifestje és kérése bájtra változatlan.

## 1. Mi készült (három helyi feature ág, pontos pinekkel)

| Repó (helyi klón, `~/sync/git.partners/CentralInfraResearch/…`) | Ág | Commitok |
|---|---|---|
| `research-core-2027` (alap `origin/main` `8c1ebc169e5e1158a8c5802705955c194d8de154`) | `feature/trust-bundle-2027` | **R1 = `2a4d77f5aee1ba4cb72b2ef73ab0ef547de6d819`** |
| `dotgithub-2027` (alap `18e9b0dc3d6f84fed80dcd04d6426845160673a3`) | `feature/trust-bundle-2027` | **A = `37609dc3d685fc0551ff1068335d9c9d65dffc4a`** (reusable workflow: research-core pin R1, `--trust-dir trusted-core/trust`, verifier-másolat, `trust/cic-2027`, doksi), **B = `8448eee2f6d474db295c4705135f6fa5ca9c70f5`** (az önellenőrzés az A-ra mutat) |
| `merkle-ci-2027` (alap `5eb0a283c24df72f3d2c98053cb64083585ec464`) | `feature/trust-bundle-2027` | `0580bf7b…`, `90bdc815…` (az előző szakaszból), `0f8e5e70793496500e7f42a8c72662420d0190d4` (harness-szinkron R1-gyel), `94c7fcb8de481df17477d893001ff2fd4a6661b7` (reusable workflow pin → A) |

A pinek egymásra épülnek (R1 → A → merkle-ci `94c7fcb…`), ezért **csak merge-commit** őrzi meg őket: squash vagy rebase megváltoztatja a SHA-kat, és a pineket újra kell számolni.
A merkle-ci workflow-pin commitja külön, hogy a közös verifier publikálása után alkalmazható (vagy elhagyható) legyen; a `.github`-pin frissítése a kért feladat része.

## 2. A kétbundle-mechanizmus a research-core tényleges verifierében (R1)

`tools/signing-v4/verify_range.py`: `trust/` alatt egy könyvtár = egy bundle; egy commit aláírójának SPKI-ja **pontosan egy** bundle-ben szerepelhet; az a bundle **saját** gyökerével/intermediate-jével hitelesít. Nulla vagy több egyezés, nem-bundle bejegyzés, digest-eltérés, lejárt/még nem érvényes lánc, nem v4 manifest → elutasítás. `trust/cic-2026` bájtra változatlan; egy-bundle `--trust-dir` hívás tovább működik; a kiválasztás a no-content merge és a v4 manifest ellenőrzés **után** történik.

**A research-core saját teljes kapui R1-en (változatlan küszöbökkel):**

| Kapu | Eredmény |
|---|---|
| `tools/run_tests.py` | 111 teszt OK (main-en 102) |
| `tools/mutations.py` (18 mutáns) | 18 KILLED, 0 SURVIVED |
| `tools/evidence_archive_mutations.py` | 2 KILLED, 0 SURVIVED |
| `tests/test_signing_v4.py` | 31 teszt OK (22 → 31) |
| `tools/signing-v4/mutations.py` | baseline + M01–M12 mind KILLED (M01–M07 változatlan szöveggel, M02 átcélozva; M08–M12 új) |
| MCP szerver import-ellenőrzés | OK |

## 3. M02: az eredeti biztonsági invariáns nem gyengült (mért)

Az eredeti M02 (a `verify_signer` kihagyása) az új kódban azért élte volna túl az eredeti tesztet, mert a bundle-kiválasztás **is** elutasítja a nem engedélyezett kulcsot (két független réteg); és az eredeti teszt kulcsa **másik gyökér alatt** áll, tehát a láncellenőrzés önmagában is elutasítja: a teszt tehát nem a kulcs-engedélyezést izolálta. Ezt nem hagytam így:

- Új teszt: `test_unauthorized_leaf_under_the_trusted_chain_is_rejected`: **ugyanazon intermediate alatt kiállított, azonos subjectű, de más kulcsú levél**: érvényes lánc, egyező subject, csak a kulcs-engedélyezés tudja elutasítani.
- Új mutáns **M12**: a kulcs-engedélyezést **mindkét** rétegből együtt eltávolítja; ezt a fenti teszt öli.
- Bizonyítás (`pki-trust-transition/m02-invariant-proof-2026-12-27.txt`): a **régi** kódon az eredeti M02-t az eredeti teszt **és** az új teszt (a régi kódra portolva) is öli; az **új** kódon az egyrétegű mutánsok (select nélkül / `verify_signer` nélkül) élnek, mert a másik réteg tart (mélységi védelem), a **kétrétegű** mutáns pedig **KILLED** az új teszttel. Az invariáns tehát legalább annyira védett, mint előtte, és a védelem két független rétegre oszlik.
- Az M02 maga a `verify_signer` további ellenőrzéseire (subject-egyezés, lánc) célzott tesztet kapott (`..._other_subject_...`), így semmi nem maradt megölés nélkül.

## 4. A teljes lánc izolált mérése az új, pontos pinekkel

Két mérés (`pki-trust-transition/ci-chain-measurement/`), szkriptek mellékelve; nincs hálózat, a gép órája érintetlen (az idő-eltolás csak egy `openssl verify`-ra `-attime`-ot toldó burkoló).

**CI-lánc, lépésről lépésre emulálva** (a reusable workflow lépései: a subject kicsekkolása, a trusted-core tesztjei és mutációs kapuja, repository-azonosság ellenőrzés, `verify_range --trust-dir`): **15 eset, 0 eltérés.**

- **A régi lánc** (`0ee8a6de` → research-core `837a113`, `trust/cic-2026`): a saját kapui zöldek (22 teszt, 7 mutáns), de mindhárom prepárált PR (2027-es aláírás) **elbukik** (`unauthorized signer key: 3f02…`). Ez a kontroll, nem a javasolt út.
- **Az új lánc** (A → R1, `trusted-core/trust`): 31 teszt, 12 mutáns (0 túlélő); a research-core, a `.github` és a merkle-ci PR mind **zöld**.
- Kontrollok az új láncon: valódi 2026-os történet (26 commit) most **elfogad**, a 2026-os lejárat után **elutasít**; a 2027-es PR a 2026-os lejárat után **elfogad**, a saját lejárata (2028-01-02) után és az érvényesség kezdete előtt (2026-12-01) **elutasít**.

**Teljes helyi pre-push** (valódi telepített hook, helyi csupasz távoli repó, mindhárom repó, régi és új kód): **15 eset, 0 eltérés.**

- Meglévő ág fast-forward frissítése: **elfogad** most és a 2026-os lejárat után is; új ág (az aktiválási baseline óta minden commit): **elfogad** most, **elutasít** a lejárat után. A régi hook-kód ugyanazt a 2027-es commitot **elutasítja** mindhárom repóban.

## 5. Publikációs sorrend: kapu-kikapcsolás nélkül, és hol van a valódi korlát

**A mért akadály:** az új 2027-es aláírású commit csak olyan CI-n megy át, amelynek verifiere már tudja a `cic-2027` bundle-t; a `.github` reusable workflow pinjét viszont maga a `.github` PR módosítja, és a PR **saját** workflow-fájlja fut. A jelenlegi aláíró (18200 Vault, `cic-my-sign-key`) a 2027-es kulccsal ír alá (a commitok `vault:v1:`, a token nem olvas kulcs-metaadatot, így a régi kulcsverzió meglétét nem tudtam megállapítani; a régi kulcs betöltése tulajdonosi kulckezelés, nem tettem), tehát 2026-os aláírású bootstrap-commit nem készíthető, és a 2026-os lánc a lejárata (2026-12-31 13:22:39 UTC) után a CI-n sem fogadna el semmit. Ezért a sorrend **önbootstrapoló PR-ekre** épül: minden lépés **teljes kapukészlettel** fut, **bővebb elfogadású** (2026 + 2027), semmit nem kikapcsoló verifierrel.

1. **research-core PR** (R1): a saját CI-je a PR saját verifierét futtatja (`tools/signing-v4/verify_range.py`, alapértelmezett `trust/` gyökér): tesztek, 18+2+12 mutáns, a bevezetett commit ellenőrzése: **zöld, kapu nélkül**. Merge-commit → a pin (R1) megmarad.
2. **`.github` PR** (A + B): A-ban a reusable workflow R1-re és `trusted-core/trust`-ra pinel; B-ben a `-self` az A-ra mutat, így a PR saját CI-ja az **új** verifierrel ellenőrzi az A és B 2027-es commitot (mérve: 2 commit PASS). Merge-commit → A megmarad. **A pin-változtatást a PR-t jóváhagyó ember vizsgálja át**: a PR a saját ellenőrzésének pinjét módosítja, ezért a védelme itt az emberi felülvizsgálat (ez gyengébb, mint egy előre rögzített régi pin, de a régi pin 2027-es aláírással kivitelezhetetlen).
3. **merkle-ci PR** (`94c7fcb…` a pinnel): ugyanígy önbootstrapol, az A-ra pinelő workflow-val (4 commit PASS).
4. **A további repók** (semantic-primitives, semantic-state, verifiable-state-transitions, agentic-engineering): **HOLD**; addig a régi pinjükön a 2026-os aláírást fogadják el, a 2027-est nem; egyenként ugyanez a PR-minta.

**Valódi időablak (a lejárat előtti push):** a helyi `pre-push` **új ág** pusholásakor az aktiválási baseline óta minden commitot újraellenőriz; a 2026-os lánc 2026-12-31 13:22:39 UTC után ezt elutasítja (mérve, mindhárom repóban, régi és új kódon is). Egy PR ágat új refként kell pusholni → **a három ág első pusholása 2026-12-31 13:22:39 UTC előtt lehetséges, utána a helyi hook fail-closed elutasít** (a lejárat-ellenőrzés megkerülése tilos). Ezért a push ideje nem a „PoC-blokkoló" kategória, hanem **időkorlátos**: a push **HOLD, a te döntésed**, de a döntés határideje 2026-12-31 13:22:39 UTC. Az ág megléte után a **meglévő ág** frissítése a lejárat után is megy (mérve). A merge és a PR-ok CI-ja a lejárat után is működik (PR-esemény: csak az bevezetett 2027-es commitok).

## 6. A 498 helyi commit, külön időbélyegzési jelölt (külső kérés nélkül)

Fájlok: `docs/pki-evidence-local498/` (`SHA256SUMS` a teljes csomagra). Az első manifest és kérése **változatlan**; **0 közös SHA** a kettő között.

- Manifest: `commit-evidence-manifest-LOCAL498-CANDIDATE-2026-12-27.jsonl`: **498 sor, 316 114 bájt, SHA-256 `68c536c307e1359e55d4da7e4ffb69f36e12e17620f55471195a43b398af9fb7`**; deduplikálva SHA szerint (498 egyedi, egyik sem szerepel több repóban); kanonikus, rendezett.
- Verdikt: **481 BOUND**, **17 UNBOUND_DIGEST** (aláírás-matematika érvényes, a rögzített digest ≠ az újraszámolt; okot nem állítok, a verifier sora a rekordban): `CIC_Relay` 9, `cic-primitive-forms` 4, `CentralInfraResearch/CIC_Relay` 4. Tanúsítvány: `5ef739dc…` 460, `97053f43…` 38 (mind 2026-12-31-én jár le).
- Eredet: `CentralInfraCore/CIC_Relay` 346, `cic-primitive-engine` 57, `cic-factory` 25, `cic-primitive-forms` 19, a többi kis repó (`cic-kubernetes` 13, `cic-storage` 9, `CentralInfraResearch/CIC_Relay` 6, …).
- **A GitHub-jelenlét (a generáláskor, SHA szerint):** **263 megtalálható** a szervezet repójában (PR-ref útján; az első manifest csak ág/tag csúcsokat fedett), **235 csak helyi**. Mindkettő bekerül a jelöltbe (a jelenlét nem a manifest része, a leíróban van, mert változhat).
- **A bizonytalan eredetű öt repó külön jelölve** (`fetch origin` hibás: `zoli-mcp-work`, `CIC-Schemas_01`, `base-repo-golang`, `base-repo-main`, `base-repo-schemas`): **a 498 közül egy sem csak azokban él** (együtt 9 nem pusholt commit található bennük, mind aláíratlan, ezért nincs a jelöltben); a jelölés azért marad a leíróban, hogy egy későbbi újraszámolás ne örököljön elavult refeket.
- RFC 3161 kérés (helyben épült, **nem küldve**): `requests/request-stamper-LOCAL498-2026-12-27.tsq`, 69 bájt, SHA-256 `b835fa178cf74e16a484654fb963e926141faa978e984272a927fb4f1958910c`, nonce `0x6723FE2B8AB214AD`.
- **Megőrzés a közzététel nélkül:** a commit-objektumok csomagjai (`git pack-objects`, 16 csomag, 25,2 MB) a `~/pki-stamps/local-commits-2026-12-27/packs/` alatt, digestjük a `PACKS.sha256`-ban; **nem publikálva**, a repóba nem kerültek. A commit SHA a teljes fát köti; a csomag a commitot a távoli, elérhető bázis-objektumokkal együtt állítja vissza.
- GO-rekord sablon: `go-record-stamper-LOCAL498-TEMPLATE-2026-12-27.yaml` (`approved: false`). **A kézi küldő blokkok az első manifesthez vannak kötve**: ehhez a jelölthöz külön, átnézendő lépésben paraméterezni kell (nem tettem; külső kérés csak külön GO-val). A 2026-12-31 13:22:39 UTC határidő erre is érvényes.
- A 498 **nem kerül tömeges pusholásra**: a bélyeg a tartalmat az ágak publikálása nélkül őrzi meg.

## 7. Nem történt / HOLD

Push, PR, merge, éles hook-telepítés (a három klónban csak a saját munkaklón-hookok, hogy aláírni lehessen); a további négy repó átvezetése; külső TSA-kérés (mindkét jelöltre); tanúsítványkiadás; valódi OCI-művelet; automatikus rotáció; történeti időbélyeg-verifier (külön backlog, `backlog-torteneti-idobelyeg-verifikacio-2026-12-27.md`).
