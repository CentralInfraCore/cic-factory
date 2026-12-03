# WP-4 #1 — `authored_absent`: az explicit szintaxis (döntési előterjesztés)

Állapot: 2026-12-02. A kérdés nyitott; ez az előterjesztés nem dönt. Lezárt és itt nem újranyitott: az `authored_absent`
nem tiltás, nem törlési szándék, nem explicit `null`, nem `observed_absent`; egy opcionális mező puszta kihagyása **nem**
alakul `authored_absent`-té (kihagyás = „nem deklarált").

## Mérés

Valódi séma: `registry-network-space` `config_surface` (cic-schema-registry `6db77d4`, a Forms pinje). Valódi eszköz: Forms
`Parse` + `Validate` (Go, `cic-primitive-forms` fej `897d2f1`). Kilenc opcionális, default nélküli mező van a két PoC-objektumban; a
példák a `network-space` `dns_label` (skalár string) és `tags` (kulcsolt lista) mezőit használják. Mindegyik dokumentum a kötelező
`cidr_block: 10.0.0.0/16` sort is tartalmazza.

| # | Dokumentum (részlet) | Ma a Forms eredménye (MÉRT) |
|---|---|---|
| A | `dns_label` kihagyva | érvényes, nincs violation |
| B | `dns_label: null` | `NULL_NOT_ALLOWED@$.dns_label` |
| C | `dns_label: {absent: true}` | `MAP_AT_SCALAR_POSITION@$.dns_label` |
| D | `tags: {absent: true}` | `UNSUPPORTED_SYNTAX` (mapping, ahol lista van deklarálva) |
| E | `tags: []` | érvényes (deklaráltan üres lista) |
| F | `tags: null` | `NULL_NOT_ALLOWED@$.tags` |
| G | `authored_absent: [dns_label]` (dokumentum-szint) | `UNKNOWN_FIELD@$.authored_absent` |
| H | `dns_label: ""` | érvényes (üres string) |

Következtetés a mérésből: **semmilyen jelölő nem fejezhető ki ma** hibamentesen. Az E és H érvényes, de ez *üres érték*, nem
*hiány*: a „nincs címke" és a „deklaráltan üres címkelista" két külön állítás, és egyiket sem szabad a másikba olvasni.

## Opciók

| Opció | Szintaxis | Mit igényel | Ütközés |
|---|---|---|---|
| 1 mező-szintű jelölő | `dns_label: {absent: true}` | a Forms validátor és a grammar új, **típusfüggetlen** formát ismer fel skalár és lista pozícióban is (C és D ma két különböző hibát ad) | a mező-szintű map az Access-atom kulcskészletével (`value`, `access`, `modify`, `inherit`, …) ütközhet; a jelölőt el kell választani |
| 2 dokumentum-szintű lista | `authored_absent: [dns_label, tags]` | a Forms egy fenntartott, nem-séma kulcsot kezel (ma `UNKNOWN_FIELD`); az `expected_keys` levezetése egyszerű | a fenntartott név a sémák számára tiltott lesz; egy jövőbeli, ilyen nevű séma-mező ütközik |
| 3 explicit `null` | `dns_label: null` | — | **kizárt**: a lezárt döntés szerint a `null` nem `authored_absent` |
| 4 üres érték | `""` vagy `[]` | — | **kizárt**: értékállítás, nem hiány |
| 5 Access-atom kulcs | a mező Access-burkában | a `cic-primitives` Access atom bővítése, azaz új primitives-kiadás | **nem mértem**; a hatás a registry release-ekre (HOLD) is kiterjedhet |

A séma `capability:` attribútumához és az aláírt registry-release-ekhez egyik opció 1–2 sem nyúl; az 5. igen.

## Következmények, amelyek bármelyik opciónál érvényesek

- Az `expected_keys` nem származhat a séma összes deklarált nevéből, hanem: *kötelező + írt + defaultolt + explicit hiány*. Az
  Engine `try_new` pontos halmazt követel; a hiány külön állapotként (nem érték) való átvitele az Engine specjében nyitott (UNVERIFIED).
- Kötelező mezőre `authored_absent` nem állítható (javasolt hiba, nem mért).
- Egy kulcsolt lista **eleme** nem lehet `authored_absent` a PoC-ban (nincs rá szükség; az elemidentitás ADR 0006 szerinti).

## A tulajdonosi döntés kérdései

1. A jelölő hordozója: **mező-szintű** (1) vagy **dokumentum-szintű** (2)?
2. Fenntartott név (2. opciónál `authored_absent`) vagy jelölő-kulcs (1. opciónál `absent`): jóváhagyod, hogy a séma-szerzők ezt
   nem deklarálhatják?
3. Kötelező mezőre tiltott-e a jelölő (javaslat: igen, `refused`)?

**Javaslat (nem mért, ítélet):** a 2. opció. Egy helyen olvasható és auditálható, nem függ a mező típusától (C és D ma két
külön hibát ad), és nem érinti az Access-atomot. Ára: a jelölő távol van a mezőtől, és a fenntartott név tiltott lesz.
