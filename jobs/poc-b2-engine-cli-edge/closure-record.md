# Lezárási rekord — poc-b2-engine-cli-edge (sikertelen futás)

- Dátum: 2026-12-09 (a futások 2026-12-03-án voltak)
- Állapot: a `meta.yaml` `status: error` **változatlan**. A SPEC-ben nincs `error` → lezárt átmenet; a `close-job.sh` csak `awaiting_review → done`-t enged, ezért a státuszt nem írtam át kézzel. Ez a rekord rögzíti a lezárást.
- Döntés (tulajdonos): a futás sikertelenként zárul, **újrafuttatás nélkül**.
- Szerző: AI (orchestrátor szerep), emberi független ellenőrzés nem történt.

## Mi történt
- Első menet: 60 turn limit (61/60) miatt leállt, `agent-output.md` üres, nincs commit, nincs push.
- Resume: 18 turn, az agent befejezte és kimenetet írt, a wrapper mégis `error`-ral zárt; a feature branch nem került a remote-ra.
- A két futás szervezési hibája: a resume-ok egyszerre indultak ugyanabban a klónban (`index.lock`), az egyik rate limit miatt megszakadt. A futáshoz a MCP-konfig útvonalat is javítani kellett.

## Amit az agent kimenete állít (az agent állításai; **nem ellenőriztem függetlenül**)
- A job bázisán (`integration/o1`, `44ec7c6`) a Protocol 1 kereszt-repó kapu PASS, a Protocol 2 kereszt-repó acceptance FAIL; a #240/#241 fején PASS. A job **bázisa elavult** a v2 acceptance-hez képest.
- A `pkg/enginecli` kliens 5/5 szerződésen kívüli verdictet elfogad: a verdict-szókészlet fail-closed szabálya nincs megvalósítva (BLOCKED, nyitott szerződési kérdés).
- A `pkg/enginecli`-nek nincs production-hívója (scaffold).
- Mutáció: 68 killed, 0 lived, 1 not covered (konstans).

## Értékelés
| Szempont | Eredmény |
|---|---|
| Feladat teljesítése a job bázisán | FAIL (indokolt: elavult bázis) |
| Elfogadható, publikált artifact | nincs |
| Az agent leletei | használhatók, de független ellenőrzés nélkül nem bizonyítékok |
| Autonóm végrehajtás | nem igazolt (3 orchestrátori beavatkozás) |
| A-B összehasonlítás A2-vel | **érvénytelen**: eltérő bázis, nem izolált futás, egymást zavaró resume, rate limit |

## Költség (bizonytalan)
A `meta.yaml` `usage` 15,23 USD-t ír: pontosan a futásonként jelentett 6,06 + 9,17 összege. A tokenszámok szerint a resume-sor valószínűleg a session kumulatív összege (inkrementálisként a resume 542 ezer token/turn lenne az első menet 107 ezrével szemben; kumulatívként 179 ezer), tehát a valódi költség ≈ 9,17 USD, és a `meta` kétszer számolhat. Ez következtetés, nem bizonyítás. Ugyanez az A2-n: 22,54 = 4,23 + 4,23 + 14,08, valószínű valódi érték ≈ 14,08.

## Megőrzés
Az agent teljes kimenete (`report.md`, bizonyítéknaplók, 18 fájl) a tulajdonos helyi, nem git csomagjában van; a `MANIFEST.sha256` sha256-ja: `d137f0116e1e906f4b29f71ccad5a69ff019ca5283e974d08f7a06e59002534f`. Nem publikált: a futásnaplók helyi útvonalakat tartalmaznak.

## Nyitott
- A verdict-szókészlet szabály helye (tulajdonosi szerződési döntés).
- A `#240`/`#241` státusza a Relayben.
- A factory usage-elszámolása resume-nál (cic-factory-core finding jelölt, nem nyitottam issue-t).
