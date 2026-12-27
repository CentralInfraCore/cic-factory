# PKI-rotáció 2027 — utóellenőrzés: aláírás, lánc, időbizonyíték (2026-12-27)

**Három külön állítás, külön bizonyítékkal.** Az aláírás matematikai érvényessége, a
tanúsítványlánc érvényessége és a független időbizonyíték egymásból nem következik:
az első örökre igaz marad (a kulcsok nem változnak), a második egy időponthoz kötött, a
harmadik az, ami a másodikat egy múltbeli időpontra kötheti.

Mért állapot: 2026-12-27, a lánc lejárata előtt négy nappal. A mérések csak olvasnak:
nem történt kulcshasználat a régi (2026) kulcsokkal, nem született új aláírási formátum,
nincs automatikus rotáció, és semmilyen lejárat-ellenőrzés nem lett megkerülve. A
repók bizalmi konfigurációja nem változott (**HOLD**).

**Mért vs. kódból olvasott.** Ahol az állítás futtatott mérésen alapul, ott "mért". Ahol
a viselkedést a forráskódból olvastam, ott "kódból olvasott" — az nem mérés.

---

## 1. Az aláírás matematikai érvényessége

Kérdés: az aláírás érvényes-e a rögzített digestre, a tanúsítványban lévő nyilvános kulccsal?
Nem kérdés: hogy a tanúsítvány ma elfogadható-e (az a 2. pont), és hogy mikor készült (3. pont).

| Tárgy | Eredmény | Hogyan |
|---|---|---|
| Commitok a 2026-os SGZ-tanúsítvánnyal (`5ef739dc…`; az `origin/main` utolsó 400 commitjából 297; 2026-08-23 … 2026-12-10) | **297 / 297 érvényes** | mért: a commit üzenetében rögzített `digest` és `signature` ellenőrzése `openssl pkeyutl -verify`-val, a commitba ágyazott tanúsítvány nyilvános kulcsával — a `verify-signatures.sh`-tól független |
| ugyanezek a commitok a core `verify-signatures.sh`-val (core `main`) | **293 / 297 rendben**, 4 nem | mért; a 4 oka: a rögzített digest nem a commit saját fájához illik (v1-manifest, 2026-10-21…23: `655cf31`, `abe9d46`, `ccb5992`, `d9be9aa`). **Az aláírás ezekre is matematikailag érvényes** (fent), de a *tartalomhoz kötés* (digest = fa) nem bizonyított. Nem a rotáció következménye, a rotáció előtti állapot. |
| A teljes ellenőrzött tartomány (a 297 legrégebbi commitjától) | 668 rendben, 44 hibás | mért; a 44-ből 4 a fenti. A többi 40 nem a 2026-os SGZ-tanúsítványt hordozó commit (pl. aláírás-metaadat nélküli régebbi); okukat nem elemeztem tovább. |
| Registry-kiadások (`*-src2026.yaml`, 90 fájl) | **89 / 90 ellenőrződik**, 1 külön tétel (5. pont) | mért: a registry `tools/registrylib/verify.py::verify_release_signature` függvénye. Ez egyszerre ellenőrzi az aláírást (a `build_hash`-re) és azt, hogy a beágyazott tanúsítványt a beágyazott root írta alá — a kettőt ebben a mérésben nem választottam szét. |
| Új Vault-kulcsok (18200 SGZ 2027, 18202 Source CA 2027) | **érvényes** | mért: 2-2 aláírás egy eldobható digestre, `openssl pkeyutl -verify` a KV `crt` és az EEC-fájl kulcsával; `key_version=1`; negatív kontroll: módosított digest és a régi (2026) kulcs ellen elbukik. 29/29 OK, riport: `EEC/preflight/post-rotation-check-20261227-093254.txt` |

**Korlát:** a Vault transit-kulcs metaadata és nyilvános kulcsa a `sign-policy`-val nem olvasható
(403); a kulcs–tanúsítvány egyezést az aláírás-ellenőrzés bizonyítja, nem közvetlen SPKI-olvasás.

## 2. A lánc érvényessége

