# v0 valódi OCI D1–D6 — közvetlen előkészítés és futtatási checklist (2026-12-29)

**Állapot:** előkészítve, **nem futtatva**. Nincs OCI-hívás, nincs IAM-módosítás, nincs Vault-használat az előkészítésben; a kétórás writer token **nem létezik**. Új funkció nincs: csak pinek, bekötések és a tulajdonosi parancsok. A GO-k (IAM, token, valódi futás) a tulajdonosé.

## 1. Végleges pinek (`v0-2026-12-18/real-chain/PINS.v0-d1d6.env`, sha256 `6b77c6ff824e5058…`; másolat: `docs/v0-real-chain/env/`)
| tétel | érték |
|---|---|
| Relay | `c6fe78b0cab93a8ac97881ddf8f0aa2f9359a239` (a #348 merge-commitja a `main`-en), fa `754141638faee98a…` **azonos** a mért `982c4c2f…` fájával; tiszta worktree `_wt/relay-v0-d1d6` |
| Relay-bináris | a futásra épített `relay` sha256 `e2804a5a9620923f…`, **egyezik** a szintetikus futások binárisával (ugyanaz a fa) |
| Oracle modul / WASM | `88f8f105c8b5a9096ae608f657f154d67f58a145` / `479fa6520802d681…` (f04o; a `create_vcn` hostsign-művelet a release-ben jelen van, a helyi szintetikus kontroll zöld) |
| kiértékelő | `16089aba96fd69741b93f014008d6bc97d4646e239fba8c75b3def47f81c9eef` |
| primitives | v0.2.2 rekord `b41dd25bec1c03eb…`, kiadási commit `534d8f2`, tag `primitives/@v0.2.2`; a Relay befogadja (2026-12-29, 2027-01-05, 2027-12-01) |
| policy | `registry-trust-policy-v0-real.json` `5de8a19953f37ac8…` |
| sémák / correspondence-ek (2027-es lánc) | network-space `2b71c0af…`/`82ffb215…`, subnet `4c3763b6…`/`a50e47fe…`, compute `368e8259…`/`de6e5250…` |
| **launch-paraméter fájl** | `real-chain/instance-params-v0-d1d6.json` sha256 **`951b45c6184ae3780bdff2fa17640679b8c5b1de2003988c9a0aae6e9fede417`**; a `release-real.sh`, a `relay-up-real.sh` (írási fázis) és a futtató script is ezt a fájlt használja és a digestet **minden használat előtt ellenőrzi**; az egyetlen eltérés a `15e501ca…`-hoz képest a `vcn_name: cic-v0-vcn` |
| íróként használt IAM | `writer-v0-d1d6.candidate.json` `80ec203542ceee32…` (lásd 3.) |
**`relay-up-real.sh` pinek:** az írási fázis ellenőrzése a régi, beégetett GO-pinek helyett a pins-fájlból jön (`WRITE_GO_RELAY_COMMIT`, `WRITE_GO_INSTANCE_PARAMS_SHA256`); pins-fájl ezek nélkül (a korábbi `PINS.real.env`) **elutasítva**, rossz params-digest vagy piszkos Relay-fa elutasítva. Mérve: új pinekkel a script a zárt tárnál áll meg (`STOP: the store is not open`), régi pinekkel és rossz paraméterfájllal `REFUSED`.
**Frissen épített futási könyvtár** (`$XDG_RUNTIME_DIR/cic-real-v0d1d6`): a korábbi valódi futás binárisa, sablonja és release-ei **nem** használódnak újra. Az offline release-építés (`v0d1d6-check`) lefutott: relay, kinds, mindhárom kind policy-ja és `max_response_bytes 65536`.
**D1-függés:** a VCN OCID-ját az owner D1-e hozza létre, ezért a release **D1 után** épül: a futtató script a régi target-fájlból csak a `resource_id`-t cseréli, a digestet és a változást naplózza.

## 2. Mi van (ported), és mi nincs mérve
- `v0-orchestration/demo/run_d1_d6_real.sh`: a szintetikus futtató portja; D1/D3/D4/D5-megerősítés tulajdonosi szünet, a driver `drive-real.sh` (új: kérésfájl-támogatás az `end:*` lépésekhez), a csomag-ellenőrzés `packages-verify-real.sh`. **Nem futott valódi relay ellen**; csak `bash -n` és az orchestration 10/10 offline tesztje.
- **Nem mért (`[M]`) a valódi OCI-n:** `CreateVcn` (D6) a VCN alapértelmezett route table/security list/DHCP létrehozásához kér-e további jogot (`VCN_CREATE` mellett); a TERMINATED Instance miatti lista mérete (korlát 65536); a `list_instances` `displayName`-re az előző, TERMINATED `prod-instance`-t is visszaadja D6-ban, és a Relay ezt kezeli-e; E2.1.Micro kapacitás; a `where any {request.permission=…}` szintaxis (az első alkalmazás a próba).
- **Provider-írások száma:** a futtató nem számolja; a függetlenséget az OCI audit-napló adja (`owner-v0.sh audit-writes`: D1–D5 alatt a writer nem-GET hívásai 0, D6 után 3). Az audit-napló percekkel késik.
- Megállási szabály: bármely eltérésnél megállás, **újrapróba nélkül**; a Relay fut marad vizsgálatra, lezárás a checklist szerint.

## 3. Minimális IAM-bővítés (alkalmazása a tulajdonosé)
Az író policyja a 12-28-i `writer.json` (`aae2293e…`) **egyetlen** statementében tér el: a `manage vcns … where any {…}` listába **`VCN_CREATE`** kerül. Nincs `VCN_DELETE` (a D4/cleanup törlések tulajdonosi), nincs `VCN_UPDATE`, nincs tenancy-szintű jog; a megfigyelő (`observer.json`, `a8954ea8…`) változatlan. Mérve: 12 statement mindkettőben, 1 különbség, a fenti. Ha a D6 `create_vcn` jogosultsági hibát ad (mellék-erőforrások), **megállás**; a bővítés (`ROUTE_TABLE_CREATE`, `SECURITY_LIST_CREATE`, `DHCP_CREATE`) új GO.

## 4. A tulajdonos parancsai (`owner-v0.sh`; saját `POC` profil, **nem** a writer identitása; `--freeform-tags` mindig a teljes térképpel)
| lépés | parancs | mit csinál |
|---|---|---|
| D1 | `RUN=… ./owner-v0.sh d1` | `cic-v0-vcn` 10.0.0.0/16 (env=prod, team=net), `prod-subnet` 10.0.1.0/24 privát, `prod-instance` E2.1.Micro AD-1 50 GB, publikus IP nélkül; az OCID-okat a `$RUN/owner/ocids.env`-be írja |
| D3a / D3b / D3c | `d3a`, `d3b`, `d3c` | VCN `team=net-a`; Instance `env=stage`; VCN `team=net-b` |
| D4 | `d4` | Instance terminate (boot volume nem marad), Subnet, VCN törlése |
| cleanup | `cleanup` | a D6-ban a Relay által létrehozott három objektum törlése (`objects-new.json`) |
| független olvasás | `state`, `audit-writes` | az OCI aktuális állapota (csak lista); a writer nem-GET hívásai a D1 óta |
A szkript a launch-paraméter fájl digestjét futás előtt ellenőrzi.

## 5. Három egyidejű nézet
`views-v0.sh $RUN/iac <compartment-ocid>` (tmux, csak olvasás): **OCI** (VCN/Subnet/Instance lista 5 mp-enként, `POC` profil), **Git** (`state` és `intent` ág gráfja az IaC-repón), **Relay** (a relay a naplóját a konténer `/run-demo/relay.log` fájljába írja, ezért `docker exec … tail -F`, nem `docker logs`; ezt javítottam).

## 6. Futtatási checklist (egyetlen, sorrendbe rendezve; T = a tulajdonos, A = én)
**Előtte (bármikor, nincs OCI):**
1. (A) pinek, digestek, tiszta fák ellenőrzése; `python3 -m unittest` az orchestrationban 10/10. *Kész 2026-12-29.*
2. (T) a három kiadás-előtti GO: IAM-bővítés alkalmazása; kétórás writer token; a valódi futás. **Külön, kimondott GO-k.**

**A futás napján:**
3. (T) `sudo swapoff -a`, a titkosított tár megnyitása (`m1_evidence_store.sh open`). **Utána ellenőrizd, hogy a commit-aláíró Vault (18200) még válaszol** (a 12-28-i futáson a swapoff/nyitás után nem válaszolt).
4. (T) `docker start cic-m1-vault`, unseal ha kell; a `transit-m1/keys/cic-poc-writer-oci` kulcs megvan, ujjlenyomata `f5:24:12:26:…` (a `writer-vault-setup.sh` ellenőrzi).
5. (T) IAM: csoport/user/API-kulcs/policyk a `writer-v0-d1d6.candidate.json` és az `observer.json` szerint (`oci iam policy create … --statements file://…`); elutasított statementnél az üzenetet add vissza, szélesítés nélkül javítom.
6. (A, olvasás) az író és a megfigyelő hozzáférésének ellenőrzése; a policy-lista digestje.
7. (T) **közvetlenül a futás előtt** `writer-vault-setup.sh` → 2 órás futási token a tárban (≥ 90 perc hátralévő idővel indulj; a terv ~45 perc).
8. (T) `RUN=$HOME/…/v0-runs/real-1` (új, absztrakt abszolút útvonal), a `views-v0.sh` egy másik terminálban.
9. (A/T) `PINS_FILE=…/PINS.v0-d1d6.env V0_REAL_ENV=…/real-chain/env run_d1_d6_real.sh $RUN` — **D1**: a szkript megáll, (T) `owner-v0.sh d1`; Enter.
10. a szkript buildeli a release-t (a D1-es VCN OCID-jával), indítja a relayt `write` fázisban (pin-ellenőrzés), adoptál, S0.
11. **D3** (T): `d3a` → Enter → S1; `d3b` → S2; `d3c` → S3. Minden Enter előtt az OCI-nézet mutassa a változást.
12. **D4** (T): `d4` → Enter; a szkript a három ending-et rögzíti (a VCN a függők előtt `HAS_DEPENDENTS`-szel elutasítva), S4.
13. **D5**: promóció S2-ből, száraz futás (nem küld). (T) `owner-v0.sh audit-writes` — a writer nem-GET hívásai **0** (várj pár percet az audit-naplóra). Enter = az első Relay-írás.
14. **D6**: a Relay három `create`-et küld (VCN, Subnet, Instance), S5, összevetés (`MATCH`, S3-tól 1 mezőben tér el), csomagok és endingek offline.
15. (T) `owner-v0.sh audit-writes` — a writer nem-GET hívásai **3**; `owner-v0.sh state` — az OCI-n a három új objektum, az Instance-nak nincs publikus IP-je (független olvasás).
**Lezárás (T, ebben a sorrendben):**
16. `owner-v0.sh cleanup`; `state` — nincs élő objektum (a TERMINATED listázva maradhat); boot volume: `[]`.
17. **a writer token visszavonása és az ellenőrzése**, csak utána a Relay-konténer leállítása, a Vault és a tár zárása; a bizonyíték (`$RUN`, `$XDG_RUNTIME_DIR/cic-real-v0d1d6/rel/…` nélkül titok) a titkosított tárba, digestlistával.
18. IAM visszaállítása (policyk, csoport, user, API-kulcs törlése); `swapon -a`.
19. (A) a naplózás: a futás mért/nem mért szétválasztással, a hiányzó `[M]` pontok lezárásával; a `v0_compare`, `endings`, `packages` kimenetei a baseline-hoz hasonló rekordba.
**Megállási pontok:** bármely `FAILED:` sor; a `HAS_DEPENDENTS` elmaradása; D1–D5 alatt nem 0 író-hívás; D6 `create_vcn` jogosultsági hibája; `RESPONSE_TOO_LARGE`; kapacitás-hiba az Instance létrehozásnál. Ilyenkor nincs újrapróba: token visszavonás (17.) és lezárás.
