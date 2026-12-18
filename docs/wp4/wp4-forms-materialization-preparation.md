# WP-4 — Forms Materialization Preparation (jobspec)

Forrás: a tulajdonos 2026-11-30-i utasítása (szó szerint mentve a session-ből). Állapot: előkészítés GO; implementáció,
production-pin migráció és merge HOLD az összevont review lezárásáig.

## 0. Authorization

A WP-4 dokumentációs, mérési és szerződéses előkészítése GO. Implementáció, production-pin migráció és merge HOLD az összevont
review lezárásáig. Repository: CentralInfraCore/cic-primitive-forms. A tényleges checkout branchét és pontos commitját a munka
megkezdése előtt rögzíteni kell; main alap nem feltételezhető automatikusan.

## 1. Scope

Az első teljes megfigyelési PoC objektumköre: network-space, subnet. A network-interface külön munkacsomag. A cél a két valódi
séma alapján előállított Forms-kimenet és az Engine Protocol 2 közötti szemantikai szerződés. A teljes általános Forms motor
implementációja nem része.

- **WP-4a ADR 0006 conformity**: ismétlődő kulcskomponens-nevek kezelése; szükséges Forms-korrekciók (Go, Rust). Acceptance:
  ismétlődő komponensnév elutasítása; a cic-elemid/1 közös vektorainak alkalmazása; canonical selector paritás; strict parse és
  format roundtrip; legacy regresszió.
- **WP-4b Numeric profile**: cic-poc-numeric/1 (string; boolean; egész ±(2^53−1)). Decimal, float64, exponenciális és decimális
  literál, tartományon kívüli egész elutasítandó; a validáció az eredeti tokenen, információvesztő konverzió előtt. A Forms
  általános számmodelljét nem szűkíteni. Belépési pontok és közös Go–Rust–Engine vektorok meghatározása.
- **WP-4c Materialization**: képességmátrix a két tényleges sémából: scalar, composite, keyed list, ordered list, set, nested
  collection, optional field, default, derived value. Képességenként: PoC-ban szükséges-e; jelenlegi támogatás; hiányzó
  implementáció; normatív szerződés; acceptance feltétel. Nem támogatott forma fail-closed. A MaterializeFlat megkerülése
  Relay-oldali újraimplementálással nem engedélyezett.
- **WP-4d Element identity és PathBinding**: a teljes ADR 0006 útvonalnyelvtan a normatív alap; elemidentitás = cic-elemid/1.
  Acceptance: Forms–Engine azonos elemidentitás; egyértelmű elem-útvonalkötés; kulcsolt lista sorrendfüggetlensége; duplikált
  identitás elutasítása; összetett kulcs és escape-elt komponensek; hiányzó vagy hibás kulcs elutasítása.
- **WP-4e Authored absence**: a deklarált hiány reprezentációja; külön: authored value, authored_absent, explicit null,
  undeclared field, observed_absent, unobserved. Az authored_absent nem tiltás és nem törlési szándék; új döntési szemantika
  nem vezethető be a materialization rétegben.
- **WP-4f Expected keys**: az expected_keys halmaz független levezetése (séma, kezelési szándék, elfogadott capability). A
  teljesség nem épülhet kizárólag a materializált kimenetre. Kötelező ellenpróba: elvárt elem/mező eltávolítása a kimenetből
  nem eredményezhet hamis teljességet.
- **WP-4g Provenance**: authored, default-injected, derived, authored_absent reprezentációja; azonos értékű, eltérő eredetű
  mezők provenance-e nem veszhet el; a két PoC-sémához nem szükséges funkciók külön jelölendők.
- **WP-4h Capability admission**: a capability nem önkényes hívói map; kötődik hitelesített provider-binding artifacthoz, pontos
  schema artifact-identitáshoz, providerhez, scope-hoz, applicability döntéshez. Unverified capability: admission REFUSE. A
  hitelesített not_implemented és az ellenőrizetlen capability külön fogalom. Az Engine capability enumját nem bővíteni. A WP-1
  trust és registry admission függőségeket explicit jelölni.
- **WP-4i Acceptance design**: pozitív és negatív vektorok a két valódi registry-sémára; az integrációs acceptance tényleges
  Forms-kimenetet használ (kézzel írt Engine-fixture nem helyettesíti); a Go és Rust Forms közös normatív vektorokon; megjelölni,
  mely feltételek függenek a WP-6 gazdag Wire V2 evidence-szerződésétől.

## 2. Deliverables

wp4-capability-matrix.md, wp4-contract-review.md, wp4-acceptance-plan.md, wp4-dependency-matrix.md,
wp4-implementation-jobspec.md. Tartalmazzák: pontos repository-pineket; érintett forrásfájlokat; normatív szerződéseket; mért
jelenlegi viselkedést; pozitív és negatív eseteket; SPEC / CODE / WIRED / PROVEN állapotot; minimális implementációs
munkacsomagokat; blokkoló tényezőket; a WP-6-nak átadandó evidence-fajtákat; tulajdonosi döntést igénylő kérdéseket.

## 3. Completion

Egyetlen összevont WP-4 review-csomag. Új általános numerikus, canonicalization vagy registry audit nem indítandó.

## 4. Restrictions

Main/devel merge, éles aláírás, countersign, release, Forms production-pin migráció, valódi OCI és production aktiválás HOLD.
A gazdag Wire V2 végleges freeze HOLD. A Baseline 01, annak tarballja és tagjei változatlanok.
