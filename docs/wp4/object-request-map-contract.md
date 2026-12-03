# `cic-object-request-map/1` — a kulcsolt Forms-objektum leképezése Engine protocol 2 kérésre

Állapot: 2026-12-03, **normatív tervezet** (tulajdonosi GO a szerződésre; a végleges freeze nem). A protocol 2 változatlan; ez a szerződés a protocol 2 kérés `intent` és `plan` tagját származtatja az objektumból. A `observed` és az `observation` tag **nem** az objektumból jön (az objektum a szándék), hanem a megfigyelésből.

Referencia-implementáció: `tools/poc-measure/objreq_map.py` (Python, a Forms Go/Rust csomagjaitól független; csak a séma-YAML-t és a projekció-JSON-t olvassa). Vektorok: `tools/poc-measure/vectors/object-request-map-v1.json` (7 pozitív, 3 negatív); teszt: `test_objreq_map.py`. Mért: `measure_e1.py` (valódi Engine-evaluator).

## Szabályok

Bemenet: a séma `config_surface` csomópontjai és az objektum projekciója `{"fields":[{key, capability, provenance, value?}]}` (a Forms `MaterializeKeyed` kimenete; `value` hiánya = `authored_absent`).

| # | Szabály |
|---|---|
| M1 | **Skalár mező értékkel:** `intent[key] = value`; a tervben `scalars += {"path":"$.<key>","compare":"exact"}`. |
| M2 | **Skalár mező érték nélkül (`authored_absent`):** nincs `intent` bejegyzés; a tervben **benne** van (a megfigyelt érték jelenléte eltérés lesz). |
| M3 | **Lista mező (értékkel, elemekkel):** `intent[key] = az elemek tömbje` (az elem minden mezője, a kulccsal együtt); a tervben `collections += {path:"$.<key>", keys:[{name,type}] a séma kulcssorrendjében, elements:[{path:"$.<mező>",compare:"exact"}] a nem-kulcs mezőkre}`. A kulcs típusa a séma `scalar_type`-ja (`string` vagy `integer`). |
| M4 | **Explicit üres lista és `authored_absent` lista:** `intent[key] = []`; a tervben **benne** van (mint M3). |
| M5 | **Kihagyott lista (nincs mező az objektumban):** nincs `intent` bejegyzés, és a tervben **nincs benne**: nincs deklarált elvárás. |
| M6 | **Megfigyelés (a kérés `observation` tagja):** a terv *minden* útvonalát meg kell nevezni (a skalárokat és minden elem minden terv-mezőjét), különben az útvonal `UNOBSERVED` és az objektum `INCOMPLETE`. Az elem-útvonal az ADR 0006 szövege: `$.routes[{to="a"}].via`; a sztring kulcs kanonikus JSON, az egész kulcs szám. Az `observed` és a lefedettség a szolgáltatótól jön. |
| M7 | Minden más alak (kompozit, set, nem-skalár elemmező, a sémában nem szereplő mező) **elutasított**; részleges kérés soha nem készül. |

A leképezés determinisztikus: a mezők kulcs szerint, az útvonalak a fenti sorrendben állnak; két megvalósításnak **bájtazonos** `intent`-et és `plan`-t kell adnia a vektorokra (a kérés digestjének ez a feltétele).

## Mért alap a három szerzői állapotra (Engine `109d3e2`, valódi evaluator)

| Eset | Terv | Extra megfigyelt elem `x` | Verdikt |
|---|---|---|---|
| kihagyott lista | a lista **nincs** a tervben | megfigyelt | `CONFORMANT` (nincs elvárás) |
| kihagyott lista, de **tervben** van | tervben | megfigyelt | `DRIFT` (`NOT_COMPARABLE`) |
| explicit `[]` | tervben | megfigyelt | `DRIFT` |
| `authored_absent` lista (`[]`-ként) | tervben | megfigyelt | `DRIFT` |
| mindhárom, nincs megfigyelt elem | tervben | – | `CONFORMANT` |

Következtetés (mérésből, nem a Forms-tulajdonságból): az Engine a **terv tagságával** képes megkülönböztetni a "nincs elvárás" (kihagyott) és a "deklaráltan üres" (`[]` / `authored_absent`) állapotot; az M4/M5 szabály ezt használja. A `[]` és az `authored_absent` lista a kérésben azonos (mindkettő: tervben, üres), és azonos verdiktet ad; a Primitive-szerződés (Access: `[]` terminális üres halmaz; Shape: hiány ≠ null) szerint ez konzisztens, mert egy deklaráltan hiányzó lista elvárása is az üresség. A megkülönböztetés *információja* (hogy melyik volt) az objektumban és a kötési rekordban él, nem a kérésben.

## Verziózás és kompatibilitás
- A térkép azonosítója `cic-object-request-map/1`; bármely szabály változása új azonosító. A kötési rekord (lásd `bound-request-record-contract-draft.md`) rögzíti, melyik térképpel készült a kérés.
- Független újraszámolhatóság: egy második megvalósítás (Go, a Relay-ben) a vektorokra bájtazonos eredményt kell adjon; a kérés `request_digest`-je ekkor az objektumból újraszámolható.

## Nem állítom
- A skalár `authored_absent` (M2) viselkedését az Engine-en **nem mértem** külön; a szabály a tervezett jelentést rögzíti, a vektor a leképezést (nem a verdiktet) fedi. Mérés a szerződés elfogadása előtt kötelező.
- A leképezés csak a PoC-sémák alakjára (skalár + kulcsolt skalár-elemű lista) érvényes.
