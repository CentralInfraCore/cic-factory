# Backlog: a két registry-verifier eltérő lejáratkezelése (2026-12-27)

**Backlog-tétel, nem feladat ebben a körben. Nem implementálok verifikációs architektúrát, "as of" módot, kivételt vagy
automatikus rotációt; a bizalmi konfiguráció HOLD.**

## Megfigyelés (mért, 2026-12-27, izolált környezet, rögzített folyamat-óra; a gazdagép órája nem változott)

| Verifier | Lejárat után (óra 2027-01-02) | Hogyan kezeli az időt |
|---|---|---|
| cic-schema-registry `verify_release_signature` (`origin/main` `0bd728f44541`) | **89/90 elfogad** (a 90. külön borítékú) | nem olvassa az órát; ellenőrzi az ECDSA-aláírást és hogy a beágyazott tanúsítványt a beágyazott root írta alá |
| cic-primitives `compiler.py verify-release` (`primitives/@v0.2.0`) | **elutasít**: `Certificate not valid: 2026-03-20 → 2026-12-31` | a tanúsítvány érvényességét a (mindenkori) órával veti össze; nincs "as of" mód |

Ugyanaz a fájl (`cic-primitives.v0.2.0-src2026.yaml`) ma mindkét irányból értelmezhető: a primitives-eszköz a pinelt root ellen
rendben (ma), lejárat után elutasít; a registry-verifier ezt a fájlt eleve külön borítékként nem ellenőrzi.

## Miért tétel

- Ugyanarra az aláírásra a két eszköz lejárat után ellentétes választ ad: a registry a lejárat után is "rendben", a
  primitives "nem".
- A registry-verifier nem fogja jelezni a lejárt lánccal aláírt rekordot; a lejárat a registryben nem véd.
- Egyik sem tud "ekkor érvényes volt" választ adni független időbizonyíték alapján (az inventory szerint nincs "as of" mód).

## Nyitott kérdések (tulajdonosi döntés, külön GO)

1. Melyik viselkedés a kívánt a registryben: lejárat-tudatos, vagy szándékosan idő-agnosztikus (és akkor ezt ki kell mondani)?
2. Kell-e közös, dokumentált szemantika ("érvényes-e *most*" vs "érvényes volt-e *akkor*, bélyeg alapján")?
3. A 90. (másik borítékú) fájl hova tartozik ellenőrzés szempontjából.

## Határ

Nem része: kód, teszt, konfiguráció, pin vagy gyökér módosítása; automatikus rotáció; új aláírásformátum.
Referencia: `docs/pki-rotacio-2027-utoellenorzes-2026-12-27.md` 2. és 5. pont.
