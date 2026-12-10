# Session: régi PR-ok lezárása (2026-12-03)

Csak transcript; utólag, a session közben készült. Nincs commitolva.

## Felhasználó

[work] Új esemény a queue-ban. Futtasd: work event next

(esemény: evt-20261203-082616-019265492, forrás repo-CIC-Work, "Régi PR-ok lezárása")

## Válasz

# Régi PR-ok: javaslatok (2026-12-03, csak olvasás; GitHubon semmi nem változott)

| PR (head) | Állapot | Javaslat |
|---|---|---|
| CIC_Relay #226 (bcb7479) | clean, CI zöld; a main-hez képest csak Cargo.lock (#229 fája == main) | NE zárd be a lock-javítás előtt: a main nightly piros (#242, yanked pin-project-lite 0.2.17) |
| CIC_Relay #218 (9a7e970) | main+6, behind 0, CI zöld, aláírás GO 6/6, ugyanezt a lock-javítást hozza | companionök frissítése, utána merge |
| CIC_Relay #224 (c4512c8) | csak requirements.txt; 75/75 hash == PyPI 6.0.4 | merge a yank-javítás + új zöld futás után |
| CIC_Relay #225 (0a0ee30) | csak requirements.txt; 2/2 hash == PyPI | ugyanaz |
| cic-factory #98 (252c1d3) | clean, CI zöld, 82 job; mainen újragenerálva 84 (hiányzik poc-a2, poc-b2) | zárás; újragenerálás #99/#102 rendezése után |
| cic-factory #38 (376846b) | konfliktus csak a gate.yml-ben, 255 commit lemaradás, CI zöld 10-21 (régi alap) | HOLD a WP-3 merge-ig; ha zárod, az ág maradjon |
| base-repo #53 (9cdd21c) | draft, doksi, clean, CI zöld | így ne: frissítés (11-24-i döntés) vagy zárás linkkel a #52-ben |
| CIC-docker-images #1 (5fb4e5e) | alap renovate/devel, CI nem fut rá; a Dockerfile a mainen nincs; a main CI utolsó 4 futása bukott | zárás; a repó/ág sorsa külön döntés |

## Indok és kockázat
- #218 lelet: 5 companion elavult a HEAD-en (ffi/src/lib, http-executor/src/lib, module/src/lib, module/src/sealing, vault-adapter/tests/live_chain), a main-merge utáni .rs változások hiányoznak (pl. SigningKey::random a generate helyett); tools/docgate/rsdoc/src/main.rs-nek nincs companionje. Mérés: generátor Dockerben (rust 1.96.1), --merge, +85/-23, második futás nem változtat. Drift-kapu nincs.
- #218 kisebb: .yamllint 7 teljes crate-könyvtárat hagy ki; a merge-kulcs (kind, receiver, name) 7 helyen ütközik (kézzel írt leírás átkerülhet). Nem néztem: tesztek soronként, companionök tartalmi helyessége, helyi tesztfutás. merge-tree tiszta #236, #241, #224, #225 ellen.
- #224/#225: a zöld CI 11-30-i; a PR-os rust job cargo-deny-t futtat (yanked=deny), új futás a javítás nélkül várhatóan bukik. Renovate commit aláíratlan (precedens: #198, #199). Egymással ütközésmentesek.
- #226: merge-ölve a leváltott cidag-commitok is bekerülnek a történetbe (aláírás GO 6/6).
- #38: az "elavult Engine-szemantika" nincs bizonyítva: az Engine main (c785a19) régi, a protocol 2 még draft (#69-#73). Expected fájlokat nem futtattam. vcn-v2-re kódkeresés nem adott fogyasztót (más ágak nincsenek átnézve).
- #53: a _dump_pkl nem atomi állítás igaz a cic-mcp-private mainen (103baef), de a base-repo mcp/main és mcp/devel atomi (temp+rename). A PG+Qdrant alapjelölt ellentmond a 11-24-i döntésnek (FAISS-vetület -> pgvector -> Qdrant csak mért bukásra); az OOM mért oka (sessionönkénti stdio szerver) hiányzik. Sablonrepó mainjére kerülne.

## Tulajdonosi döntések
1. Yank-javítás útja: (a) #218 companion-frissítéssel [javasolt, ha ma megy]; (b) külön kis lock-only PR [ha #218 csúszik]; (c) #226 merge.
2. #226 zárása a javítás mergelése után, #229-re és a javító PR-ra hivatkozva (ág törlése külön).
3. #218: frissítsem-e a companionöket (push csak kérésre); rsdoc kapjon-e companiont.
4. #224, #225: merge a rebase + zöld után; aláíratlan Renovate commit elfogadása.
5. #98: zárás (javasolt) vagy az ág újragenerálása.
6. #38: HOLD vagy zárás. 7. #53: frissítés vagy zárás. 8. CIC-docker-images #1: zárás.

Listán kívül, nem vizsgáltam: 37 nyitott PR a cic-scratch-212-public laborban; CIC_Relay #237, #238 (Renovate digest).

## Felhasználó (07:50 UTC előtt)

mehet a 1 lezárása

## Válasz

CIC-docker-images #1 lezárva (nem mergelve), ág megmaradt, komment nélkül.

## Felhasználó

53 frissítés

98 lezárás

## Válasz

cic-factory #98 lezárva. base-repo #53: aláírt commit (f714d9d) elkészült, a push elutasítva, a tulajdonos futtathatja a br53/push.sh szkriptet.