Kérdés: a levél → köztes CA → root lánc érvényes-e **egy megadott időpontban**?

| Tárgy | Eredmény | Hogyan |
|---|---|---|
| A 297 commit tanúsítványa az `archive/2026/rootCA2026.pem` + Developer CA 2026 ellen, **a commit saját idejénél** | **297 / 297 érvényes** | mért: `openssl verify -attime <a commit committer-ideje>`. **Feltétel:** a commit ideje a committer saját állítása — a lánc érvényessége a commit idején csak annyira erős, amennyire az idő hiteles (lásd 3. pont). |
| Ugyanez ma (2026-12-27) | érvényes | mért |
| Ugyanez 2027-01-01-én | **nem érvényes (lejárt)** | mért: a lejáratok 2026-12-31: Source CA 13:22:39, Developer CA 13:22:46, SGZ-levél 13:22:59, root 23:59:59 (UTC) |
| A 2026-os tanúsítvány az **új 2027-es root** ellen | **nem fogadható el** | mért (negatív kontroll): a két lánc külön gyökerű, a 2027-es root nem helyettesíti a 2026-ost a régi aláírások ellenőrzésében |
| Az új 2027-es lánc (SGZ → Developer CA 2027 → root 2027) | érvényes, a Vaultból visszaolvasott anyagra is | mért |
| Visszavonás (CRL/OCSP) a fő láncra | **nincs információ** | a tanúsítványok nem neveznek CRL-t/OCSP-t; fő lánchoz CRL nincs (csak az emergency-CA-hoz). Nem mért, hanem hiány. |
| A `verify-signatures.sh` | **nem ellenőriz gyökeret és lejáratot** | kódból olvasott és a futásokból következik (nem horgonyoz rootra); a lánc-ellenőrzés fent külön, `openssl`-lal történt |
| A registry `verify.py` (a tényleges verifier, `cic-schema-registry` `origin/main` `0bd728f44541`) lejárat után | **nem kezel érvényességi időt: 89 / 90 továbbra is elfogadja** | **mért** (2026-12-27 utólagos mérés): izolált környezet (`bwrap`, hálózat nélkül, a tárgyfa csak olvasható), a folyamaton belül a `time`/`datetime` 2027-01-02 12:00 UTC-re rögzítve — a gazdagép órája nem módosult. Eredmény: 89 OK, 1 `UNSUPPORTED_ENVELOPE` (a 90., lásd 5. pont). A verifier **egyszer sem olvasta az órát** (az óra-hívások száma 0 a saját kiírásomon kívül). Negatív kontroll: egy bájttal módosított fájl 88 OK + 1 `SignatureVerificationError`. **Következmény:** a registry-verifier lejárat után is elfogadja a régi aláírásokat, vagyis a lejárat nem védi a registryben; ez megfigyelés, nem változtatás (nincs új ellenőrzés bevezetve). |

**Megőrzés:** a régi láncot a `EEC/archive/2026/` őrzi (root, CA-k, SGZ-kulcs); a régi
aláírások ellenőrzéséhez a 2026-os root és Developer CA tanúsítványa kell, a régi privát kulcs nem.

## 3. Független időbizonyíték: van vagy nincs

Kérdés: bizonyítja-e egy harmadik fél (nem az aláíró), hogy a rekord egy időpontnál korábban létezett?
Ez az egyetlen, ami a 2. pont "egy múltbeli időpontban érvényes" állítását megalapozhatja.

