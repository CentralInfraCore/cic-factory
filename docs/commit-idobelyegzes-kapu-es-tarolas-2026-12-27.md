# Időbélyegzés: TSA-pinek, nonce, küldési és visszaellenőrzési kapu, tárolási terv (2026-12-27)

**Specifikáció. Külső kérés, történetmódosítás és új rendszerfunkció: HOLD.** Nem írtam küldő- vagy ellenőrző-programot,
nem kértem bélyeget. A kapu az a rend, amelyet a (még meg nem írt) küldőnek és a tulajdonosnak be kell tartania; a meglévő
T3 eszközök (`send_second_stamp.py`, `verify_second_stamp.py`) a 92-rekordos manifesthez kötöttek, ide nem használhatók át.

## 1. TSA-pinek

`pki-time-evidence/tsa-pins-2026-12-27.json`; a négy tanúsítvány bájtazonos másolata a `tsa-anchors/` alatt (a primitives
`origin/devel` @ `cf2b1badb` rögzített pinjeivel egyező SHA-256). **Két független hatóság:** Stamper (`tsa_policy1`) és FreeTSA.
A DigiCert nincs pinelve (feltételei nem ellenőrzöttek, tanúsítványai nincsenek a csomagban).

| | Stamper | FreeTSA |
|---|---|---|
| Visszavonás | nincs CRL/OCSP a tanúsítványokban (ismert korlát) | CRL a kapu-preflightban letöltve és archiválva |
| Policy-oldal | **digest nincs pinelve** — a kapu méri és rögzíti a GO előtt | a pin (2026-12-17) kétszer változott; a kapu újramér, eltérés = megállás |
| X.509 szigorú | igen | nem (mint az eddigi bélyegnél) |

Szabály: pin csak rögzített tulajdonosi döntéssel változik; a küldő sosem frissít pint magától.

## 2. Nonce-kezelés

- Hatóságonként **külön kérés, külön nonce**, OS-CSPRNG-ből (`openssl ts -query` véletlen nonce; nem `-no_nonce`), az **előkészítéskor**
  generálva; a kérés SHA-256-ja bekerül a GO-ba (a T3 gyakorlat szerint), így a nonce a GO-nál rögzített.
- Egy GO = hatóságonként **legfeljebb 1 kérés**, átirányítás és automatikus újrapróbálás nélkül.
- Ha válasz érkezett (akár hibás), a kérés/nonce **elégett**; újabb kísérlethez új kérés, új nonce, új GO kell.
- Ha a küldés a hálózatba kerülés előtt akadt el (pl. policy-eltérés), a kérés nem égett el, de a GO sem használódott el; a
  pin-eltérés új tulajdonosi döntést kér.
- Ellenőrzéskor a válasz nonce-a **pontosan** egyezzen a kérésével.

## 3. Küldési kapu (mind teljesüljön, sorrendben; bármelyik bukása = megállás, nincs kérés)

1. **Tulajdonosi GO** hatóságonként, a GO rögzíti: a manifest SHA-256-ját (`3d3ee027…6e0a`), a kérés SHA-256-ját, a hatóságot,
   `max_requests: 1`, a korpusz ref-pin digestjét és az egység azonosítóját (1. egység).
2. **Tiszta checkout**: a kért csomag a GO-ban megnevezett commit, mellette semmi más változás; a `preflight-timestamp-candidate.sh`
   PASS, a mérés 30 percnél nem régebbi, és a manifest-/refs-digest nem változott.
3. **Pin- és policy-ellenőrzés** (csak olvasás, a hatóság oldalairól): a kiszolgált tanúsítványok = pinek; a policy-oldal digestek
   = pinek (Stamper: most rögzítendő); FreeTSA CRL letöltve és az aláíró nincs rajta. Minden szerver-válasz archiválva.
