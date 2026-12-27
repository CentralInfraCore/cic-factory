# merkle-ci: két-bundle bizalmi konfiguráció: implementáció, mérések, leltár (2026-12-27)

**Állapot:** megvalósítva **helyi feature ágon, push nélkül**. Nincs élő hook-újratelepítés, nincs push, nincs merge, nincs átvezetés a többi repóra. A kiindulópont a `pki-trust-bundle-2027-atmenet-javaslat-2026-12-27.md` javaslata; a megvalósítás a mérések során két ponton javult (lásd 2. pont: a kiválasztás helye; és az 1. pont: a PEM-ek).

## 1. Mi készült és hol van

- Munkaklón: `~/sync/git.partners/CentralInfraResearch/merkle-ci-2027`, ág `feature/trust-bundle-2027`, alap `main` = `5eb0a283c24df72f3d2c98053cb64083585ec464` (a távoli `main` fejével azonos, 2026-12-27-én mérve).
- Két helyi, v4-aláírt (2027-es kulccsal aláírt) commit:
  - `0580bf7b8309577a4fd01b54135a78973875af92`: `verify_range.py`, `pre_push.py`, `mutations.py`, `trust/cic-2027/trust.json`.
  - `90bdc815e6c51c8305aa483f270c882abdb6afe7`: a két PEM fájl (`root.pem`, `developer-ca.pem`). **Az első commitból hiányoztak**: a `.gitignore` `*.pem` szabálya miatt a 2026-os PEM-ek is `git add -f`-fel kerültek be. A teljes pre-push mérés fogta meg (a fájlszintű tesztek nem), ezért külön, utólagos commit; aláírt commitot nem módosítottam.
- A `cic-2026` bundle **bájtra változatlan**. A `cic-2027` önálló: saját gyökér (`rootCA2027`, sha `d4549b53…dada`), saját Developer CA (`4d423049…a630`), saját engedélyezett aláíró (CN `Gabor Zoltan Sinko`, SPKI `3f02dbaf…8c50`).

## 2. A verifier viselkedése (a meglévő ellenőrzések nem lazultak)

- `trust/` alatt egy könyvtár egy bundle. Egy commit aláírójának SPKI-ja **pontosan egy** bundle `authorized_signers` listájában szerepelhet; az a bundle **saját** gyökerével és intermediate-jével hitelesít.
- Elutasítás: nulla egyező bundle; több egyező bundle; bármilyen nem-bundle bejegyzés a `trust/` alatt; gyökér/intermediate digest eltérés; lejárt vagy még nem érvényes lánc; nem v4 manifest; hiányzó/több beágyazott tanúsítvány.
- A kiválasztás **a no-content merge és a v4-manifest ellenőrzés után** történik (az első változat korán választott, és egy meglévő teszt, a `no_content_merge`, azonnal megfogta: aláíratlan, tartalom nélküli merge-nél nem lehet tanúsítványt keresni). Nincs `-attime`, nincs időkikerülés, nincs automatikus rotáció, nincs új aláírásformátum.
- Egy-bundle hívás (`--trust-dir` egy bundle-könyvtárra) változatlanul működik.

## 3. Kapuk (változatlan küszöbökkel)

A CI `signature-integrity-v4` munkafolyamata **nem a merkle-ci másolatát** futtatja, hanem a rögzített `research-core@837a113` verifierét és tesztjeit (lásd 5. pont). Ezért a tesztet és a mutációs kaput a `research-core@837a113` másolatán futtattam, a módosított fájlokkal:

| Kapu | Előtte (837a113) | Utána |
|---|---|---|
| `tests/test_signing_v4.py` | 22 teszt, OK | 30 teszt, OK (8 új: két bundle, hiányzó, többértelmű, másik gyökér, másik subject, stray bejegyzés, bundle-enkénti lejárat, teljes pre-push lejárat előtt/után) |
| `tools/signing-v4/mutations.py` | baseline + M01–M07 mind KILLED | baseline + M01–M11 mind **KILLED**, 0 SURVIVED. A küszöb (0 túlélő) változatlan. |

