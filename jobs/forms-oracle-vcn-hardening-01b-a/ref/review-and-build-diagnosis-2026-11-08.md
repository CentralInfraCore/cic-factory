# #36 kódreview a `3b51580` fején + a WASM-build reprodukálhatóságának diagnosztikája

**Fontos:** a review-t ugyanaz az asszisztens végezte, amelyik a bizonyítékot mérte; ez NEM független a mérés oldalától. A külső review ettől függetlenül szükséges.
Minden alábbi szám `ORCH_MEASURED`, kivéve ahol jelölve van. Nincs commit, nincs aláírás, a repóban semmi nem módosult.

## A. Review-leletek
| # | Súly | Lelet | Mérés |
|---|---|---|---|
| F1 | közepes-alacsony, merge előtt javasolt | A `createdResourceID` csak az OCID-előtagot ellenőrzi. A `templatePath` az ID-t escape nélkül illeszti a későbbi aláírt útvonalba. A PR új, provider-vezérelt bemenetet ad neki (create-válasz `id` → a hívó visszaadja `binding.resource_id`-ként). | Átmegy a `createdResourceID`-n: `ocid1.vcn.oc1..a/../../subnets/x`, `…a?x=1#f`, `…a b`, `…a\nb`. A `ocid1.vcn.oc1..{a}` id-vel a `templatePath("/vcns/{vcnId}", id)` **2 mp alatt nem fejeződik be** (végtelen ciklus). A `templatePath` régi kód, nem része a diffnek. Valós OCI-id-kre (alfanumerikus, `.`, `-`, `_`) nem áll fenn; kihasználáshoz hamisított/kompromittált provider-válasz kell. |
| F2 | alacsony | Azonos típusú duplikált `id` kulcs csendben az utolsó értéket adja; a kis-nagybetűben eltérő `ID` kulcs is felülír. A S3-6 teszt neve/kommentje (`AmbiguousBody`, "if the body cannot be read unambiguously") túlállít: a vegyes típusú duplikátumot csak a dekóder típushibája fogja meg. | `{"id":"…a","id":"…b"}` → `succeeded`, `resource_id=…b`; `{"id":"…a","ID":"…b"}` → `succeeded`, `…b`; azonos érték kétszer → `succeeded`; két összefűzött objektum → `failed`. |
| F3 | informatív, látens | HTTP 202 (Q1): a három `role=create` művelet szerződése (`CreateVcn`, `CreateSubnet`, `LaunchInstance`) nem deklarál aszinkron viselkedést. VCN és subnet create **valós OCI-n igazolt**: `http_status: 200`, szinkron, nincs work request (`manual-verification.md`). A `LaunchInstance` create-ja `Execute`-on át valós OCI-n a repó dokumentációja szerint **nincs mérve** (csak a `poll` egy élő LaunchInstance work requestre). Egy 202 + csak work request, id nélküli create `failed` lesz (a `work_request_id` megmarad, de az üzenet "created"-et állít), korábban `accepted` lett volna. Ezt csak egy mock-only teszt rögzíti. | A kód és a dokumentáció olvasása; `Execute` 978–1011., `executeOne` 1019–1050. |
| F4 | doksi | A `provider-abi.md` informális alakja `execution-result.provider_metadata.resource_id`; a megvalósított alak `steps[].resource_id`. A PR a dokumentumot nem igazítja. | `grep resource_id docs/design/specs/provider-abi.md` |
| F5 | megjegyzés | A meglévő `TestHostLoadExecute` mockját a PR kiváltja az általánosított mockkal (zöld, de a reviewer olvassa át mint meglévő teszt módosítását). A három valódi WASM `Call` teszt a CI-ben várhatóan SKIP-pel áll meg (nincs `CIC_MODULE_WASM_PATH`): a WASM-bizonyíték a lokális mérésből jön, nem a CI-ből. (A CI-naplót nem olvastam.) | — |

Pozitív, mért: a production hívási lánc; nincs retry; a nem-create kimenet bájtazonos; a három WASM-teszt valóban lefut (`IgnoredGoFiles` nem tartalmaz saját tesztet); mindkét CI-futás a `3b51580`-ra `completed success` (GitHub-jelentés).

**Összkép:** valós OCI-id-kre és a verifikált VCN/subnet create-re nem találtam blokkoló hibát. Az F1 és F2 kis production-keményítést indokol merge előtt (a döntés a tiéd). Az F3 hatóköri állítás: a `LaunchInstance` create-ja nem igazolt.

## B. WASM-build reprodukálhatóság (diagnosztika)
**Helyesbítés:** a PR korábbi mondata ("a `buildHash` reprodukálható buildet feltételez") hibás volt. A repó bizalmi modellje (`release-artifact.md`, `mk/wasm.mk`, #2 issue) kifejezetten *integritást*, nem reprodukciót ellenőriz. A PR-leírás javítva.

| Kérdés | Eredmény |
|---|---|
| Azonos fa, 4 build | 4 különböző teljes-fájl SHA-256 |
| Mi tér el? | Csak `.debug_info`, `.debug_line`, `.debug_pubnames`, `.debug_pubtypes` (azonos méret). A `code` (255 190 B), `data` (107 881 B), `type`, `import`, `function`, `export`, `element`, `name` mind a négyben **bájtazonos**. |
| Hol? | `.debug_pubnames`: ugyanaz a 3343 név más sorrendben; a cgo `main._Cgo_malloc$funcaddr` szimbólum helye mozog; `.debug_info` 316 bájt (DIE-eltolások). |
| `-no-debug` | 3 azonos build (`249f447c8d13c84b…`, 382 569 B), de a `code` is más, mint a committolté: **nem drop-in** az aláírt artefaktum reprodukálására. |
| A committolt `module.wasm` forrás-commitja | `17c8549` (2026-08-05). Ennek újraépítése a projekt parancsával a builder image-ben a committolt, aláírt bináris **teljes végrehajtható részét bitre reprodukálja**, kétszer. Csak a DWARF tér el. |
| A követett WASM a `devel`-en | **már elavult**: a `04c2482` 29 commit-tal előrébb tart, a guest-forrás változott (`observed.go` +167, `provider.go` +20); a `04c2482` újraépítésének code/data mérete eltér a committoltól (253 972 vs 253 642 B code). |
| Ok | **Nem döntött.** Összhangban van a repó cgo-szimbólumsorrend-hipotézisével, de azonos fa ismételt építése is eltér, tehát nem csak útvonal- vagy könyvtársorrend-hatás. A mechanizmust (pl. map-iteráció) nem igazoltam. |

Lehetséges irányok (NEM tesztelt, nem engedélyezett, release-döntés): a `buildHash` a debug-szekciók nélküli (kanonikus) tartalomra; post-build szekció-eltávolítás (a `-no-debug` helyett, mert az a kódot is változtatja); vagy a jelenlegi integritás-modell megtartása a #2 szerint.

## Még nincs meg
Független (külső) review; a F1/F2 döntés; Q3 `NOT MEASURED`; a CI-napló nem olvasott; a `LaunchInstance` create valós OCI-bizonyítéka; merge, WASM-release, Factory-lezárás: HOLD.
