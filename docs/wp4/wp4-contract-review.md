# WP-4 — Szerződéses review (WP-4a–h)

Pinek: lásd `wp4-capability-matrix.md`. Jelölés: **mért** = ebben a körben futtatott próba (scratch, nem commitolt),
**olvasott** = forrás- vagy doksiolvasás, **nem mért**. SPEC/CODE/WIRED/PROVEN: S/C/W/P.

## 1. Összefoglaló

| Pont | Jelenlegi viselkedés | S | C | W | P | Fő hiány |
|---|---|---|---|---|---|---|
| 4a ADR 0006 | ismétlődő komponensnév elutasítva; `cic-elemid/1` a Formsban sehol | igen | részben | nem | nem | a 60 közös vektor nincs alkalmazva |
| 4b numerikus profil | float/exp/hex elutasítva parse-nál; int64-ig elfogad | igen (Engine) | részben | nem | nem | a ±(2^53−1) határ hiányzik |
| 4c materializáció | mind a 4 valódi séma `not_flat` | igen | nem | nem | nem | kulcsolt lista anyagosítása |
| 4d elemidentitás / PathBinding | útvonal-szintaxis egyezik az Engine-nel; elem-identitás nincs | igen | részben | nem | nem | elemazonosító és kötés |
| 4e authored absence | nincs `authored_absent`; nem írt opcionális mező elutasítva | **nyitott** | nem | nem | nem | **tulajdonosi döntés** |
| 4f expected_keys | séma-ból levezetett, de csak felső szinten | igen | részben | nem | részben | elem-szintű független levezetés |
| 4g provenance | `authored`, `schema_default`; nincs `derived` / `authored_absent` | részben | részben | nem | részben | elnevezés-egyeztetés, 4e függés |
| 4h capability admission | hívói map, hitelesítetlen | részben | nem | nem | nem | WP-1 trust, provider-binding |

## 2. WP-4a — ADR 0006 conformity

- **Mért (Go):** `$.tags[{key="a",key="b"}].value` → `PATH_DUPLICATE_COMPONENT`. A Rust forrás ugyanazt a kódot adja
  (`rust/src/pathtext.rs:157`, olvasott; a Rust nem futott).
- **Mért (Go):** a komponensnév kis/nagybetű-pontos: `Key` és `key` két külön név, ezért `{key="a",Key="b"}` elfogadott. Ez
  összhangban van az Engine „member names are case-exact" viselkedésével (a valódi Engine `Name`-et `E_REQUEST_INVALID`-dal
  utasította el, ugyanezen a PR-on). **Az Engine `cic-elemid/1` kezelése a kis/nagybetűs eltérő komponensnévre nem mért.**
- **Mért (Go):** `FormatPath(ParsePath(x))` a `$.tags[{key="a"}].value` alakon körbeér (roundtrip), az Engine
  megfigyelési útvonal-szintaxisával azonos szövegre.
- **Hiány:** a `cic-elemid` *azonosító* a Forms fáján nem fordul elő (mért `grep`, c183e76), és az Engine 60 vektora nem volt
  alkalmazva.
- **JAVÍTÁS (2026-11-30, a korábbi állításom téves volt):** a Formsnak **van** elemidentitása (`PathOf` / `identify`,
  `go/listitem.go`; `path_of`, `rust/src/listitem.rs`), a WP-4a ezért a 60 vektor ellenük futtatása. **Mért: 52 a 60-ból
  egyezett.** Négy vektor (N15–N18) valódi hibát mutatott, és a két oldal eltérően hibázott: kódolhatatlan kulcsnévnél (üres,
  vezérlőkarakter) a Go `""`-t, a Rust `"$"`-t adott hiba nélkül, két elem azonos identitást kapott. Javítva a **Forms #175**
  draft PR-ban; utána 56 egyezik, 4 dokumentált eltérés (N07, N08, N13: a Forms parse korábban, más kóddal utasít el; N12:
  a 2^53 profilhatár, WP-4b). A harness tud bukni: a javítás nélkül az N15–N18 mindkét oldalon piros.

## 3. WP-4c — mért anyagosítás a két valódi sémán

Próba: `CompileSchema` (grammar `cic-primitives-73ae469-6a188078`, surface `config_surface`) majd `MaterializeFlat` egy
`cidr_block: 10.0.0.0/16` dokumentummal és minden deklarált mezőre `implemented` capability-vel. Mind a 4 fájl fordul.

| Séma | `MaterializeFlat` |
|---|---|
| general network-space | `not materialized: not_flat (secondary_cidr_blocks)` |
| general subnet | `not materialized: not_flat (tags)` |
| oracle-cloud network-space | `not materialized: not_flat (secondary_cidr_blocks)` |
| oracle-cloud subnet | `not materialized: not_flat (tags)` |

A `MaterializeFlat` fail-closed elutasítása szándékos (ADR 0014), nem hiba. A híd itt szakad meg: a modell és a séma létezik, a
kulcsolt lista anyagosításának implementációja nincs (concept/scaffold határ: a szerződés dokumentált, kód nincs).

## 4. WP-4b — numerikus profil

- **Mért (Go parse):** `9007199254740991` → Int; `9007199254740992` → Int (**elfogadva**); `9223372036854775807` → Int;
  `9223372036854775808` → `UNSUPPORTED_SYNTAX`; `1.5`, `1e3`, `0x10` → `UNSUPPORTED_SYNTAX`; `-9007199254740992` → Int.
  Rust: `i64` parse (olvasott, `rust/src/parse.rs:725`).
