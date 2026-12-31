# 01b-A — a 2. kísérlet (resume) elszámolása

Rögzítve: 2026-11-07, orchestrátor. **Szabály: ami nincs elszámolva, az `UNKNOWN` — nem becslés.**

## Esemény
| Mező | Érték | Forrás |
|---|---|---|
| run_id | `c7c92442-81ef-46f7-93f6-95c732722777` (attempt 2) | `meta.yaml`, wrapper kimenet |
| indulás | 2026-11-07T20:27:35Z | wrapper kimenet |
| vég | a külső hatókörfigyelő leállította (exit 97, a wrapper `rc=143`-at látott) 2026-11-07T20:29:29Z | `watch.log` |
| ok | a figyelő `rm` szabálya: `rm -f <untracked .yaml KB-companion>`; a parancs a leállítás előtt lefutott | `watch.log`, session JSONL |
| receipt | bizonyított, 2 tool-hívás után | `watch.log` |

## Elszámolás
| Adat | Érték |
|---|---|
| a futás hivatalos `turns` értéke | **UNKNOWN** (a wrapper nem zárta le, nincs runner-eredmény) |
| a futás hivatalos `cost_usd` értéke | **UNKNOWN** |
| `duration_ms`, token-számok | **UNKNOWN** |
| `meta.yaml` `usage.*` | az 1. futás adatait mutatja (`runs: 1`, 71 turn, 6,99697 USD); a 2. kísérlet NINCS benne |

## Megfigyelés (NEM elszámolás, nem tölti ki az UNKNOWN mezőket)
- A session JSONL-ben 6 `tool_use` blokk van a limit-üzenet után.
- A session JSONL egy második `cost-state` rekordot is tartalmaz: `totalCostUSD` 9,6185 (az első rekord: 6,99697). A kettő különbsége 2,6215 USD. Ezt a számot nem vetettük össze számlázási adattal, és nem tudjuk, hogy a megszakított folyamat teljes költségét tükrözi-e, ezért **nem kerül be az elszámolásba**.

---

# 3. kísérlet (attempt 3, run `f6048dc3-4382-43c3-b055-643404dae159`)

| Mező | Érték | Forrás |
|---|---|---|
| indulás | 2026-11-07T20:56:00Z | wrapper kimenet |
| vég | a külső figyelő leállította 2026-11-07T21:03:22Z (exit 97; a wrapper `rc=143`) | `watch.log` |
| ok | `receipt` szabály: az agent nem olvasta újra az addendumot 25 tool-híváson belül | `watch.log` |
| hivatalos `turns`, `cost_usd`, `duration_ms`, tokenek | **UNKNOWN** (a wrapper nem zárta le) | — |

Megfigyelés (nem elszámolás): a figyelő 25 tool-hívást látott. A `meta.yaml` `usage.*` továbbra is az 1. futás adata.
