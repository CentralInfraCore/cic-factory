# Backlog: a merkle-ci trust bundle még a 2026-os SGZ-kulcsot engedélyezi (2026-12-27)

**Backlog-tétel. A bizalmi konfiguráció módosítása HOLD; nem lazítottam és nem módosítottam semmilyen trust policy-t.**

## Megfigyelés (a felhasználó jelzése egy másik munkamenetből; a kulcs-adatok az én mérésemmel egyeznek)

- A normál pre-push ellenőrzés **helyesen elutasította** egy helyi, nem pusholt commit (`8e7e98765211c1e06216bcb91974f15cdf687035`) aláírását:
  az aláírókulcs SPKI-digestje `3f02…`, a merkle-ci trust bundle engedélyezett kulcsáé `da48…`.
- A push nem változtatta meg a remote ágat, ezért PR és hosted CI még nincs.
- **Egyezés a rotáció mérésével:** `3f02dbaf9970b3ec…` = az **új, 2027-es SGZ-kulcs** SPKI-ja; `da48ac551665…` = a **régi, 2026-os SGZ-kulcs** SPKI-ja
  (`pki-rotacio-2027-utoellenorzes-2026-12-27.md`). A bundle tehát a lejáró kulcsot pineli.
- Nem találtam meg a commitot és a bundle-t a helyben elérhető `CIC-Relay` és `_wt/relay-*` munkafákban; az állítás forrása a másik munkamenet.

## Következmény

Minden, a 2027-es SGZ-kulccsal aláírt commit (a rotáció óta mind, beleértve a workdir helyi commitjait is) elbukik azon a pre-push/CI kapun, amely
ezt a bundle-t használja, amíg a bundle a 2027-es kulcsot nem engedélyezi. Ez **szándékos fail-closed viselkedés**, nem hiba.

## Nyitott (tulajdonosi döntés, külön GO)

1. Mely repók/kapuk pinelik a 2026-os SGZ-kulcsot (a merkle-ci bundle mellett: a `CIC_Relay` beágyazott pinjei, a registry beágyazott root-ja — lásd a korábbi trust-config HOLD tételeket).
2. A bundle bővítése a 2027-es kulccsal (átmeneti időszakban mindkettő), vagy csere; mindkettő trust-konfiguráció-módosítás.
3. Hogyan kezeljük a 2026 végi, 2026-os kulccsal aláírt commitokat a lejárat után (lásd a registry-verifier lejáratkezelési backlog-tételt).

**Nem része:** a bundle vagy bármely pin módosítása, az ellenőrzés kikapcsolása, automatikus kulcs-felvétel.
