# Gap analysis, 2026-12-02 (a jobspec eredeti szövege elavult)

Az eredeti jobspec az A2/B2 csomagot **megvalósítandónak** írta le. A Relay `integration/o1` fején (`44ec7c607488728d12a0d86150a63427d83555b9`) ezek **már megvannak**; a jobot ezért gap analysis + hiányzó acceptance irányba pontosítjuk. **Ne implementáld újra a meglévő funkcionalitást.**

## Mért állapot (orchestrátor, 2026-12-02, `go test -count=1 -v ./pkg/releaseadmission/ ./pkg/trustbundle/ ./pkg/enginecli/` a `golang@sha256:957952ae…` (1.26.11) imagen, a klónozott `44ec7c6`-on)

| Csomag | Fájl / commit | Állapot (MÉRT) |
|---|---|---|
| `pkg/releaseadmission` | O-6 A2 `d331308`, `5f31103`, `f56dd71`; A3 `5bc10b0` | `ok`; 21 ReleaseStatus-, **37 admission- és 9 rotation-vektor** a Python referenciával differenciálisan; valódi aláírások, strict YAML (71 eset, két független implementáció), A3 három séma |
| `pkg/trustbundle` | `integration/o1` | `ok`; pinelt bootstrap, rollback/stale/freshness/konfliktus, atomikus állapot |
| `pkg/enginecli` | B2 `5bc10b0`, WP-3d `44ec7c6` | `ok`; Protocol 1+2, kötött válasz, kimeneti/időkorlát, üres környezet, process-csoport kill |
| valódi Engine-teszt (`TestRealEngine*`) | `realengine*_test.go` | lokálisan `SKIP` (nincs `CIC_ENGINE_BIN`); a Relay CI `engine-cross-repo(-v2)` kapuja futtatja |

**Elavult a jobspec:** „33 admission + 7 rotation” helyett a Relay vektorfájlja **37 + 9** (sha256 `2381653ab15e1f9d…`, a `testdata/README.md` rögzíti); a `ref/reference/admission-vectors.json` másolata a régi (sha256 `9c0cd557f59f102a…`). A jobspec mellékelt vektorait **ne** vendorold: a Relay `testdata`-ja a hatályos.

**Production-híd (MÉRT, `grep` a nem-teszt forráson):** a `pkg/trustbundle`-nak van production-hívója (`cmd/relay/bootstrap.go`, `cmd/relay/trust_bundle_load.go`, `cmd/o1verify/main.go`). A `pkg/releaseadmission` és a `pkg/enginecli` csomagnak **nincs production-importálója**: a modell és a kód létezik, az implementációs híd a Relay runtime felé megszakad. Státusz: `scaffold` (a production aktiválás HOLD).

## Nem mért (UNVERIFIED), ezért a job tárgya

- Mutációs eredmény a három csomagra külön (a `mutation-pr` diff-módú kapu csak változó forrást mutál; a teljes `mutation.yml` hatóköre nincs ellenőrizve).
- A `trust-bundle-implementation-contract` és az O-6 döntések egyezése a mai kóddal (a jobspec csatolt szerződése 2026-11-28-i).

## Határok

Nincs production-változtatás a teszt kedvéért; nincs új trust-bundle szerep vagy mező; nincs wire-formátum; nincs Vault, nincs valódi release-artifact; CI/workflow nem módosul. Az Engine-pin mozgatása a Relay #241 tárgya, nem ezé a jobé.