4. **Határidő-tartalék**: a küldés pillanata legalább 12 órával a 2026-12-31 13:22:39 UTC határidő előtt; különben a tulajdonos dönt.
5. **Pontosan egy** kérés a hatóságnak; a nyers válasz azonnal a lemezre, mielőtt bármi feldolgozná.
6. Kapcsolódás előtt és után a kapu újraellenőrzi, hogy a kód/csomag nem változott.

## 4. Visszaellenőrzési kapu (a válasz megérkezése után; offline)

1. `openssl ts -verify` a **kéréssel** és a **manifest digestjével**, `-CAfile` = pinelt root, `-untrusted` = pinelt TSA tanúsítvány.
2. A token digestje = a manifest SHA-256-ja; a nonce = a kérés nonce-a; az aláíró = a pinelt TSA tanúsítvány; a lánc **csak** a pinelt rootig.
3. A token ideje a kérés küldése és a válasz érkezése közé esik (±300 s), és **a 2026-12-31 13:22:39 UTC határidő előtt van**.
4. Visszavonás: FreeTSA — nincs a CRL-en; Stamper — nincs információ (rögzítve mint korlát).
5. **Független másodpróba** másik úton (a token ASN.1 szerkezetének külön elemzése), az eredmény egyezzen az `openssl`-lal.
6. Eredmény: `STAMP OK` csak ha mind teljesül; különben a bélyeg **nem elfogadott**, az anyag megmarad bizonyítéknak, új GO nélkül nincs új kérés.
7. Hatóságonként külön rekord (token ideje, sorozatszám, digestek, ellenőrző napló SHA-256-ja). **A két bélyeg közül egy elég az
   egység elfogadásához; kettő a cél** (a 92-rekordos manifestnél is így volt).

## 5. Evidencia-tárolási terv

Az eddigi tulajdonosi döntések (T3: három példány, legalább két független hibatartomány; nyers válasz + láncok + CRL + policy-verzió
saját offline csomagban) szerint. **A felhőtár (B2) javaslat maradt, nincs döntés, nincs fiók — nem feltételezem.**

| Mi | Hol | Megjegyzés |
|---|---|---|
| Nyers válasz (`.tsr`/body), kérés (`.tsq`), token, a küldéskor kiszolgált tanúsítványok, CRL, policy-oldal pillanatképek, ellenőrző napló | **offline csomag** (nem `~/sync`), külön könyvtár: `stamps/commit-evidence-2026-12-XX/<hatóság>/` | a nyers anyag **nem** kerül a repóba (mint a primitives T3-nál) |
| A manifest, a leíró, a ref-pin, a pinek, a `SHA256SUMS`, a preflight-eredmény | a git repóban (már helyi commit; push a felhasználó szava) | ezek nyilvános jellegűek, titkot nem tartalmaznak |
| A bélyeg-rekord (hatóság, token ideje, sorozatszám, digestek, napló SHA-256) | a repóban, a GO-val együtt | |
| Másolatok | 1. helyi munkapéldány, 2. független offline példány (külön adathordozó), 3. egy harmadik, a másik kettőtől független hibatartományban (**helye tulajdonosi döntés, D5**) | minden másolás után **visszaolvasás és újraellenőrzés** (mint a T3 első bélyegnél: copy-readback) |
| Bélyeg utáni próba | a három példányból egyenként visszaállítás és a visszaellenőrzési kapu újrafuttatása | |

Nyitott: a 3. példány helye; a megőrzési idő (a T3 javaslat tíz év, két réteggel — döntetlen); a fiók-/hozzáférési modell.
**Titok nem kerül a csomagba.** A csomag a nyilvános bizonyítékokat tartalmazza: kulcs, token vagy jelszó nincs benne.

## 6. A HOLD tételei (változatlanul)

Külső kérés/kapcsolat bármely hatósághoz · történetmódosítás (amend, rebase, újraaláírás) · új rendszerfunkció (küldő, ellenőrző,
kapu-megvalósítás) · automatikus rotáció · új aláírás- vagy verifikációs formátum · a bizalmi konfiguráció módosítása.
