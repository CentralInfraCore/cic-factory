<!-- SPDX-License-Identifier: CC-BY-NC-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2025-2026 Sinkó Gábor Zoltán / CentralInfraCore -->
# CIC PoC: eltérés felismerése valódi infrastruktúrán

**2026-12-17 · Oracle Cloud · egy virtuális hálózat (VCN)**

## A kérdés

Ha valaki a konzolban, kézzel átír valamit, észreveszi-e a rendszer, meg tudja-e mondani, **mit**, és ezt utólag más is ellenőrizni tudja-e?

## Mit csináltunk

```
aláírt elvárt állapot  →  egy read-only lekérés a valódi OCI-ból  →  összehasonlítás jelentés szerint
                                                                  →  evidencia  →  ellenőrzés hálózat nélkül
```

Az elvárt állapotban a hálózat `env` címkéje `prod`. A tulajdonos a címkét kézzel `drift`-re írta, majd visszaállította.

| Megfigyelés (UTC) | A valódi állapot | A CIC ítélete | Ellenőrzés hálózat nélkül |
|---|---|---|---|
| 19:11 | `env = prod` | **CONFORMANT** (egyezik) | sikeres |
| 19:18 | `env = drift` | **DRIFT** (eltér) | sikeres |
| 19:19 | `env = prod` | **CONFORMANT** (egyezik) | sikeres |

## Mitől több ez, mint egy összehasonlítás

**Megnevezi a mezőt.** Az eltérésnél az ítélet mezőnként szól; a `team` címke, a hálózati címtartományok és a DNS-név `CONFORMANT`, egyetlen mező tér el:

```
$.tags[{key="env"}].value : DRIFT
```

**Bizonyítékot hagy.** A lekérés aláírása egy kulcstárból jön, a kulcs nem exportálható. A futás lezárt csomagja rögzíti, mit kértünk, mit kaptunk, és melyik szabály alapján született az ítélet.

**Utólag ellenőrizhető.** Egy külön program a csomagból, hálózat és szolgáltatói hozzáférés nélkül újraszámolja az eredményt. Próbafutásokon a hivatkozott adat módosítását elutasította.

**Nem nyúl semmihez.** Megfigyelésenként pontosan egy olvasó kérés ment ki. Az eltérés észlelése nem jogosít fel javításra.

## Mit nem mutat (még)

* **Nincs automatikus visszaállítás.** A címkét ember állította vissza; a CIC ebben a bemutatóban nem ír az infrastruktúrába.
* **A bizalmi lánc teszt-aláírókra épül**, nem éles PKI-ra; a tanúsítványok 2026 végén lejárnak.
* **Az evidencia `observed_at` mezője nem valós idő** (a futtatókörnyezet helyettesítő órája); a fenti időpontok a futások nyilvántartásából valók.
* **Az ellenőrző program független folyamat, de ugyanabból a kódbázisból** készült; harmadik fél által írt ellenőrzés még nincs.
* **Egy erőforrás, egy felhő, egy teszt-környezet.** Nem éles rendszer.
* A futtatott jelölt egy **privát, még nem publikált** revízió, ezért a bemutató a nyilvános repókból önmagában nem futtatható újra.