- **Következmény:** a `±2^53` és `±(2^63−1)` közötti egész a Formson átmegy, az Engine viszont `E_NUMERIC_PROFILE`-lal utasítja
  el (a Relay valódi-Engine tesztje ezt a `9007199254740992` értéken méri). Forms és Engine ezen a tartományon eltér.
- A float/exponenciális/hex elutasítás már a Forms parse-ban megvan, tehát a profil e része nem új.
- **Javasolt belépési pont:** a Forms általános számmodellje (int64) érintetlen marad; a profil a materializáció belépési
  pontján, opcionális profil-paraméterként ellenőriz, az eredeti szám-tokenből, a már parse-olt `Int` helyett nem
  információvesztő módon (az `Int` az eredeti szövegből pontosan jön, a határ-összehasonlítás veszteségmentes).
- **Közös vektorok:** határ ±(2^53−1) elfogadva, ±2^53 elutasítva, `int64` max, int64 túli, float, exp, hex.

## 5. WP-4d — elemidentitás és PathBinding

- Az Engine elemidentitása a kanonikus ADR 0006 szelektorszöveg; a Forms `PathOf` ugyanazt állítja elő (a 60 vektorból 56
  egyezik, lásd 2. pont; összetett kulcs, escape-elt komponens, hiányzó/hibás kulcs és duplikátum ebben benne van).
- Sorrend-invariancia: a harness minden vektort minden permutáción futtat Go-ban és Rustban is, mért.
- **Még hiányzik:** a `PathOf` a dokumentum egy *pozíciójára* ad utat; a kulcsolt lista **anyagosítása** (WP-4c) ezt nem használja.

## 6. WP-4e — authored absence

- Az Engine `docs/MATERIALIZATION-SPEC.md` (kb. 335–461. sor) **kimondja**, hogy az `authored-absent` reprezentációja külön,
  nyitott döntés, és hogy nem azonos az authored literál `null`-lal. Tehát a SPEC itt **nyitott**.
- A Formsban az `authored_absent` kifejezés sehol nem fordul elő (mért `grep`). A `MaterializeFlat` a nem írt, default nélküli
  opcionális mezőt `omitted_optional`-lel elutasítja (`go/materialize.go`, olvasott).
- **Következmény:** a két objektumban 9 opcionális, default nélküli config-mező van (network-space 6, subnet 3); egy átlagos dokumentum anyagosítása e döntés
  nélkül nem lehetséges.
- Kategóriák a szerződéshez (javaslat, nem döntés): authored value / authored_absent / explicit null / undeclared field /
  observed_absent / unobserved. Az Engine coverage-tengelyén az `observed_absent` és `unobserved` már létezik; az
  `authored_absent` nem tiltás és nem törlési szándék.

## 7. WP-4f — expected_keys

- A Forms az `ExpectedKeys`-t a **sémából** olvassa, nem a felépített mezőkből (`go/materialize.go`, olvasott), így az elveszett
  mezőt nem veszti el kétszer. Csak a **felső szintű** deklarált nevekre igaz.
- Az Engine `MaterializedObject::try_new` pontosan az `expected_keys` halmazt követeli meg (nem részhalmaz, nem bővebb).
- **Hiány:** kulcsolt listánál az elemek elvárt halmaza a kezelési szándékból (authored elemek) vezetendő le, nem a kimenetből.
  Ennek mechanizmusa nincs.
- **Kötelező ellenpróba (acceptance):** elem vagy mező kivétele a materializált kimenetből → elutasítás, nem hamis teljesség.

## 8. WP-4g — provenance

- Forms: `authored`, `schema_default` (`go/materialize.go`). Engine spec: `authored`, `schema_default`, `derived`.
- **Elnevezés:** a jobspec `default-injected` megnevezése megfelel a kódban élő `schema_default`-nak. A szerződésben egy név
  maradjon (javaslat: a kódban élő `schema_default`); ez tulajdonosi pontosítás.
- A provenance a projekció része, így az `output_digest`-be kerül (olvasott), az azonos értékű, eltérő eredetű mező
  különbsége nem vész el. Ez a **Forms-korpuszban** igazolt; Engine-nel együtt nem mért.
- `derived`: a két PoC-sémában az intent-oldalon nincs (a származtatott mezők state-oldaliak). `authored_absent`: 4e-től függ.

## 9. WP-4h — capability admission

- A Forms `MaterializeFlat` a capability-t **hívói mapként** kapja, és a kód maga mondja ki, hogy a digest „nem állítja", hogy a
  hívó jogosult az értékre (`go/materialize.go`, olvasott). Hitelesítés, artifact-kötés, provider- és scope-ellenőrzés nincs.
- **Névütközés:** a registry sémák `capability:` attribútuma (`tagging`, `ipv6`, `dns_label`, `secondary_cidr`, `dns_toggles`)
  feature-jelölő; az Engine `capability` enumja `implemented` / `not_implemented` / `deprecated`. A kettő nem azonos; az Engine
  enumját nem szabad bővíteni.
- A hitelesített `not_implemented` (provider-binding igazolja) és az ellenőrizetlen capability külön állapot; az utóbbi
  admission REFUSE.
- **Függés:** WP-1 trust és registry admission; a Forms `docs/P5-ADMISSION-CONTRACT.md` létezik, **ebben a körben nem
  olvastam végig**, a kapcsolatát a WP-4h-hoz külön ellenőrizni kell.

## 10. Amit ez a review nem állít

Nem futott a Forms Rust tesztcsomag és a Forms teljes Go csomag; a Go próbák egy `git archive` másolaton, scratch fájlokkal
futottak, a Forms-repóba nem került semmi. Az Engine-oldali elemidentitás-vektorok Forms elleni futtatása nem történt meg.
