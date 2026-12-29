# primitives v0.2.2 — aláírási előkészítés és az aláírás eredménye (2026-12-29)

Alap: P-2 (tulajdonosi döntés), a kiadásjelölt ág `primitives/releases/v0.2.2` (`_wt/primitives-v022`, `bf588fa`, helyi, aláíratlan), `docs/RELEASE-0.2.2.md` az ágon. A szemantikai tartalom változatlan; új PKI-funkció, automatikus rotáció, architekturális módosítás nincs. **Ez a dokumentum a GO-kérés alapja, nem az aláírásé.**

## 1. Mit írnánk alá — a rögzíthető digestek
Ezek a v0.2.1 rekordból (`5e8c321`) és a jelölt ágból **már most** mérhetők; a jelölt ágon mind egyeznek:
| tétel | érték |
|---|---|
| forrás (a v0.2.1 forrása) | `106965b8cea7cce2081beb77008753af21e68b46` |
| `artifacts.manifest_digest` (30 deklarált artifact) | `sha256:97c3301984ee44bcf5b285175f990aa08f16d001c7f4e8caa55f89cd3612cfea` (a jelölt fejéről újraszámolva: **egyezik** a v0.2.1 rekordéval) |
| `provenance.dependency_lock_sha256` | `JNb4AcImrAYG70geG4iJN4LY7qZJL05aiCBGLynhP8M=` (a jelölt `dependency.yaml`-ja egyezik) |
| `provenance.grammar_sha256` | `7y1qbg9pLA6KksuBMCEZOokEy0Gnq8Dqg4cwsQZyY3U=` (egyezik) |
| `provenance.grammar_schema_sha256` | `OvJnzW5/C5MX5iv8uPDR0g73+bJ01wo8h1ON/2T9plc=` (egyezik) |
| a 13 spec `meta_hash`-e (a forrásfájlok bájtjai) | az alábbi táblázat; a jelölt ágon mind egyezik |
| `schemas/aggregate/config-surface.yaml` | `ns/EvKhtlPqGtK3H8nirLYYoiyx1Z3VqW3RPogvSOZs=` |
| `schemas/aggregate/managed-entity.yaml` | `c+9Ic2bRBKF0b58W70yeVU9xpKyPKG4TVilanZ2qdKA=` |
| `schemas/aggregate/operation-surface.yaml` | `T7UNN8adgMsydc3/yumFDpSOCdqeqt4Grg4moZatb6w=` |
| `schemas/aggregate/policy-surface.yaml` | `lubyHSdSrHYzL8jsCSYm/b9WyREDh1OD/+56DtijuPA=` |
| `schemas/aggregate/state-surface.yaml` | `qY9QsW16+lnIrdf4eymj25B0FQrtxeBPWhdgZAZ7wZI=` |
| `schemas/atomic/access.yaml` | `KBoKXskcbgaL1QJjzUBw7o4qX4/dVZll5MTaKBhmffU=` |
| `schemas/atomic/address.yaml` | `Z0iLfXRt5mn2S/UmICDFeX94AoGnkQrgjmdhG1sVarY=` |
| `schemas/atomic/behavior.yaml` | `y2S1NS6Y4AiMiHhKoSQTxP/KzKv2dfaXu2Fx0Bw0dIM=` |
| `schemas/atomic/contract.yaml` | `L/z0zL6kN3/T3y+xoW1rPMJEiPImbZNVhIXvXOy7jS0=` |
| `schemas/atomic/event.yaml` | `IzHhprOwIjcGM8cjlWgHWR4nzW58k/LInM+GX8uQDwA=` |
| `schemas/atomic/identity.yaml` | `o5V83SYNs9JowwFIFXGaXBqBfawKd/oo1Fs9wK2i5QI=` |
| `schemas/atomic/role.yaml` | `cfwYWgv3i3ulezC96n+r2jcKY7XHPeHMRESu6k9nllk=` |
| `schemas/atomic/shape.yaml` | `P6+S9d1XqvOEBS6G/ioGrHysVFwm29E1nYx0/bCXvqc=` |
**Ami csak az aláíráskor jön létre** (nem rögzíthető előre): az új pledge `content_hash`-e és aláírása, a `timestamp`, a `build_hash` és az aláírások, valamint a `provenance.source_commit`. Utóbbi a **kiadás futtatásakor érvényes HEAD** (a fordító `_source_commit()`-ja): a pledge-commit után az ág feje, nem `bf588fa`. A deklarált artifactek a project.yaml-ban a forrás-commit fájáról oldódnak fel, ezt a pledge-commit nem érinti (csak `commitment.yaml` változik), így a manifest digest változatlan marad: **ezt az aláírás után ellenőrizni kell**.
A `spec`-ek tartalmába az `_inject_version` a `0.2.2` verziót írja (a forrás-bájtok és a `meta_hash` nem változnak).
**Előfeltétel-ellenőrzés (mért, 2026-12-29):** a repó saját `tools/release_candidate_precheck.py candidate` eszköze (`--manifest tests/fixtures/forms-pin-73ae469.yaml --pin cic-primitives-73ae469-6a188078 --release-head bf588fa --version 0.2.2`): a pin 12 fájlja a jelölt és a kiadási fej szerint is bájtazonos, a 0.2.2 érvényes következő verzió; `readiness: checks_passed_gates_open` (a nyitott kapuk ugyanazok, mint a v0.2.1-nél; `devel`-ről a kiadás FAIL-ezne, ezért a jelölt ág a `106965b`-ről indul).

