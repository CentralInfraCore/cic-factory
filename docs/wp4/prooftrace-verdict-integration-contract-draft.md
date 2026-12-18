# Verdikt → ProofTrace integráció — szerződéstervezet (L7)

Állapot: 2026-12-03, **tervezet**. A meglévő ProofTrace-szemantika **nem íródik felül**: a javaslat additív.

## A felmérés eredménye (Relay `592bd2a`)
- A ProofTrace-forrás (`cmd/relay/trace_v2_source.go`, szerződés-komment) négy dolgot ad: a végrehajtott modul azonossága (admission rekord: envelope-, wasm-, manifest-digest, ABI-profil, trust állapot), a host-interakciók (a `cic-flow.send` motor rekordjai lépésenként), az engedélyezés (védett komponens elutasítása, döntési rekord digestjével), a végrehajtási kontextus digestje. Főnév-szinten **nem** hordoz konformancia-verdiktet, objektum-, receipt-, evidence- vagy observation-digestet.
- Az Engine szerződése: a verdikt aláírása és tárolása nem az Engine dolga (`INTEGRATION-CONTRACT.md:115`).
- Nem olvastam végig: a `cabinet.ExecutedIdentityV2` és a `AuthorizationRecordV2` teljes mezőit, a `pkg/o1verify` ellenőrzési láncát, és hogy a trace-rekordok hol tárolódnak. Ezek a szerződés elfogadása előtt kötelező felmérések.

## Javaslat (additív)
1. **Új rekordtípus** a ProofTrace-ben: `conformance_binding` — egyetlen mező a meglévő rekordokon kívül: a kötési rekord `binding_digest`-je (lásd `bound-request-record-contract-draft.md`) és a rekord `locator`-a. A meglévő négy forrás és a mezői változatlanok.
2. **Kapcsolat a meglévő rekordokhoz:** a `conformance_binding` a lépés azonosítójával (a `StepScoper` lépés-hatóköre) és a végrehajtási kontextus digestjével hivatkozik arra a lépésre, amelynek eredményét a verdikt minősíti. Ez egy hivatkozás, nem módosítás.
3. **Ellenőrzés:** egy független ellenőrző a ProofTrace-ből kikeresi a `binding_digest`-et, lekéri a kötési rekordot, és újraszámolja az A. és B. rész minden kapcsolatát (lásd a rekord-szerződést). A ProofTrace-be csak digest és locator kerül, nem a tartalom.
4. **Ami nem változik:** a modul-identitás, a host-interakció, az engedélyezési rekord és a kontextus-digest szemantikája; a `ArchiveDecision` útvonal.

## Nyitott (tulajdonosi / felmérés)
- A ProofTrace-rekord hordozója és aláírása (a kötési rekord aláírása itt dől el).
- Hogy a Relay futásideje hívja-e az Engine-t és hol (E3, a `pkg/enginecli` ma nem importált).
- Az "executed identity" és az "Engine identitás" viszonya: két külön azonosság, külön rekordban.
