# Factory #101 — merge-review a tulajdonosnak (2026-12-02)

A jobspec **jóváhagyása** (merge) nem az A2/B2 **implementációjának elfogadása**: a merge csak azt jelenti, hogy a specek a `main`-en élnek és a `run-job.sh` megtalálja őket.

| Tétel | Érték |
|---|---|
| PR | cic-factory #101 (draft), `feature/poc-a2-b2-jobs` → `main` |
| Pontos head | `4ffedb8f37cd1c04a16ad0c86c530d36b2d65ef0` (két commit: a `2b856cd` és a gap-analysis átírás; mindkettő Vault-aláírású). **A `2b856cd` fejre adott korábbi „gate zöld” érvénytelen erre a fejre.** |
| Bázis | `main`, `mergeStateStatus: CLEAN` |
| Gate | `validate-spec.sh` GO mindkét jobra az új fejen (helyben mérve); a GitHub `gate` check az új fejen az írás pillanatában **még futott** (UNSTABLE), a zöldet a merge előtt újra kell olvasni |
| Tartalom | 16 fájl, +6839 sor, kizárólag `jobs/poc-a2-release-admission-go/**` és `jobs/poc-b2-engine-cli-edge/**` |
| Nem érint | `jobs/index.yaml`, `tools/`, `.github/`, `SPEC.md`, `dependency.yaml`, bármely meglévő job |

## Tartalmi javítás (2026-12-02, tulajdonosi review alapján)
A két job eredetileg **megvalósítandónak** írta le az A2/B2 csomagot. Mérve (`go test` a `44ec7c6`-on, docker `golang` 1.26.11): a `pkg/releaseadmission`, `pkg/trustbundle` és `pkg/enginecli` megvan és `ok`; a jobspec vektorkészlete elavult (33+7, a Relay-ben 37+9). A jobok ezért **gap analysis + hiányzó acceptance** feladatok (mutációs mérés, AC→teszt leképezés, a hiányzó production-híd megnevezése: a `releaseadmission` és az `enginecli` csomagnak nincs production-importálója, `scaffold`). Részletek: `ref/gap-analysis-2026-12-02.md` mindkét job alatt.

## Mit rögzít
- Checkout-azonosság az `input.md`-ben (a meta-séma még nem ismeri, cic-factory-core #101): CIC_Relay `integration/o1` @ `44ec7c607488728d12a0d86150a63427d83555b9`, `allow_main_fallback: false`.
- A2 (gap analysis): a meglévő `pkg/releaseadmission`/`pkg/trustbundle` ellenőrzése, mutációs mérés, AC→teszt leképezés. B2 (gap analysis): a meglévő `pkg/enginecli` valódi, pinelt Engine-binárison (a pin a Relay workflow `ENGINE_COMMIT` értéke), mutációs mérés.
- `meta.yaml`: `status: pending`, `agent-01`, `model: claude-opus-5` (6 másik job is ezt használja).

## A merge következményei
1. A két job a `main`-en `pending` lesz; **semmi sem indul el magától** (nincs trigger a `jobs/` változására).
2. A `jobs/index.yaml` nem frissül a merge-dzsel; `tools/update-index.sh` külön futtatás.
3. Indításkor `run-job.sh` a `main`-ről klónoz és `feature/<job-id>` ágat nyit, az agent pusholja; a futás költséges, ezért külön tulajdonosi szó kell hozzá.
4. Visszavonás: a mappák törlése egy új commitban (a merge-et nem szabad visszaírni).

## Amit nem ellenőriztem
- Az `ref/reference/*` Python-orákulumot nem futtattam újra ebben a körben (a korábbi 21/33/7 vektoros állítás a job-előkészítésből jön).
- A spec tartalmi helyességét a mechanikus kapu nem bizonyítja.

## Kérés
Merge: igen/nem (a tiéd). Az indítás (`run-job.sh`) külön döntés, költség- és eredményesség-mérés mellett.