## 2. A 2027-es lánc (a 2026-12-28-án aláírt sémák beágyazott tanúsítványaiból)
| szerep | tárgy | sorozatszám | SHA-256 ujjlenyomat | lejár (UTC) |
|---|---|---|---|---|
| szerző (`createdBy`, `release.createdBy`) | CN=Gabor Zoltan Sinko, kibocsátó CIC Developer CA | `1459068B7980074AD5E62D5A95C4C7C3E39C3CBE` | `FB:63:FA:66:B3:D8:56:75:B4:43:9B:B5:98:38:38:CB:56:1F:EA:EF:D9:1B:26:0D:D0:C6:F1:44:11:E0:2C:CC` | 2027-12-30 13:50:53 |
| ellenjegyző (`cic_countersign.authority`) | CN=CIC Source CA, kibocsátó CIC Root CA | `3B3672C17DC3B592608716DCD24FC8B8295D0ADC` | `BC:E9:1C:36:96:31:E0:12:7D:2F:75:05:96:3A:78:2E:16:86:BB:FA:A2:D8:C3:4C:73:CD:13:94:A7:5D:C4:4C` | 2027-12-31 14:03:29 |
| gyökér (`root_certificate`) | CN=CIC Root CA (önaláírt, `serial=1008`) | `1008` | `45:0B:7A:9D:D2:DE:35:64:CF:30:85:60:64:26:31:DC:DD:D1:DE:D7:F5:17:FD:98:3C:04:47:D9:B6:20:D8:55` | 2027-12-31 23:59:59 |
A fájlok a gépen: `EEC/CICDeveloperCA/CICDeveloperCA2027.pem`, `EEC/CICSourceCA/CICSourceCA2027.{pem,key}`, `EEC/rootCA2027.pem`.
**Aláíráskori ellenőrzés (kötelező, mielőtt bármi aláírásra kerül):** a Vault-ból a pledge-hez lekért tanúsítvány (`compiler_settings.vault_cert_path: cic-my-sign-key/crt/bar`) ujjlenyomata **egyezzen** a fenti szerzői ujjlenyomattal. Ha a Vault még a 2026-os tanúsítványt adja, megállás: akkor a pledge ismét 2026-ban járna le.

## 3. Szükséges Vault-szerepkörök (a meglévők; új szerep, policy, token-típus nincs)
| Vault | szerep | mire | forrás |
|---|---|---|---|
| `$XDG_RUNTIME_DIR/vault`, port 18200 (a commit-aláíró és fejlesztői identitás) | a már kiadott, szűkített `sign-token`: `transit/sign/cic-my-sign-key` (update); hogy a token a `cic-my-sign-key` KV tanúsítványát is olvassa-e (`run_pledge`/`run_release` ezt kéri), **[M] nem ellenőriztem**, a token tartalmát nem olvasom | **pledge** (`make pledge`), **kiadás** (`make release`: `build_hash` aláírása), a countersign-kérés mTLS-identitása | `tools/compiler.py` `run_pledge`, `run_release`; `docker-compose.yml` (`VAULT_ADDR`, `VAULT_TOKEN`, a build-konténerbe) |
| `$XDG_RUNTIME_DIR/vault_CA`, port 18202 (CIC Source CA) | a szűkített `sign-token` (`transit/sign/<kulcs>` és a `<kulcs>/data/*` olvasása a 2026-os üzembe helyezés szerint; a 2027-es kulcsnévre **[M] nem ellenőriztem**) | az **ellenjegyzés** a `cic-countersign` szolgáltatáson át | a `project_cic_countersign` jegyzet; a szolgáltatás a `build_hash`-t nem számolja újra |
Mindkét Vault folyamata a gépen fut (2026-12-28 óta; **nem én indítottam, nem érintettem**). A tokenek tartalmát nem olvastam és nem kérem. A szolgáltatás (`countersign-server`) nem fut; indítása a 2027-es útvonalakkal (`EEC/CICSourceCA/CICSourceCA2027.pem`, `EEC/rootCA2027.pem`, `CIC_SOURCE_CA_KEY_NAME=CICSourceCA2027`, `CLIENT_CA_BUNDLE_FILE` = `CICDeveloperCA2027.pem` + `rootCA2027.pem`) része az aláírási GO-nak.
A docker-builder konténernek el kell érnie a 18200-as Vaultot (`host.docker.internal`, `VAULT_CACERT`); ezt a futásnál ellenőrzöm, nem most.