| Osztály | Rekordok | Független (RFC 3161) időbizonyíték | Megjegyzés |
|---|---|---|---|
| cic-schema-registry kiadás-rekordok | 90 (a 92 nyitott rekord része) | **VAN, manifest-szinten** — két bélyeg ugyanazon a 92-rekordos manifesten: Stamper 2026-12-11 15:52:19 UTC (`openssl ts -verify` OK), FreeTSA 2026-12-17 14:53:16 UTC (`STAMP OK`) | Mindkettő a lejárat előtt van. **Rekordonként nincs bélyeg**, a manifest digestje fedi őket. A countersign `ts` NEM időbizonyíték (a szolgáltatás saját órája, aláírás nem fedi). A bélyeg-nyilvántartást a primitives repo `docs/evidence/time-*` őrzi; **a tokeneket most nem ellenőriztem újra**, a repo saját ellenőrző naplójára támaszkodom. A 90 `*-src2026.yaml` fájl változatlan a bélyegzett registry-commit (`bc8759637ca8`) óta (0 eltérés az `origin/main` = `0bd728f44541` ellen); rekordazonosítónkénti egyeztetést az inventory 92 azonosítójával nem végeztem. |
| cic-yang kiadás-rekordok | 2 (szintén a 92-ben) | **VAN, manifest-szinten** (ugyanaz a két bélyeg) | — |
| cic-primitives kiadás-rekordok | 3 | **VAN, rekordonként 3/3** — DigiCert, 2026-11-03 | a bélyeg ideje az inventory szerint a kitartott lánc mind a négy érvényességi ablakán belül van |
| Template-kiadások (base-repo `project.yaml`) | 4 aláírás-blokkal | **NINCS** | három osztály határideje már elmúlt (2026-10-05, 2026-08-06, 2026-08-06), egy ismeretlen; **egyik opció sem pótolhatja** |
| **Commitok** (a 297, 2026-08-23 … 12-10) | 297 | **NINCS** | a talált bélyeg-manifestek a registry-rekordokat fedik, nem a commitokat; a commit-idő a committer állítása, a GitHub push/merge idő a platform állítása: **alátámasztás, nem bizonyíték**. Az inventory maga is kimondja, hogy a commit-aláírások ellenőrzését nem vizsgálta. |
| Az új (2027-es) Vault-aláírások | — | **NINCS (nem is kell még)** | az új lánc érvényes; a jövőbeli lejáratra a bélyegzés külön döntés |

**Amit ez jelent:** a registry- és yang-rekordokra és a három primitives-kiadásra a lánc
érvényessége a lejárat előtti időpontban **független időbizonyítékkal alátámasztott**
(a bélyegek ideje a lánc ablakán belül van — ezt az idők összevetéséből állítom, nem a
tokenek újraellenőrzéséből). A **297 commitra nincs független időbizonyíték**: aláírásuk
matematikailag érvényes (1. pont), a lánc a lejárat előtti időpontban érvényes (2. pont), de
hogy *akkor* készültek, azt csak a committer és a platform állítja.

## 4. Összefoglaló mátrix

| | Matematikai érvényesség | Lánc érvényessége | Független időbizonyíték |
|---|---|---|---|
| Commitok (297) | igen (297/297); tartalomhoz kötés 293/297 | igen a commit idején, **a commit-idő állítás**; lejárat után nem | **nincs** |
| Registry (89 ellenőrzött) | igen | beágyazott roottal igen; időkezelés nincs a verifierben (kódból olvasott) | **van**, manifest-szinten (2 bélyeg) |
| Registry (a 90., külön tétel) | igen (a saját eszközével, ma) | pinelt rootig érvényes ma; lejárat után az eszköz elutasít | a 92 része, manifest-szinten **van** |
| cic-primitives tag-rekordok (3) | nem külön mértem | az inventory szerint a bélyeg ideje az ablakon belül | **van**, 3/3 |
| Template-kiadások (4) | nem mértem | három határideje elmúlt | **nincs** |
| Új Vault-kulcsok | igen | igen | nincs (nem kell még) |

## 5. Külön tétel: a 90. registry-fájl eltérő aláírási formátuma

`general/primitives/cic-primitives/cic-primitives.v0.2.0-src2026.yaml`
(SHA-256 `955fab2d6d9638c773f29fbe97a3279f9f10b9539c4e3e79957df0acef9a57a6`)

- `release.envelope = 2`: **másik eszköz** írta alá (a cic-primitives/base-repo kiadási lánc),
  **eltérő hash-határral**, nem a registry saját fájlonkénti aláírója.
- A `verify_release_signature` ezt szándékosan nem ellenőrzi: a fájl SHA-256-ja a
  `OTHER_ENVELOPE_FILES` kivétel-listán van, és `UnsupportedSignatureEnvelopeError`-t ad. A függvény
  szerint ez **nem bizonyítéka a megbízhatatlanságnak**, csak annak, hogy ott nem ellenőrizhető.
