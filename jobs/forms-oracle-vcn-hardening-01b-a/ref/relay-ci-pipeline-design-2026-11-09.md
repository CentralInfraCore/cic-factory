# CIC Relay — a CI-pipeline terve: mi van, mit mértünk, mi következik

Dátum: 2026-11-09. Vizsgált állapot: `CentralInfraCore/CIC_Relay` `main@8f8993f` (nyilvános).
Állapot: **terv-dokumentum átnézésre**; nem commitolt, nem része a repónak. Nem módosít implementációt.

Jelölések (a CIC háromszintű státusza szerint): **implementált** = a `main`-en van és CI-ban futott;
**mért** = számot adtam hozzá, a forrást megnevezem; **javaslat** = nincs a kódban, a tulajdonos döntésére vár.

## 1. Mit kért a tulajdonos

Három szál, a Forms-repo logikájának „minimuma", a kód robbanásszerű növekedésére méretezve:

| Szál | Mikor | Mit | Előzmény |
|---|---|---|---|
| PR / commit | minden PR-on | a diffre, shardolva, kb. 10 perc falióra | előzményes |
| Nightly, növekményes FULL | minden éjjel 02:30 (helyi) | az előző nightly óta változott rész | előzményes |
| Heti FULL | kedden napközben | minden, a nulláról | előzmény nélküli proof |

A Forms `p1`/`p1-proof` kettősségét **nem** vettük át: ott a két párhuzamos kód szándékosan hibaforrás-kereső, a
Relay-ben nincs ilyen. A `p1-proof` tervezője (`tools/proof-plan/`, strace, SCIP, Merkle-bizonyíték) fejlesztés
alatt áll, és Forms-specifikus; **nem másoltuk be** (javaslat: később verziózott eszközként, a `cic-factory-core`
felől).

## 2. A mai állapot (implementált)

| Workflow | Trigger | Mit csinál | Kötelező a `main`-en | Mért idő |
|---|---|---|---|---|
| `verify.yml` | PR, push `main` | `verify`, `coverage`, `python`, `rust`, `ffi` | igen (5 név) | PR-on párhuzamosan 4–5 perc: `rust` 200–250 s, `coverage` ~128 s, `verify` 54–70 s, `ffi` ~70 s, `python` ~33 s |
| `manifest-check.yml` | PR, push `main` | `MANIFEST.sha256` egyezés | igen | másodpercek |
| `mutation-pr.yml` | PR | a diffből kijelölt mutáció + alapvonal-őr | igen (`mutation-pr`) | 55 s (kis próba); nagy diffnél nem mért |
| `nightly.yml` | 01:30 UTC, kézi | `security` (govulncheck, cargo-deny advisories) + `incremental` + jelentés | nem | `security` 67–73 s; teljes futás: `go` 527 s, `rust` 420 s |
| `mutation.yml` | kedd 09:00 UTC, kézi | FULL: minden felfedezett Go-csomag a ratchettel + Rust 4 shardon + jelentés | nem | CI-ban `go` 529 s, Rust-shardok 88–165 s |
| `renovate.yml` | hétfő 04:00 UTC, kézi | függőségfrissítő PR-ok | nem | — |

A `main` ruleset (`main: required checks`, a Forms mintájára): törlés- és force-push-tiltás, hét kötelező
ellenőrzés, bypass-lista nélkül; PR- és jóváhagyás-kötelezettség nincs.

Kód (mind a `main`-en): `scripts/mutation_plan.py` (mit mutáljunk, a diffből vagy `--all`),
`scripts/gremlins_gate.py` (csomagonkénti ratchet), `scripts/baseline_guard.py` (az alapvonal csak szigorodhat),
`scripts/ci_report.sh` (egy issue / folyamatos probléma), `.mutation-baseline.json`, `.gremlins.yaml`.
Tesztek: 50, `tests/test_tools/test_{mutation_plan,gremlins_gate,baseline_guard,ci_report}.py`; mindegyikhez van
negatív kontroll (a védett viselkedés kikapcsolva → a megfelelő teszt bukik).

## 3. A hibakatalógus: amit mértünk, és ami miatt a terv ilyen

Mindegyik **mért**; a javítás **implementált**, hacsak nem jelzem.