## 4. Az aláírás sorrendje (mindegyik lépés külön, kimondott GO-t kér)
1. A Vault-tanúsítvány ujjlenyomatának egyezése (§2) — csak olvasás.
2. `make pledge` az ágon: új `commitment.yaml` (`validity.from` = az aláírás napja, `until` = +365 nap), commit az ágon.
3. `make release` (ág: `primitives/releases/v0.2.2`): `release/cic-primitives-v0.2.2.yaml`.
4. Ellenjegyzés: a `cic_countersign` blokk a `build_hash`-re, workflow `cic-primitives-release@v1` (ahogy a v0.2.1-ben). A `build_hash` a `release.sign`, `release.build_hash` és `cic_countersign` nélküli egész rekordot fedi, ezért a blokk utólagos beillesztése a hash-t nem változtatja.
5. Commit a rekorddal; **tag és push csak külön GO-ra.**
**Nyitott pont az ellenjegyzésnél:** a fordító az ellenjegyzést "a fordítón kívül" végzi (`RELEASE-COMPILER-ENVELOPE3.md`), és a primitives repóban nincs rá eszköz. A `cic-schema-registry` `tools/registry_sign.py` ugyanazt a `registrylib.signing.get_cic_countersign(build_hash, document, workflow, cfg)` hívást használja a séma-fájlokra. A v0.2.1 ellenjegyzésének pontos módját nem találtam dokumentálva. Ezért **új eszköz nem készül**: a GO-kérés előtt a tulajdonos megerősíti, hogy ugyanezt a meglévő hívást, a primitives-workflow-névvel, egyszeri parancssorként futtatom a rekordon; a parancsot az aláírás előtt megmutatom.
**Megjegyzés:** a pledge érvényességi vége (`until`) az aláírás napja + 365 nap. A szerzői tanúsítvány 2027-12-30 13:50:53-ig él; aláírás 2026-12-30-ig a tanúsítvány lejárata előtt végződik, 2026-12-31-től az `until` túlnyúlna rajta (a fordító ezt nem vizsgálja). Javaslat: az aláírás 2026-12-30-án vagy előbb.

## 5. Az aláírás utáni ellenőrzések (a GO része, nem most)
1. A rekord offline: a 13 `meta_hash`, a 30 artifact digest és a `manifest_digest` egyezik a v0.2.1-ével; a `provenance` három digestje egyezik; `verify-release --strict --trust-root EEC/rootCA2027.pem`; `release_candidate_precheck.py record`.
2. **Relay-befogadás:** a Relay változatlan `registryrelease.VerifyPrimitive`-je, `Current` módban, az egyesített `registry-trust-policy-v0-real.json`-nal (`5de8a199…`) a v0.2.2 rekordra.
3. **Lejárati időponton túli érvényesség:** ugyanez a mérés **2027-01-05-i időponttal** (a v0.2.1 rekord lejárata után) — a v0.2.2-nek át kell mennie, a v0.2.1-nek el kell bukni. Ez mutatja, hogy a demonstráció időpontját a lejárat többé nem szabja meg.
4. A valódi lánc `REAL_PRIMITIVE_RECORD` pinje a v0.2.2 rekordra és a `PINS.v0-d1d6.candidate.env` `REAL_PRIMITIVE_RECORD_P2` sora; a szintetikus D1–D6 újrafuttatása a v0.2.2 rekorddal.
5. A Baseline 08 és a PR #348 érintetlen marad.

## 6. Ami nem része (a GO szerint)
Új PKI-funkció, automatikus rotáció, a v0.2.1 módosítása, a `devel` forrásnak a kiadásba vétele, a v0 hatókörének bővítése. **Aláírás, token-használat, tag, push, IAM és valódi OCI: külön GO.**