- A blokk szerkezete egyébként azonos (`release.sign` `vault:v1:…`, `cic_countersign` a szokásos
  kulcsokkal).
- **Ellenőrizve a saját eszközével** (utólagos mérés, 2026-12-27): a cic-primitives `tools/compiler.py verify-release`
  a `primitives/@v0.2.0` címkén, a registry-másolattal és a kiadási rekorddal (`release/cic-primitives-v0.2.0.yaml`) is,
  a rögzített 2026-os root ellen (`--trust-root`, SHA-256 `34f18d78…`), izolált környezetben (`bwrap`, hálózat nélkül).
  Mindkét fájl `build_hash` (`xTVuxiF+…`), `release.sign`, a `cic_countersign` és a root-lánc ellenőrzése OK, **"Verified against
  the pinned CIC trust anchor"**, kilépési kód 0, az óra 2026-12-27-re rögzítve. A két fájl `build_hash`-e azonos.
  Figyelmeztetések: `commitment.yaml` nincs (a pledge nem ellenőrizhető — az eredeti fa nem tartalmazza, nem töröltem mást).
- **Lejárat után (óra 2027-01-02):** ugyanez az eszköz **elutasít** (`Release signature FAILED: Certificate not valid:
  2026-03-20 → 2026-12-31`, kilépési kód 1) — a primitives-verifiernek nincs "as of" módja. A registry-verifier ezt a fájlt
  nem ellenőrzi, a primitives-verifier lejárat után nem fogadja el: **a két verifier lejárat után eltérően viselkedik**.
- Az eszköz importjához egy üres `semver` modul-pótlás kellett a wrapperben (csak a kiadás-építő kód használja, a
  `run_verify_release` nem); a verifier logikához nem nyúltam. **Nem vezettem be új aláírási formátumot vagy ellenőrzési kivételt.**
- Időbizonyíték: a 92 nyitott rekord része, tehát a manifest-szintű két bélyeg fedi.

## 6. Nyitott / HOLD

- **A bizalmi konfiguráció módosítása** (a repók beágyazott root-jai és pinjei, a 2026-os és a
  2027-es root együtt): **HOLD**, nem módosítva.
- **Registry-verifikáció lejárat utáni időponttal:** MÉRVE (89/90 elfogad; a verifier nem olvassa az órát). Hogy ez kívánatos-e, tulajdonosi döntés; nem módosítottam.
- **A 4 commit digest-eltérése** (v1-manifest): külön lelet, `commit-v1-manifest-elteresek-2026-12-27.md`; az aláírt történet érintetlen.
- **Commitokra független időbizonyíték:** nincs; javaslat: `commit-idobelyegzes-javaslat-2026-12-27.md` — külső bélyegzés HOLD.
- **A 4 template-kiadás:** időbizonyíték nincs és három esetben már nem is pótolható.
- **A 90. registry-fájl:** a saját eszközével ellenőrizve (ma OK, lejárat után elutasít); a két verifier eltérő lejárat-viselkedése nyitott tétel.
- **Régi (2026) Vault transit-kulcs:** a Vault leállításával megszűnt; a titkosított kulcsfájl az
  `EEC/archive/2026/`-ban megvan. A régi aláírások ellenőrzéséhez nincs rá szükség.

## 7. Tartós leletek

- `EEC/preflight/post-rotation-check-20261227-093254.txt` — az új Vault-kulcsok mérése (29/29 OK).
- `EEC/preflight/import-preflight-*.txt` — az import előtti preflight.
- `EEC/post_rotation_check.sh`, `EEC/import_preflight.sh` — a mérőscriptek (csak olvasnak és eldobható digestet írnak alá).
- `EEC/archive/MOVED-20261227.txt` — az archívumba helyezett fájlok listája.
- A primitives repo `docs/en/T3-EXPIRY-RISK-ASSESSMENT-AND-DECISION-PLAN.md` és
  `docs/evidence/time-*` — a bélyegek és az inventory forrása (nem általam módosítva).
