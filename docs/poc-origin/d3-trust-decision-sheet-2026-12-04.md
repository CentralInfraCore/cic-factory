<!-- SPDX-License-Identifier: CC-BY-NC-SA-4.0 -->
# D3 (P0): bizalmi horgony, jogosultság, idő — tulajdonosi döntési lap — 2026-12-04

**Státusz: döntésre előkészítve.** Horgonyt és aláírói jogosultságot ez a lap nem választ. Alapja a Forms `docs/P5-TRUST-MODEL-PLAN.md` (T1–T8, `main` `c183e76`) és a `cic-primitives` `docs/t3-expiry-risk-assessment` ága (`6761d78`, a `devel`-be **nincs** befogadva).

## 1. Határidők (2026-12-04-hez képest)

| Dátum (UTC) | Mi | Állapot |
|---|---|---|
| 2026-11-30 | az időbélyegzés megerősített célnapja (Q3) | **elmúlt, nem történt meg** |
| 2026-12-15 | belső végső határnap (Q3) | **11 nap** |
| 2026-12-31 13:22:39 | CIC Source CA vége; 13:22:46 Developer CA, 13:22:59 fejlesztői tanúsítvány, 23:59:59 Root | **26–27 nap** |

## 2. Két külön probléma

| | T3 — időbizonyíték | CA rollover (T6) |
|---|---|---|
| Kérdés | bizonyítható-e, hogy a **meglévő** aláírások a lejárat előtt léteztek | lehet-e 2027-től **új** release-t és commitot aláírni |
| Ha elmarad | a lejárat előtti létezés utólag **nem pótolható** | az aláírás leáll; a rollover későn is elvégezhető, kieséssel |
| Egyik pótolja a másikat? | nem | nem: új lánc a régi aláírások idejét nem igazolja |

## 3. T3: hol tart

A tulajdonos 2026-11-23-án megerősítette a Q1a, Q1b, Q2, Q3, Q6 és Q6a (**staged**) döntéseket. Az előfeltétel-rekordban 26 feltételből 5 ellenőrzött, 21 nyitott; `execution_go: null`. 92 rekordnak nincs külső időbizonyítéka (90 `cic-schema-registry`, 2 `cic-yang`).

A végrehajtás **előtt** nyitott feltételek (staged rendben):

| Feltétel | Mi kell | Kitől |
|---|---|---|
| C-Q1a-1 | a kanonikus manifest szerződés elfogadása | tulajdonos |
| C-Q2-3 | DigiCert felhasználási feltételek és engedély | kutatás, tulajdonosi elfogadás |
| C-Q2-4, -5, -6 | GlobalSign RFC 3161, lánc és horgony, feltételek és hozzáférés | kutatás, fiók |
| C-Q2-7 | a két TSA szervezeti függetlensége | kutatás |
| C-Q3-1 | a végrehajtó megnevezése | **tulajdonos** |
| C-Q6-1, -2 | két tárolási hely létrehozva, próbacsomag visszaolvasva | **tulajdonos** (fiók, fizetés: D-S3a, D-S3b, D-S10, D-GO) |
| C-Q6-5 | őrzés és hozzáférés dokumentálva, utód | **tulajdonos** |

**A kockázat:** a nyitott pontok súlya a fiókoknál és a megnevezéseknél van, nem a kódnál. A 2026-12-15-i határnap a jelenlegi feltételekkel veszélyben van.

### Döntések T3-hoz

| # | Kérdés | Lehetőségek és következmény |
|---|---|---|
| D3-1 | új ütemezés a lejárt célnap helyett | új célnap 12-15 előtt, vagy a Q3 módosítása |
| D3-2 | marad-e a staged rend minden előfeltétele | **(a)** marad: a legerősebb, a fiókoktól függ. **(b)** elsőként egy szűk bélyegzés ugyanarra a manifest-digestre a már kipróbált szolgáltatóval, helyi és offline példánnyal; a két független TSA és a tárolás utána pótlandó. Ez a megerősített Q2/Q6 feltételek **módosítása**, és a (b) bélyeg önmagában nem teljesíti a végállapotot. A C-Q2-3 (felhasználási engedély) ebben az esetben is nyitott kérdés |
| D3-3 | ki hajtja végre | megnevezés |
| D3-4 | a `docs/t3-expiry-risk-assessment` ág befogadása | PR a `devel`-be; ma a döntések rekordja nincs befogadott ágon |

Ajánlás: **D3-2 (b) tartalékként most engedélyezve, (a) cél marad.** A bélyeg csak digestet küld ki, a lejárat után viszont semmi nem pótolja.

## 4. Horgony és jogosultság (T1, T2, T5) — nincs ajánlott személy vagy kulcs

| # | Döntendő | Amit a döntésnek rögzítenie kell |
|---|---|---|
| T1 | melyik root a horgony, hol él a pin, ki módosíthatja | ujjlenyomat; ablak; állapot (`current` / `historical` / `withdrawn`); a kiadásban hordozott root **nem** horgony |
| T2 | ki írhat alá release-t, ki ellenjegyezhet; kell-e mindkettő, különbözniük kell-e | identitás = tanúsítvány subject és kulcs-ujjlenyomat; érvényességi ablak. A mai fejlesztői tanúsítványban nincs release-aláírási cél: a jogosultság csak ebből a policyból jöhet |
| T5 | visszavonás | nincs CRL- vagy AIA-pont a láncban; lehetőség: kimondottan nincs, pinelt CRL, vagy policy-beli visszavonás dátummal |

A Forms terv javaslata (nem döntés): T2-ben mindkét aláírás kötelező, engedélylistáról, különböző identitással; T5-ben legalább policy-beli visszavonás.

## 5. Időszabály (T4, T7) és rollover (T6, T8)

| # | Döntendő | A Forms terv javaslata |
|---|---|---|
| T4 | az új rekordok tartós időforrása | a szolgáltatás írja alá az időt is (séma és szolgáltatás egy egységben) |
| T7 | a régebbi release-ek ellenőrizhetősége | a T3 manifest már lefedi a nyitott rekordokat; a három lejárt sablon-release a Q1b szerint történeti bizonyíték |
| T6 | rollover: új lánc, átfedés, kell-e utódlási nyilatkozat | az új láncnak a régi vége előtt kell élnie; a verifier több horgonyt kezeljen ablakkal |
| T8 | hol él a policy és az as-of verifier | verifier a `cic-primitives`-ben, a policy fájl a tulajdonosé |

A rollover a Vault-aláírt commitokat is érinti: ugyanaz a Developer CA lánc, 2026-12-31 13:22:46 UTC tényleges lejárattal.

## 6. Mi blokkolja a PoC-ot

| PoC-lépés | Szükséges döntés |
|---|---|
| ORIGIN-4, ORIGIN-1 | egyik sem |
| ORIGIN-3 | T1, T2, T5; az időszabály (a verifier addig „now” módban csak 2026-12-31-ig fogad el) |
| ORIGIN-2 | az ORIGIN-3 eredménye |
| 2027 utáni ellenőrizhetőség | T3, T6, as-of verifier |