- **M02 átcélozva:** a „jogosulatlan kulcs elutasítva" teszt már a bundle-kiválasztás miatt bukik, így az M02 mutáns (a `verify_signer` kihagyása) túlélte volna: ezt **nem hagytam**, hanem új teszttel (`..._other_subject_...`) ölöm meg; az eredeti teszt megmaradt.
- Új mutánsok: M08 (többértelműség), M09 (hiányzó bundle), M10 (bundle saját gyökere), M11 (stray bejegyzés); mindegyik pontosan 1 célzott teszttel, KILLED.
- A merkle-ci saját kapui helyben: `check_core.py` (kettő, rc 0), `validate.py` PASS, unittest: gate 6, dependency 12, collector 6, dc_001 27, mind OK. **Nem futtattam** (Docker/OS-tracer igényesek, a módosítás nem érinti): `runtime_trace`, `trace_prediction_bridge`, `build_inputs`, `verified_synthetic_reuse`, a `research-core` saját `run_tests`/`mutations` (rögzített, változatlan snapshot).
- A `research-core` ellen alkalmazható kísérő-javítás: `pki-time-evidence/trust-bundle-2027-proposal/research-core-837a113-two-bundle-companion.PATCH` (tiszta `837a113` fán alkalmazva: 30 teszt OK).

## 4. Teljes pre-push folyamat, izolált környezetben (nem csak a függvények)

Módszer: friss klón minden esethez, a valódi `init-hooks.sh`-val telepített `pre-push` hook, helyi csupasz „távoli" repó (a repó saját `CIC_V4_TEST_ALLOW_FILE_REMOTE` tesztkapcsolójával), nincs hálózat, a gép órája érintetlen. Az idő-eltolás **csak** egy `openssl` burkoló, amely a `verify` hívásra `-attime`-ot tesz (a mérés eszköze, nem a termékkód része; `pre-push-measurement/openssl-attime-shim.py`). A 2026-os történet a **valódi** 26 v4-aláírt commit (`a30a8cc..5eb0a28`); a 2027-es commit **valódi Vault-aláírással** készült (18200, 2027-es kulcs). Eredmény (`pre-push-measurement/result.txt`): **16 eset, 0 eltérés**.

| # | Eset | Régi kód | Új kód |
|---|---|---|---|
| R1 | 2026-os lánc, ma: valódi 2026-os történet, új ref | elfogad (26 commit) | elfogad (26 commit, azonos) |
| R2 | 2026-os lánc, lejárat után (2027-01-02), ugyanaz | elutasít (lejárt) | elutasít (lejárt) |
| R3 | 2027-es lánc, ma: 2027-es commit, fast-forward | **elutasít** (`unauthorized signer key: 3f02…`) | **elfogad** |
| R4 | 2027-es lánc a 2026-os lejárat után (2027-01-02) | n/a | elfogad |
| R5 | 2027-es lánc a saját lejárata után (2028-01-02) | n/a | elutasít |
| R6 | 2027-es lánc az érvényesség kezdete előtt (2026-12-01) | n/a | elutasít |
| R7 | 2026-os történet + 2027-es commit együtt, ma | n/a | elfogad (27 commit) |
| R8 | 2026-os commitok fast-forward, lejárat után | n/a | elutasít |
| R9 | aláíratlan commit | n/a | elutasít |
| R10 | `cic-2027` bundle eltávolítva | n/a | elutasít (0 egyező bundle) |
| R11 | a 2027-es kulcs a 2026-os bundle-ben is engedélyezve | n/a | elutasít (2 egyező bundle) |
| R12 | `cic-2027/root.pem` módosítva a pin után | n/a | elutasít (`trust root digest mismatch`) |
| R13 | stray fájl a `trust/` alatt | n/a | elutasít |

Minden elutasításnál a távoli ref **változatlan** maradt (ellenőrizve), minden elfogadásnál előrelépett.

## 5. Leletek

