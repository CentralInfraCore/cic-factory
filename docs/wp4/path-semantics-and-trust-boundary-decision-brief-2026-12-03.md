# Döntési előterjesztés: közös útvonal-szemantika és a kötési rekord bizalmi határa

Állapot: 2026-12-03, **előterjesztés, nem döntés**. A BOUND hibakódok, a path bridge és a rekord-aláírás HOLD. Mért alap: Relay ág `4acc4e4`, Engine `109d3e2`, Oracle `ae3c962`.

## 1. Útvonal-szemantika
**Mért:** a Relay `pkg/observation` lefedettségi kulcsa `/név`; az Engine protocol 2 útvonala `$.név`, a listaelemé ADR 0006 szerint `$.routes[{to="a"}].via`. A Go-híd (`relayPath`) csak a felső szintű skalárokra létezik; beágyazott objektumra és listaelemre nincs.
**Olvasatlan/nem mért:** a Relay oldalán beágyazott objektum útvonala; hogy a Relay szabályfájl (`coverage-rules.json`) képes-e kulcsolt elemre hivatkozni.

| Opció | Tartalom | Kockázat |
|---|---|---|
| P1 | marad a `/név` ↔ `$.név` szöveg-átírás, csak felső szinten | listaelem és beágyazás **nem** fedett; a híd hallgatólagosan szűk |
| P2 | a Relay szabályfájl az ADR 0006 `cic-path/1` formára vált | a Relay szabályfájl és az Oracle modul dumpja módosul (a már mért `RULES_INVALID` eltérés is itt oldódik) |
| P3 | külön, explicit leképezési tábla (Relay-kulcs → Engine-útvonal) a rekordban, nem szöveg-átírás | a tábla maga bizonyítandó; de a híd nem implicit |
Javaslat (ítélet): P2 a célállapot (egy útvonal-forma, a meglévő ADR 0006-ból, nem új szabvány); P3 átmenetként, mert nem hallgat el: ami nincs a táblában, az elutasított. P1 nem elég a keyed objektumokra.

## 2. Mit állít a rekord egy digestről (bizalmi határ)
A Relaynek nem kell újraszámolnia a Forms/Engine digestjeit; azt kell rögzítenie, **ki** állította, **ki** ellenőrizte, **mit**, **milyen szerződéssel**, és **mi hitelesíti** az ellenőrzést. Ma a rekord kapcsolatonként `verifier:{id,version,source_pin}` + `outcome`-ot hordoz; ez *állítás*, nem bizonyíték arról, hogy az ellenőrzés lefutott.

| Kapcsolat | Ki állítja | Ki ellenőrzi ma | Mi hitelesíti az ellenőrzést |
|---|---|---|---|
| object / receipt | Forms | Forms (újraszámolás), Engine receipt-verifier (mért) | semmi: nincs aláírt verifier-kimenet |
| evidence | Forms | csak Forms verifier (az Engine vak, mért) | semmi |
| observation | Oracle | Relay `Accept`/`Rederive` (mért) | a Relay saját futása; nincs aláírás |
| request/verdict | Engine | Relay `enginecli` + rekord (mért) | Engine-identitás pin, nincs aláírt válasz |
| binding_digest | Relay | a rekord önmaga | **nincs aláírás** |

Döntendő: (a) a rekord aláírója és kulcsa (rekorder-kulcs, külön Vault-szerep?); (b) hogy az `outcome` aláírt verifier-kimenet legyen-e (a verifier futását bizonyító rekord), vagy marad Relay-oldali állítás; (c) a ProofTrace-hordozó opciója (A/C/B, lásd `prooftrace-carrier-preparation-and-signing-brief.md`).
Javaslat (ítélet): (a) a Relay rekorder-kulcsa, külön szereppel; (b) a három, ma csak név szerinti verifier közül először az **Engine receipt-verifier** és a **Relay observation Rederive** kimenetét tegyük újraszámolhatóvá a rekord mellett (bemenet + kimenet csatolva), a Forms-verifiert utána.

## 3. Nem állítom
A fenti táblák a Relay `4acc4e4` ágon és a jelen mérésekből származnak; a rekorder-kulcs attestation-hatókörét (mely fájlokat fed) nem olvastam. A reprodukált mutációs ellenpróbák: objreqmap 0 túlélő; boundrecord 2 túlélő, mindkettő `*-EQUIVALENT` jelölésű és az ekvivalencia **állított**, nem bizonyított (a pin-üres és a `!ok` ág: indoklás a mutáns-fájlban).
