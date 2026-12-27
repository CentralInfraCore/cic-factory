# Időbélyegzés: végső küldési preflight (2026-12-27 ~10:20 UTC)

**Külső TSA-kérés nem történt.** A hatóságok oldalairól csak olvasó GET-ek mentek (policy-oldalak, tanúsítványok, CRL);
a `/tsr` és a Stamper TSA-végpont nem lett hívva. A 3694 commitos manifest **változatlan**
(`3d3ee0274365cfaede85d7a5ed3e8e01b7d6d838584da62f3b325ac2c3ae6e0a`, a `preflight-timestamp-candidate.sh` újrafutott: CONSISTENT).

## 1. A Factory meglévő RFC 3161 mechanizmusának újrafelhasználhatósága

Megvizsgáltam: `cic-primitives` `docs/evidence/time-second-stamp/` (`send_second_stamp.py` 322 sor, `verify_second_stamp.py` 128 sor)
és `docs/evidence/time-execution-prereq/second_stamp.py` (a kapu, 307 sor).

| Elem | Újrahasználható itt? | Miért |
|---|---|---|
| A küldő és a kapu **egészben** | **nem** | a kapu `ENDPOINTS = {"FreeTSA": …}` táblája egy hatóságot enged ("másik: a tábla felülvizsgált változtatása"), a rekord- és GO-séma egy kéréshez, a `SUPERSEDED_REQUEST` és a `t3-second-stamp` kapu a 92-rekordos manifesthez kötött, a claim-ref (`refs/t3-second-stamp/`) egyszer használatos. Stamperhez és ehhez a manifesthez átírás kellene: ez **új kód + felülvizsgálat + 130 önteszt + 204 mutáns** újrafuttatása = új rendszerfunkció, **HOLD**, nem végeztem. |
| A **preflight elve** (hatóság tanúsítványainak, CRL-jének és policy-oldalainak letöltése és összevetése a pinekkel; hiba = nincs fogyasztás) | igen, kézi, olvasó formában | ezt hajtottam végre ebben a körben (3. pont) |
| A **visszaellenőrzés receptje** (`openssl ts -verify -queryfile … -CAfile pinelt root -untrusted pinelt TSA -attime <genTime>`, `-digest`, `cms -verify … -purpose timestampsign -signer`, `verify -crl_check`) | igen, parancsokként | a 4. pontban a történelmi FreeTSA-tokenen kipróbálva, negatív kontrollokkal |
| A **GO-rekord szerkezete** (statement, hatóság, endpoint, manifest, kérés-digest, `max_requests: 1`) | igen, adatként | az 5. pont szerinti hatóságonkénti piszkozatok |

Következtetés: **nincs kész, paraméterezhető küldő**. A tényleges küldés a végleges GO-ig egy új, felülvizsgálandó
küldő-kapu megírását igényli (HOLD), vagy a tulajdonos külön döntését egy kézi, egyszeri `curl --data-binary` küldésről a
GO-ban rögzített kéréssel (a T3 első bélyege Stamperrel ilyen "tulajdonos és Claude" végrehajtással készült).

## 2. Mindkét lejáró aláíró teljes láncának tényleges lejárata (mért, `openssl verify -attime`)

| Lánc | Elemek (lejárat UTC) | Mért utolsó érvényes pillanat |
|---|---|---|
| **A**: `5ef739dc…` aláíró (3684 commit) | levél 13:22:59 → **Developer CA 2026 13:22:46** → root 2026 23:59:59 (2026-12-31) | **13:22:45** érvényes, **13:22:46** már nem |
| **B**: `97053f43…` aláíró (10 commit) | levél **14:23:11**, közvetlenül a "CIC Root CA" adta ki; a root = a `rootCA2026.pem.bak` (nbf 2026-01-05 13:39:34, **ugyanaz a nyilvános kulcs** és SKI, mint a mai `rootCA2026.pem`; lejárat 23:59:59) | **14:23:10** érvényes, **14:23:11** már nem |

- A B lánc a korábban "nem mért" tétel: most mérve; **a 2026-03-19-én újragenerált root-tanúsítvány (`rootCA2026.pem`)
  nem ellenőrzi a B levelét** (a levél a régebbi, `.bak` root-tanúsítvánnyal érvényes) — ezért a B láncot csak a `.bak` root zárja le.
- A Source CA (13:22:39) a commit-aláírás láncában **nincs benne**; csak a countersign-láncé. A kapuban használt határidő
  (**2026-12-31 13:22:39Z**) a szigorúbb érték, tehát mindkét lánc (13:22:46 és 14:23:11) fölött **konzervatív**.
- Gyökér: a root mindkét esetben 23:59:59-kor jár le, tehát nem ő a korlátozó.