## 7. Az aláírás eredménye (2026-12-29, feltételes GO alapján)
| feltétel | eredmény |
|---|---|
| az ellenjegyzés kompatibilis a primitives rekorddal | a `cic_countersign` blokk kulcskészlete (`authority`, `sign`, `signed_payload`, `ts`, `workflow`) és a `authority` al-kulcsai **azonosak** a v0.2.1 rekordéval; a `signed_payload` `build_hash`; a workflow `cic-primitives-release@v1`. Az új rekordon a fordító `verify-release --trust-root EEC/rootCA2027.pem` ellenőrzése: aláírás, pledge, ellenjegyzés, a lánc a kitűzött gyökérig mind ✓; a repó referencia-ellenőrzője (`release_record_conformance.py --require record,blobs,crypto`): `record`, `blobs`, `crypto` (build_hash, signature, countersign) **PASS** |
| a Vault tanúsítványa egyezik a 2027-es pinnel | a 18200-as Vault KV-jából (`cic-my-sign-key/crt/bar`) az ujjlenyomat `FB:63:FA:66…`, sorozatszám `1459068B…`: **egyezik**; az ellenjegyző tanúsítvány `BC:E9:1C…` és a gyökér `45:0B:7A…` is egyezik a pinnel |
| a manifest digest nem változott | `sha256:97c33019…cfea` **egyezik** a v0.2.1-ével; a 30 artifact-lista, a 13 `meta_hash`, a 3 provenance-digest egyezik; a speceken a verzió-sztringen túl **0** eltérés |
| a pledge nem nyúlik túl a szerzői tanúsítványon | pledge `2026-12-29` → `2027-12-29`; a tanúsítvány `2027-12-30 13:50:53` UTC-ig érvényes: **belül marad** (a fordító a pledge határát dátumra, nem másodpercre hasonlítja) |
| Relay-befogadás a jelenlegi és a 2027-01-05-i időponttal | a Relay változatlan `registryrelease.VerifyPrimitive`-je, `Current` módban, a `registry-trust-policy-v0-real.json`-nal (`5de8a199…`): **v0.2.2: admitted** 2026-12-29, 2026-12-31 13:00, **2027-01-05**, 2027-12-01; **nem** admitted 2028-01-05-én (lejárt lánc, elvárt). **v0.2.1:** admitted 2026-12-29 és 12-31 13:00, **nem** admitted 2027-01-05-től (`CHAIN_NOT_ANCHORED`, `SIGNER_NOT_AUTHORIZED`) |
**Rekord:** `release/cic-primitives-v0.2.2.yaml` sha256 `b41dd25bec1c03eb7073fc0dd2c2fa889c3e4180957a6b99089e72f29c74ef03`, `build_hash` `0ARAJZji5aXEIZ2Edm/UE4XdTes2FFLRvl3VdIEtKIU=`, `provenance.source_commit` `b3be145221fa…` (a pledge-commit). Ág `primitives/releases/v0.2.2`, a kiadás commitja `534d8f20a05222456d1d4598ee89f6ad39e6e72a` (`bf588fa` jelölt-jegyzet, `b3be145` pledge, `534d8f2` rekord). **Helyi, nem pusholt, nincs tag.**
Megjegyzés: `verify-release --strict` bukik (`an unproven claim remains`): a két NOT-proven sor szerkezeti (a rekord nem hordozza a pledge-et; az artifact-lista ellenőrzése a konformancia-eszköz dolga, az pedig PASS). A v0.2.1 rekordnál ugyanez a szerkezet; a v0.2.1 `--strict` futtatását nem mértem.
**Eszközök:** új aláíró-eszköz nincs: a fordító `pledge`/`release` parancsa, a `cic-schema-registry` `registrylib.signing.get_cic_countersign` meghívása és a `cic-countersign` szolgáltatás (forrásból építve, `8ce2427`; a saját indított folyamatot leállítottam, a throwaway TLS-kulcsot töröltem). A tokenek tartalmát nem nyomtattam.
**Következő (külön GO):** a `primitives/releases/v0.2.2` ág pusholása és a `primitives/@v0.2.2` tag (a v0.2.1 ugyanígy az `origin/primitives/releases/v0.2.1` ágon és tagen él, nincs `main`/`devel`-ben); a PR-szöveg előkészítve.

## 8. A `--strict` eltérés: meglévő korlát (mérve)
A v0.2.1 rekord `verify-release --strict` futtatása (a rekordban hordozott 2026-os gyökérrel, ujjlenyomat `7A:87:3A:BB…`) **ugyanazt a két NOT-proven sort adja** (a rekord nem hordozza a pledge-et; az artifact-lista ellenőrzése nem a `verify-release` dolga), és ugyanúgy `--strict: an unproven claim remains`-szel végződik. A v0.2.2 tehát nem hoz új regressziót; a két pont a rekordformátum meglévő korlátja, nem a v0.2.2 hibája. A kiadás tartalma és az ellenőrző nem módosult.
