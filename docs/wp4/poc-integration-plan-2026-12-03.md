# PoC integrációs terv: Forms → Relay → Engine és Oracle → Relay → ProofTrace

Állapot: 2026-12-03. **Terv, nem végrehajtott munka.** A kiinduló hiányokat lásd `wp6-evidence-wire-v2-gap-analysis.md`. Valódi OCI-végrehajtás nem engedélyezett; az Oracle-oldal rögzített/mock válaszokkal fut. A HOLD-lista és a Baseline 01 változatlan.

## 1. Közös, SHA-pinelt verziókészlet

Egy fájl (`poc-versions.env`, a Relay `scripts/poc-baseline.env` mintájára), amelyet minden él mérése beolvas, és a mérés kimenete visszaírja:

| Komponens | Pin (2026-12-03) |
|---|---|
| cic-primitive-forms | #180 `ef034e4` (nincs mergelve; a mérés az ág fejére pinel) |
| cic-primitive-engine | `109d3e2b57b7b21bef3c5e29e2f2335e422b9860` (integrációs head `fd11d8f`) |
| CIC_Relay | #241 `592bd2a` (`ENGINE_COMMIT` `109d3e2`) |
| cic-primitives | `73ae4692f0680a31` |
| cic-schema-registry | `6db77d4dca4ce3af` |
| cic-factory | #100 `a624f49` |

Szabály: egy mérés csak akkor érvényes, ha a kimenet minden pinet tartalmaz és a futás checkoutja megegyezik vele (`git rev-parse HEAD` a kimenetben). Eltérő headeken mért eredmények nem összegezhetők.

## 2. Élek és sorrend

| Él | Tartalom | Előfeltétel | Állapot ma |
|---|---|---|---|
| E1 | Forms objektum+receipt → Engine receipt-verifier és eval | – | részben mért: L2-kapu a #180-ban (könyvtár-szint); az eval CLI-n át a kulcsolt objektum nincs |
| E2 | Forms → Relay: a Relay beolvassa az objektumot és a receiptet, és kérést épít | G7; ADR a hídról | nincs kód |
| E3 | Relay → Engine: `pkg/enginecli` bekötése a futásidőbe | G5, G1/G2 döntés | scaffold (nincs nem-teszt importáló) |
| E4 | Oracle (rögzített válasz) → Relay `observation`/`realization` | – | komponensként implemented |
| E5 | Engine verdikt → Relay → ProofTrace | G6 felmérés | nem vizsgált |

Sorrend: **E1 (eval CLI-n át) → E4 → E3 → E2 → E5.** E2 és E3 a G1/G2 tulajdonosi döntésre vár; E1 és E4 azonnal indítható.

## 3. Lépések és elfogadási kapu

1. **P0 — verziókészlet-fájl és mérőkeret.** Egy szkript, amely a pineket checkoutolja, kiírja a HEAD-eket, és egy JSON-eredményt ad (él, eset, várt, kapott, pin-halmaz). Kapu: a futás ismételhető tiszta klónból.
2. **P1 — E1 az eval CLI-n.** A 7 elfogadott kulcsolt eset kérése protocol 2 formára képezve (a leképezés dokumentált és vizsgált: az objektum-kulcsok ADR 0006 útvonalakká alakítása). Kapu: a verdikt `CONFORMANT` a pozitív, `DRIFT` az eltérő megfigyelésre; minden negatívnál a kérés mutációja mért (a kimenet eltér a valóditól).
3. **P2 — E4.** A Relay `observation` a rögzített Oracle-válaszokon (`vcn-v1` fixture), az azonosság-ellenőrzés (`realization`) negatívjaival.
4. **P3 — E3.** A `pkg/enginecli` Client bekötése egy futásidejű úton, a tényleges `cic-primitive-eval` bináris ellen (a #241 pinjén). Kapu: a hiányzó `CIC_ENGINE_BIN` FAIL, nem SKIP (mint a Forms L2-kapuban).
5. **P4 — E2.** Csak a G1/G2 döntés után: a híd szerződése (mit kötünk a kéréshez: `intent_receipt`), majd implementáció.
6. **P5 — E5.** A G6 felmérés eredménye szerint.

## 4. A következő mérés: összekapcsolt élek

Az eddigi mérések izolált komponensek (egy repo egy kapuja). A következő mérés **élenként, a valódi fogyasztói határon** fut, és a negatívok a határ túloldalán fogalmazódnak meg:

| Mérés | Pozitív | Negatív (mindegyiknél: mért, hogy a kimenet eltér a valóditól) |
|---|---|---|
| M-E1 | a 7 eset objektum+receipt+eval, egy pin-halmazon | idegen receipt; idegen evidence; módosított objektum-kulcs; hiányzó elem; üres vs kihagyott lista (mért azonosság) |
| M-E4 | rögzített Oracle-válasz → elfogadott állapot | idegen azonosság; idegen scope; hiányzó `resource_id` |
| M-E3 | a Relay kliense a valódi Engine-en | az Engine-válasz egy tagjának átírása (a Relay `realengine_v2_binding_test.go` mintájára); replay másik kérés válaszával |
| M-LÁNC | egy verdiktből kikereshető az objektum-, receipt-, evidence-, megfigyelés- és séma-digest | bármely digest hiánya vagy eltérése |

Az M-LÁNC ma nem futtatható (G2: a verdikt nem hordozza az objektum-/receipt-digestet); ez a mérés dokumentálja a hiányt, és a G2 döntés után zöldülhet.

## 5. Döntések és kockázat
- Tulajdonosi: G1/G2 (Wire V2 forma és kötés), G3 (evidence hordozó), G4 (üres lista).
- Kockázat: a #180 nincs mergelve, ezért a pin egy PR-ág feje; a merge után a pin újramérendő.
- Kockázat: a Relay-oldali él (E2/E3) új kód; a mutációs és docgate kapuk a Relay szabályai szerint.