1. **A CI nem a merkle-ci másolatát futtatja.** A `signature-integrity-v4` (a `CentralInfraResearch/.github` rögzített munkafolyamata, `0ee8a6de…`) a `research-core@837a113` verifierét és `trust/cic-2026`-ját használja. **Amíg a `research-core` rögzítése és a `.github` munkafolyamat pinje nem frissül, egy 2027-es kulccsal aláírt commit a CI-n elbukik**, bár a helyi pre-push elfogadja. Ez két másik repó (a „további hét repó" köréből), ezért HOLD; a kísérő-javítás kész.
2. **A pre-push lejárat utáni viselkedése, pontosítva.** Új ref (új ág/tag) pusholásakor a pre-push az **aktiválási baseline óta minden commitot** újraellenőrzi (R1: 26 commit); meglévő ref fast-forwardjánál csak az új commitokat. A 2026-os lánc lejárta (2026-12-31 13:22:39 UTC) után tehát **minden új ref push elbukik**, amelynek története 2026-os aláírású commitot tartalmaz (R2, R8; a régi és az új kód egyformán), a 2027-es kulccsal aláírt fast-forward továbbra is megy (R4). Ezt a két-bundle megoldás nem oldja meg és **nem is szabad megkerülni**: a megoldás a külön backlog-tétel (történeti, időbélyeg-alapú verifikáció).
3. **Provenance- és hook-pinek:** frissítést **nem igényeltek**, mert a `source-provenance.json` 7 rögzített fájlja (a hook-szkriptek, `verify-signatures.sh`, `lib-vault-sign.sh`, `init-hooks.sh`, `check-hook-provenance.sh`, `lib-tag-manifest.sh`) változatlan (7/7 digest egyezik), a `pre_push.py`/`verify_range.py` nem szerepel bennük, a telepített hookok digestje változatlan (`check-hook-provenance` PASS).
4. **`.gitignore` `*.pem`:** minden új PEM-et `git add -f` kell hozzáadni; nem változtattam a `.gitignore`-on (nem kértem, külön döntés).

## 6. Még nem pusholt, 2026-os aláírású commitok leltára és a Stamper-lefedettség

Fájl: `pki-time-evidence/trust-bundle-2027-proposal/unpushed-2026-signed-inventory-2026-12-27.json` (repónként a SHA-lista). Módszer: gépen lévő 59 git-repó (közös `.git`-re deduplikálva) minden helyi refje és worktree-HEAD-je, `--not --remotes`, előtte `git fetch origin` (csak olvasás; a távoli követő refeket frissíti); a lefedettség = a SHA szerepel a 3694 soros jelölt manifestben.

- **26 repóban 1019 helyi, nem pusholt commit** (repónkénti számlálás; ugyanaz az SHA több repóban is szerepelhet); ebből **523** a 2026-12-31-én lejáró tanúsítvánnyal aláírt (SPKI `da48…`), **228** aláíratlan, **260** korábban lejárt tanúsítvánnyal aláírt (2025-09-05: 132; 2026-10-05: 128), **7** 2027-es kulccsal, 1 a 2027-03-19-én lejáró tanúsítvánnyal.
- A 523 lejáró aláírású közül **25 szerepel a manifestben** (ugyanez az SHA fent van a szervezet egy repójában is), **498 nem**: ezeket a 3694-es Stamper-egység **nem fedi**, mert a manifest a távoli refekből készült. Legnagyobb tételek: `CIC-Relay` 346, `cic-primitive-engine` 57, a cic-factory (`_wt/factory-poc-demo` néven) 25, `cic-primitive-forms` 19, az archivált domain-repók 13+9+5+4, `CentralInfraResearch/CIC_Relay` 6.
- **Fontos fenntartás:** ezek jelentős része helyi feature-ág squash-merge előtti példánya (a távoli `main`-en más SHA-val, squash-elve szerepel a tartalom), nem „elveszett munka". A lefedetlenség azt jelenti: ha egy ilyen SHA valaha pusholódik, nincs rá független időbizonyíték. Ez döntés (külön manifest-egység vagy pusholás 2026-12-31 13:22:39 UTC előtt, vagy lemondás róluk), **nem része ennek a javításnak**.
- **Korlát:** 5 repónál a `fetch` hibás (rossz/hiányzó `origin`): `zoli-mcp-work`, `CIC-Schemas_01`, `base-repo-golang`, `base-repo-main`, `base-repo-schemas`; azoknál a leltár a **régi** követő refeken alapul (felső becslés).

## 7. Nem történt / HOLD

Push, PR, merge; a `research-core` és a `.github` munkafolyamat módosítása; átvezetés a további repókra; a hook éles újratelepítése a meglévő klónokban; bármilyen élő trust-konfiguráció; a lejárat-ellenőrzés bármilyen módosítása; tanúsítványkiadás; külső TSA-kérés; valódi OCI-művelet. A Stamper-küldés ettől független, a 2026-12-29-i terv szerinti.

**Backlog (külön tétel):** történeti, időbélyeg-alapú verifikáció a lejárt láncokra (a Stamper-bélyeg genTime-ja mint ellenőrzési idő), beleértve az új ref push 2. pont szerinti viselkedését: külön tervezés és tulajdonosi döntés.
