# Factory #101 — merge-review a tulajdonosnak (2026-12-02)

A jobspec **jóváhagyása** (merge) nem az A2/B2 **implementációjának elfogadása**: a merge csak azt jelenti, hogy a specek a `main`-en élnek és a `run-job.sh` megtalálja őket.

| Tétel | Érték |
|---|---|
| PR | cic-factory #101 (draft), `feature/poc-a2-b2-jobs` → `main` |
| Pontos head | `2b856cda82f66b02d21b9fddf66bc4a6a3d338b6` (egy commit, Vault-aláírású) |
| Bázis | `main`, `mergeStateStatus: CLEAN` |
| Gate | `gate` SUCCESS ugyanazon a headen; `validate-spec.sh` GO mindkét jobra (K1–K11) |
| Tartalom | 16 fájl, +6839 sor, kizárólag `jobs/poc-a2-release-admission-go/**` és `jobs/poc-b2-engine-cli-edge/**` |
| Nem érint | `jobs/index.yaml`, `tools/`, `.github/`, `SPEC.md`, `dependency.yaml`, bármely meglévő job |

## Mit rögzít
- Checkout-azonosság az `input.md`-ben (a meta-séma még nem ismeri, cic-factory-core #101): CIC_Relay `integration/o1` @ `44ec7c607488728d12a0d86150a63427d83555b9`, `allow_main_fallback: false`.
- A2: Go `pkg/releaseadmission` a `pkg/trustbundle`-re, a Python referencia (21+33+7 vektor) differenciál-orákulum. B2: rögzített parancssori Engine-hívás (PoC pin `ba41861`, a hívás a `wasmcanon` mintát követi), az ítélet az Engine-é, fail-closed.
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