## 3. Hatóságok olvasó ellenőrzése (2026-12-27 10:19 UTC; `policy-snapshots/`, `tsa-pins-2026-12-27.json`)

| Hatóság | Eredmény |
|---|---|
| **Stamper** | home/terms/stamp-tsa oldal digestjei **pinelve** (`ee4d6541…`, `27702d04…`, `39b663c4…`); **egyeznek** a 2026-12-11-i kutatási digestekkel (változatlan); a CA-fájl = a pinelt (`6ecbe41c…`). Nincs CRL/OCSP (ismert korlát). **Pin teljes.** |
| **FreeTSA** | `cacert.pem` és `tsa.crt` = a pinek; CPS-PDF = pin; **`freetsa.html` ≠ a 2026-12-17-i pin** (`33214806…` vs `a5c13d9f…`): **harmadik változás**, 8 szövegsor: a felelősség-kizárás szövege már a pontosságot is említi, az óraszinkron-mondat átfogalmazva, CRL-tükör URL hozzáadva (`policy-snapshots/freetsa-policy-text-diff-…`). **Nem pineltem újra** — a kapu szerint új pin csak tulajdonosi döntéssel; **FreeTSA addig BLOKKOLT**. CRL: 2026-12-22 / lejár 2027-12-22, a pinelt root ellenőrzi, 0 visszavont. |

## 4. A visszaellenőrzés lefedettsége — kipróbálva a 2026-12-17-i FreeTSA tokenen

Pozitív: `ts -verify` a kéréssel **és** a manifest-digesttel (OK); `cms -verify -purpose timestampsign -signer` (OK, az aláíró
SHA-256 ujjlenyomata = a pinelt TSA-tanúsítványé); `verify -crl_check` friss CRL-lel (OK). Negatív kontrollok, mind **elbuknak**:
más digest, más nonce (másik kérés), más root, egy bájttal sérült token, a TSA-tanúsítvány lejárta utáni `-attime`, CRL nélkül
`-crl_check`, `cms` más root-tal. A `genTime` (2026-12-17 14:53:16.827Z) a határidő előtt van (igen).

| Elvárt lefedettség | Hogyan |
|---|---|
| message imprint | a kérés és a token imprintje = a manifest SHA-256-ja (`-queryfile` és `-digest` külön) |
| nonce | a `-queryfile` ellenőrzi; más nonce-ú kérés bukik |
| TSA aláírása | `cms -verify` + a kinyert aláíró ujjlenyomata = a pin |
| bizalmi lánc | csak a pinelt root (`-no-CApath -no-CAstore` a `cms`/`verify`-nél; a `ts -verify` ezt nem fogadja el, ott az `-CAfile` + üres rendszer-trust a környezetben) |
| genTime a határidőn belül | a token `Time stamp` mezője < `2026-12-31 13:22:39Z`, és a küldés–válasz ablakban (±300 s) |

**Korlát:** a `ts -verify` a rendszer-trustot nem zárja ki kapcsolóval, ezért a küldéskor tiszta környezet kell
(`SSL_CERT_*` nélkül) — a meglévő küldő ugyanezt `clean_environment()`-tel tette.

## 5. Hatóságonkénti GO-piszkozatok (`approved: false`)

| Hatóság | Fájl | Teljes kérés-fájl SHA-256 | Nonce | Állapot |
|---|---|---|---|---|
| Stamper | `go-record-stamper-TEMPLATE-2026-12-27.yaml` | `46c72d4d5b9ebfc2858593493aaba909540f8603441fea698f23834df9af6ebf` | `0x9A5DA0AE24609D1B` | pin teljes; **csak a végleges tulajdonosi GO hiányzik** |
| FreeTSA | `go-record-freetsa-DRAFT-2026-12-27.yaml` | `25dcc399fad2cea28b93432036321efa649f963c4edb8e9bae667bd86a296921` | `0xE1D48DABCB22F51D` | **blocked: true** (policy-pin eltérés) |

A kérések (`requests/`, 70 bájt, `certReq`, véletlen nonce) helyben épültek, **nem lettek elküldve**. A digest a teljes DER
fájlra vonatkozik (imprint + nonce + certReq), nem csak az imprintre.

## 6. Mi marad a végleges GO-ig

1. Tulajdonosi provider-specifikus GO (Stamper: kész a küldésre pin-szinten; FreeTSA: előbb döntés az új policy-pinről).
2. A küldés módja (új felülvizsgált küldő-kapu, vagy a tulajdonos kézi egyszeri küldése a rögzített kéréssel) — **új rendszerfunkció HOLD**.
3. A harmadik másolat helye (D5) és az offline csomag könyvtára.
4. Időablak: a határidő 2026-12-31 13:22:39Z; a kapu szerint legalább 12 órával előtte — gyakorlatilag **2026-12-30 ~23:00Z-ig**, javasolt: 2026-12-29-ig.
