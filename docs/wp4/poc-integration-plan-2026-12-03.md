# PoC integrációs terv: Forms → Relay → Engine és Oracle → Relay → ProofTrace

Állapot: 2026-12-03. **Terv, nem végrehajtott munka.** A kiinduló hiányokat lásd `wp6-evidence-wire-v2-gap-analysis.md`. Valódi OCI-végrehajtás nem engedélyezett; az Oracle-oldal rögzített/mock válaszokkal fut. A HOLD-lista és a Baseline 01 változatlan.

## 1. Közös, SHA-pinelt verziókészlet (pin-manifest)

Egy fájl (`poc-versions.env`, a Relay `scripts/poc-baseline.env` mintájára); minden él mérése beolvassa, ellenőrzi a checkoutot (`git rev-parse HEAD` == pin), és a kimenetbe visszaírja. **Minden tényleges résztvevő szerepel, az Oracle is, teljes SHA-val.**

| Komponens | Teljes commit SHA (2026-12-03) | Megjegyzés |
|---|---|---|
| cic-primitive-forms | `ef034e4161ee5992dc0e9d895cc194ce988f5017` | #180 feje, nincs mergelve |
| cic-primitive-engine | `109d3e2b57b7b21bef3c5e29e2f2335e422b9860` | kód; az integrációs head `fd11d8f5cebb935449f2343e1cac2b98e3895df7` csak doksiban tér el |
| CIC_Relay | `592bd2a436173094db7760d8986fc9ada2e21255` | #241 feje (`ENGINE_COMMIT` = az Engine kód-SHA) |
| cic-module-oracle-cloud | `ae3c96237839c9fd06649c918a2194a79ebd8cb1` | `devel`; a Baseline 01 `6f59c5efa02f589cba5fb94655a4ab7352105d52` érintetlen. Nyitott: #54 `b719b97b…`, #55 `ae0e5fd0…`, #56 `e5914339…`: nem része a mérésnek, amíg nincs mergelve |
| cic-primitives | `73ae4692f0680a316d367179ce057195a0031688` | |
| cic-schema-registry | `6db77d4dca4ce3af3be66b3a7a85404fd0b63684` | a Forms pinje |
| cic-factory | `38a46236c5ac068880c7c2ff3508bfd1f3343586` | a #100 feje (doksi) |

Szabály: eltérő headeken mért eredmények nem összegezhetők. Az Oracle komponens ebben a körben **rögzített (mock) válaszokat** ad; valódi OCI-végrehajtás nem engedélyezett.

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

## 4. A következő mérés: összekapcsolt élek, konkrét elvárt elutasítással

Elfogadási szabály: **a negatív eset csak akkor megfelelt, ha a kapott elutasítás kódja (és ahol van, a mezője) egyezik a táblázat elvárásával.** Az, hogy „a kimenet eltér", nem elég; egy másik hibakód FAIL. A kódot az első futás megerősíti; ha a valódi kód eltér, a doksit javítjuk, nem a mérést engedjük át.

| Mérés | Eset | Elvárt elutasítás / verdikt |
|---|---|---|
| M-E1 | pozitív: a 7 elfogadott eset objektum+receipt+eval | `CONFORMANT`; Forms `VerifyKeyedReceipt` nil |
| M-E1 | idegen receipt | Forms `evidence_receipt_object`; Engine receipt-verifier: `E_RECEIPT_MISMATCH` |
| M-E1 | idegen evidence | Forms `evidence_object` / `evidence_receipt` |
| M-E1 | hiányzó / extra / módosított evidence-bejegyzés | Forms `evidence_missing` / `evidence_extra` / `evidence_value` (a mezővel) |
| M-E1 | kérés: ismételt vagy deklarálatlan tag | Engine `E_REQUEST_INVALID`, exit 3 |
| M-E1 | kérés: profilon kívüli szám | Engine `E_NUMERIC_PROFILE` |
| M-E1 | kérés: régi `/a/b` útvonal | Engine `E_PLAN_INVALID` |
| M-E1 | kérés: más protokollszám | Engine `E_PROTOCOL`, exit 2 |
| M-E1 | `[]` vs kihagyott lista | az Engine verdiktje azonos (mért), a Forms `output_digest` **különbözik** (mindkettő állítás) |
| M-E4 | pozitív: rögzített Oracle-válasz, azonos azonosság és scope | elfogadott állapot |
| M-E4 | hiányzó azonosság | `OBSERVATION_IDENTITY_MISSING` |
| M-E4 | idegen resource id | `OBSERVATION_RESOURCE_MISMATCH` |
| M-E4 | idegen scope (compartment) | `OBSERVATION_SCOPE_MISMATCH` |
| M-E3 | pozitív: a Relay kliense a valódi Engine-en | verdikt, a digestek egyeznek |
| M-E3 | az Engine-válasz egy tagjának átírása | `ENGINE_DIGEST_MISMATCH` (digest), `ENGINE_IDENTITY_MISMATCH` (identitás), `ENGINE_PROTOCOL_MISMATCH` (protokoll), `ENGINE_RESPONSE_MALFORMED` (alak) |
| M-E3 | nem pinelt bináris | `ENGINE_BINARY_NOT_PINNED` |
| M-E3 | hiányzó `CIC_ENGINE_BIN` | **FAIL**, nem SKIP |
| M-LÁNC | pozitív: egy verdiktből kikereshető és újraszámolható az objektum-, receipt-, evidence-, observation-, séma- és kérés-digest | a kötési rekord (lásd a G2 elemzést) egyezik |
| M-LÁNC | bármely digest hiánya vagy eltérése | új kód, amelyet a G2 szerződés definiál; a szerződésig a mérés a hiányt dokumentálja |

## 5. Döntések és kockázat
- Tulajdonosi: G1/G2 (Wire V2 forma és kötés), G3 (evidence hordozó), G4 (üres lista).
- Kockázat: a #180 nincs mergelve, ezért a pin egy PR-ág feje; a merge után a pin újramérendő.
- Kockázat: a Relay-oldali él (E2/E3) új kód; a mutációs és docgate kapuk a Relay szabályai szerint.