1. **A `gremlins` v0.6.0 parancssori küszöbe nem kényszerít ki semmit.** `core/nexus/git` (70%): kilépési kód 0
   `--threshold-efficacy` 90, 99,9 és 100 mellett is; a `.gremlins.yaml`-ban 10 (70%) illetve 0 (100%). Következmény: a
   korábbi `mutation.yml` Go-lépései sosem bukhattak hatékonyságra. Javítás: konfigfájl (#138).
2. **A Go teszt-cache elrontja a mérést.** A `gremlins` a mutánsonkénti időkorlátot az alapfutásból számolja; cache-elt
   alapfutás ~0 s, és szinte minden mutáns lejár (`core/nexus/git`: 13 megölt / 7 életben az első futásban, utána 9 / 0
   és 11 időtúllépés, ami 100%-nak látszik). Javítás: `GOFLAGS=-count=1`; hat egymás utáni futás azonos.
3. **Az időtúllépés felismerés, de van határa.** `pkg/merkle`: terheletlen gépen is 3 mutáns akasztja a tesztet
   (`merkle.go:64`, `:68`). `core/nexus/iac`: 117+1 vagy 110+8, az összeg mindig 118 (a CI-ban 109+8 és 15 életben);
   csak a megoszlás követi a terhelést. Ezért *megölt + időtúllépett* számít felismertnek. A cache-csapda ellen határ:
   ha az időtúllépések több mint max(3, a mutánsok 20%-a), a futás megbízhatatlan, és egyszer újrapróbálja egy workerrel.
   Az első szabályom (időtúllépés = életben) tévedés volt, a CI-ban hamisan bukott.
4. **A túlterhelés tömeges időtúllépést okoz.** 2 CPU, 4 worker: `core/nexus/git` 20/21, `schemapipeline` 70/81 mutáns
   lejár; 1 vagy 2 workerrel stabil és helyes. Alapértelmezett worker-szám: a magok fele.
5. **Az eredmény gépenként egy mutánssal eltér.** `core/nexus/git`: 14/6 (CI) vs 13/7 (helyi); ezért a ratchet
   egymutánsnyi tűrést ad. `core/nexus/iac` a küszöb közelében van (88,64% a 87,9% ellen), egy átbillenés egy heti futást
   pirosra vihet.
6. **A tesztek függtek a környezettől.** A GitHub Actions minden lépésnek beállítja a `GITHUB_OUTPUT`-ot; a planner ilyenkor
   fájlba ír, a két CLI-tesztem a kimenetet olvasta → `KeyError` a `python` jobban, helyben zöld. Javítva, reprodukálva.
7. **Az előzmény-választás hamis zöldet adott.** Az első éles nightly az utolsó *zöld* futást vette kiindulónak, de a
   `report_test` futás zöld és semmit nem ellenőriz → a diff nulla, a mutáció kimaradt. Javítva: csak az a futás számít,
   amelynek a `plan` jobja ténylegesen `success` volt; egy `full=true` futás rakta le az első valódi pontot.
8. **A Renovate 10 hétig csendben állt.** A `RENOVATE_TOKEN` PAT lejárt (2026-09-07-től `401`), nem szólt róla senki;
   az új token 2027-02-07-én jár le. A nightly/heti jelentés ezt a fajta csendes leállást hivatott megszüntetni.
9. **Kézzel vezetett listák.** A `mutation.yml` öt Go-csomagot sorolt fel; 26 további csomag sosem volt mutálva, köztük a
   `git` modul (65%). Ma a csomagokat a diff vagy `--all` fedezi fel. **Javaslat, nyitott:** a `verify.yml:140`
   (`... || continue`) egy bukó csomagot kihagy a csomagonkénti lefedettség-mérésből.
10. **A halmozott PR-ok squash-merge után ütköznek.** Nem CI-hiba, munkafolyamat-tanulság: a #135 és #139 ága a megelőző PR
    eredeti commitját tartalmazta, a `main`-ben annak squash-változata volt → `CONFLICTING`. Megoldás: egy-egy commit
    cherry-pickje az új `main`-re, új ágon.

## 4. Az alapvonal-ratchet mai számai (mért, 2026-11-09)

26 korábban sosem mutált csomagot mértem (Docker `golang:1.26.10`, gremlins v0.6.0, `-count=1`; nyers adat:
`relay-gremlins-package-probe-2026-11-09.txt`). 12 csomag lett az alapvonalon, mert a hatékonyság vagy a
mutáns-lefedettség 90% alatt volt:

`core/nexus/git` 65,0% · `pkg/sourcedigest` 77,8% · `pkg/obs` 80,0% · `core/nexus/sync` 84,6% · `core/nexus/operator` 88,6% ·
`core/nexus/iac` 88,7% · a három `tools/*-demo` (nincs teszt, 0%) · lefedettség miatt: `core/modules/cibuild` (87,5%),
`tools/symbolsgen` (89,2%), `pkg/cicffi` (10%).

Szabály: nem listázott csomag ≥ 90/90; listázott csomag nem lehet rosszabb az alapvonalánál egy mutánsnyival;
új csomag sosem listázott, így 90%-ról indul; az alapvonal csak szigorodhat (`baseline_guard.py`, a bázis-commitból
futtatva).

## 5. Növekedési elvek (a „robbanásszerű növekedés" miatt)

| Elv | Mi valósult meg | Mi nem |
|---|---|---|
| Felfedezés, nem lista | Go: csomagok a diffből / `--all`; Rust: `--in-diff` | a Rust-crate-ek és a Python-modulok felfedezése nem hasonlóan automatikus |
| Új = szigorú (fail-closed) | új Go-csomag 90%-ot kap, az alapvonal nem lazíthat | a lefedettségi kapu (`verify.yml`) még listát/kivételt használ |
| Dinamikus sharding | PR-kapu: Go legfeljebb 6 job, Rust ~40 mutáns/shard, legfeljebb 8 | nightly/heti Go: egy job (527 s); nightly Rust: egy job (420 s) |
| Korlátok ismerete | lásd lent | — |
| A hiba láthatóvá tétele | issue / folyamatos probléma (`nightly-failure`, `weekly-failure`) | a Renovate hibája nem jelent issue-t |

GitHub-korlátok, amelyeket tudni kell (**dokumentált viselkedés, nem mértem**): egy mátrix legfeljebb 256 jobot adhat; egy
job legfeljebb 6 óráig futhat; az egyidejű jobok száma véges; nyilvános repóban a hosszú ideig inaktív repó ütemezett
workflow-it a GitHub kikapcsolhatja (ezt a nightly-nek ismernie kell, mert csendes leállás lenne).

## 6. Javaslat: regisztrált ellenőrzés-lista

**Probléma:** új típusú teszt (fuzz, differential, beültetett hiba, e2e) ma új workflow-szerkezetet jelentene. **Javaslat:**
egy deklaratív lista, amelyből a tervező mátrixot állít elő. Minden ellenőrzésnek van azonosítója, felfedezője, költsége
és szála.

```yaml
# .ci/checks.yaml  (javaslat, nem létezik)
checks:
  - id: go-mutation
    discover: scripts/mutation_plan.py        # mit kell futtatni a diffből / --all
    run: scripts/gremlins_gate.py             # hogyan
    shardable: by-package                     # by-package | by-mutant | none
    threads: [pr, nightly, weekly]
    required: pr                              # melyik szálon kötelező
    cost: measured                            # a költség a korábbi futásokból jön
  - id: rust-mutation
    discover: scripts/mutation_plan.py
    run: cargo mutants --in-diff / --shard
    shardable: by-mutant
    threads: [pr, nightly, weekly]
    required: pr
  - id: security-advisories
    run: govulncheck + cargo-deny advisories
    shardable: none
    threads: [nightly]
  # később: fuzz, differential, seeded-defect, e2e — egy sor, nem új workflow
```

Új ellenőrzés belépése = egy sor + (ha kell) egy felfedező szkript. A szálak (PR / nightly / heti) és a kötelezőség a
listából jön, nem a workflow-k kézi szerkesztéséből. **Kockázat:** az egy-közös-tervező egyetlen hibapont, ezért
ugyanazt a védelmet kell kapnia, mint az alapvonalnak (bázis-commitból futtatás, tesztek, negatív kontroll).

## 7. Javaslat: költségalapú sharding

**Mért kiindulás.** Helyi Docker-mérésben a 26 csomag együtt 147 s, a legdrágábbak: `core/nexus/crypto` 60 s,
`core/nexus/iac` 26 s, `recorder`/`operator`/`cmd/relay` 9–9 s. A CI-ban ugyanez a `go` job 527 s, kb. 3,5-szer lassabb;
a csomagok aránya nem biztos, hogy ugyanaz. A Rust: `cargo mutants --shard k/4` darabszám szerint oszt (300 mutáns,
shardonként 75), a shardok ideje mégis 84–170 s között ingadozik, mert a mutánsok költsége eltér.

**Javaslat.**
1. Minden futás rögzíti a csomagonkénti időt (a `gremlins_gate.py` már kiírja) egy `cost-record` artifactba.
2. A tervező az utolsó sikeres FULL költségrekordjából osztja szét a csomagokat (mohó, legnagyobb először), a célidő
   a szálé (PR ≈ 10 perc), a shardszám a korlátig (6–8) nő.
3. A Rust-nál a darabszám szerinti `--shard` marad, amíg a szórás nem zavar; költségalapú elosztáshoz a
   `cargo mutants --list` kimenetét kellene a rekord szerint szétosztani (**nem próbáltam**).
4. A rekord csomagszintű, mérete a csomagok számával nő, nem a sorokéval.

## 8. Javasolt PR-sorrend és nyitott döntések

Sorrend (mindegyik kicsi, egy témájú):
1. A nightly/heti `go` job darabolása a PR-kapu chunk-logikájával (a `mutation_plan.py` `chunk()` már megvan).
2. A nightly `rust` shardolása a heti futás mintájára.
3. A Renovate-hiba jelentése ugyanabba a `ci_report.sh`-ba (a `401` ne legyen csendes).
4. A `verify.yml:140` fail-closed javítása.
5. `cost-record` artifact, majd a költségalapú elosztás.
6. `.ci/checks.yaml` és a közös tervező — csak a fentiek után, mert ez a legnagyobb.

**A tulajdonos döntései:**
- A `core/nexus/iac` küszöb tűrése (most 1 mutáns): emelje-e kettőre, vagy kapjon külön szabályt.
- A `mutation-pr.yml` (és a `baseline-guard`) módosításának védelme: a `pull_request` workflow a PR saját verziójából fut, tehát
  a védelmet egy PR kiveheti. Lezárás: CODEOWNERS + kötelező review, vagy szervezeti „required workflow".
- A `core/nexus/git` (65%) és a három demo-csomag (0%) sorsa: határidős javítás, vagy indokolt kivétel.
- A nightly időpontja nyáron (`30 0 * * *`): kézi átállítás, vagy a workflow két cronnal és időzóna-ellenőrzéssel.

## 9. Amit nem állítok

- Nem állítom, hogy a nightly *növekményes* ága nem üres diffnél jól viselkedik. Éles futása eddig kettő volt: a `--all` ág
  (`full=true`: Go 527 s, Rust 420 s, zöld) és a nulla diffes ág (helyesen kihagy). Az az ág, amelyben a `main` az előző
  nightly óta változott (`--base <előző sha>`, a Rust `--in-diff` darabszámlálással a `nightly.yml`-ben), a nightly
  workflow-ban még nem futott; ugyanezt a logikát a PR-kapu próbái és a heti FULL bizonyították, de más workflow-ban.
- Nem mértem a `mutation-pr` idejét nagy diffnél (a próbák kicsik voltak: 55 s), így a „10 perc" cél nagy PR-ra nem igazolt.
- A `.ci/checks.yaml` és a költségalapú elosztás javaslat; kód nincs.
- Az alapvonal egyetlen gépen (Docker `golang:1.26.10`) készült; a CI 1 mutánsnyit eltért (`git`).
- A GitHub korlátait (256 mátrix-job, 6 óra, 60 napos inaktivitás) a dokumentációból tudom, nem mértem.
- A Forms-repo logikáját a workflow-fejlécek és a ruleset alapján írtam le; a `proof-plan` belsejét nem olvastam végig.
