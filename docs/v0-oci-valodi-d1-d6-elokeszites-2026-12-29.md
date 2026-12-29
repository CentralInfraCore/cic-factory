# v0 valódi OCI D1–D6 — előkészítés (2026-12-29, TERV; OCI-hívás, IAM-módosítás, írás és merge nélkül)

Alap: a **Baseline 08** (cic-demonstrations PR #13, a mért tartalom `9fb857e`, nem módosul) és a 0.3-as specifikáció (vázlat, sha256 `56d187e0…`, a scratchpadben; a repóban még nincs). Ez a dokumentum **nem GO-kérés**: azt mondja meg, mi áll készen, mi dönthető, és mi nincs mérve. Minden érték „mért” csak ott, ahol a forrást megneveztem; ami nem, **[M]**-mel jelölt.

## 0. Ami a kritikus úton áll: az idő
| anyag | lejár (UTC) | most hátra |
|---|---|---|
| primitives `v0.2.1` rekord: szerzői tanúsítvány | 2026-12-31 13:22:59 | ≈ 40 óra 40 perc (számolva 2026-12-29 20:37 UTC-től) |
| ugyanennek a CIC Source CA tanúsítványa | 2026-12-31 13:22:39 | ≈ 40 óra 40 perc |
| a három `-src2027` séma és a három correspondence (szerzői / Source CA / Root) | 2027-12-30 13:50:53 / 2027-12-31 14:03:29 / 2027-12-31 23:59:59 | több mint egy év |
A tanúsítványvégeket az aláírt fájlokba ágyazott PEM-ekből olvastam ki most (`openssl x509 -enddate`). A primitives-rekord tehát **2026-12-31 13:22:39 UTC után `Current` módban nem ellenőrizhető**: a valódi futásnak és a bizonyíték keletkezésének ezen belül kell megtörténnie (P-1), vagy új, 2027-es primitives-kiadás kell (P-2: külön repó és PR, új pinek). **Döntés (tulajdonos): P-1 a 40 órán belül, vagy P-2.** A tulajdonosi előkészítő lépések (§7) idejével együtt P-1 csak akkor reális, ha a futás 12-30-án reggel megkezdődhet.

## 1. Pinek (jelölt, nem élő)
Fájl: `docs/v0-real-chain/env/PINS.v0-d1d6.candidate.env` (titkot nem tartalmaz).
| elem | érték | állapot |
|---|---|---|
| Relay | `982c4c2f636e1b74baf3a1a4665747f3dab61876` (PR #348, nem mergelve; a `17845870e6a6`-ot követő CI-javítás: hermetikus tesztek az end-binding útra, companion-YAML) | az első CI-futás (`17845870`) piros volt: companion-ellenőrzés, `cmd/relay` coverage 89,4 % (min. 90 %), és emiatt a `completeness`/`mutation-pr`. Helyben a javítás után 90,1 %, a companion-ellenőrzés tiszta. **A pin csak a `982c4c2` zöld CI-ja után végleges** |
| Oracle modul / WASM | modul `5644888`, `oracle-module-e135.wasm` sha256 `3b8bd8f9…` (a Baseline 08 készlete) | **döntés**: a PINS.real.env a `f04o` készletet (`88f8f10`, `479fa652…`) hordozza; hogy az ismer-e `create_vcn`-t, **[M]**. A Baseline 08 készletével a VCN-létrehozás és a lezárás szintetikusan mért, **valódi OCI ellen a Relay-láncon át egyik sem** |
| kiértékelő | `16089aba…` | mért, változatlan |
| Go image | `golang@sha256:18ca4da3…` | változatlan |
| séma-release (`-src2027`) | compute `368e8259…`, network-space `2b71c0af…`, subnet `4c3763b6…` | aláírt, offline mérve (12-28) |
| correspondence (aláírt, 12-28) | network-space `82ffb215…`, subnet `a50e47fe…`, compute-resource `de6e5250…` | kész; a Relay `ParseCorrespondence`-e és a `verify_release_signature` elfogadja (12-28 mérés) |
| policy | `registry-trust-policy-v0-real.json` `5de8a199…`; primitives-rekord `e5d8268a…` | a hat 2027-es elemet és a rekordot 12-31 13:22 UTC előtt befogadja |
| indító-paraméterek | `instance-params-v0-d1d6.candidate.json` `951b45c6…` | az `instance-params-micro.json` (`15e501ca…`) **egyetlen mezőben tér el**: `vcn_name` = `cic-v0-vcn` |
| író IAM | `writer-v0-d1d6.candidate.json` `80ec2035…` | lásd §3 |
A `relay-up-real.sh` `write` fázisa a régi GO pinjeihez kötött (`15e501ca…`, `8bd0ace…`): **új pinhez új, digest-kötött GO és a script pin-sorainak frissítése kell**, ezt nem tettem meg.

## 2. Az erőforrások és az indító-paraméter-fájl
Az új v0-erőforrások **külön VCN-ben** élnek; a meglévő `cic-poc-m1` VCN-hez (és a benne korábban adoptált anyaghoz) a futás nem nyúl.
| szerep | OCI-név | paraméterek |
|---|---|---|
| `prod-vcn` | `cic-v0-vcn` | `10.0.0.0/16`; `freeformTags`: `env=prod`, `team=net` |
| `prod-subnet` | `prod-subnet` | `10.0.1.0/24`, privát (`prohibitPublicIpOnVnic=true`), `env=prod`; a VCN alapértelmezett route table / security list / DHCP-je |
| `prod-instance` | `prod-instance` | `VM.Standard.E2.1.Micro` (a 12-28-án sikeresen mért Always Free), AD-1 `GZpn:EU-FRANKFURT-1-AD-1`, boot volume 50 GB, image Oracle Linux (a `15e501ca…` fájl `imageId`-ja), publikus IP nincs, SSH-kulcs nincs, `env=prod` |
A `vcn_name` mezőt a valódi indító-paraméter olvasója (`cmd/relay/demo_real_params_test.go`) a futás VCN-jének logikai nevéül használja: a jelölt fájl ezt `cic-v0-vcn`-re állítja, minden más bájt azonos. A CIC saját marker-tagje (`cic_approval`) bizonyíték, nem kívánt állapot (a Baseline 08 szerint).

## 3. IAM-különbség (csak a javaslat, **nem hajtom végre**)
Az élő író policy (`writer.json`, `aae2293e…`, 12 statement, mért 12-28) a VCN-re csak `VCN_READ / VCN_ATTACH / VCN_DETACH`-t ad. A jelölt (`writer-v0-d1d6.candidate.json`) **egyetlen sort** módosít:
```
- … manage vcns … where any {VCN_READ, VCN_ATTACH, VCN_DETACH}
+ … manage vcns … where any {VCN_READ, VCN_CREATE, VCN_ATTACH, VCN_DETACH}
```
- **`VCN_CREATE`**: a `create_vcn` (D6) miatt kell. Az Oracle core-policy referencia a `VCN_CREATE` és `VCN_DELETE` jogosultságokat a `manage vcns` részeként nevezi meg ([Details for Verb + Resource-Type Combinations](https://docs.oracle.com/en-us/iaas/Content/Identity/policyreference/corepolicyreference_topic-Details_for_Verb__ResourceType_Combinations.htm)).
- **`VCN_DELETE` NEM kerül be.** A kért „törlés” a demonstrációban két helyen fordul elő, mindkettő tulajdonosi: D4 (a három erőforrás külső törlése) és a végső takarítás. A CIC a D4-ben nem ír és nem töröl, a D6 csak létrehoz. Így a futás íróidentitásának nincs törlési joga a VCN-re. Ha a tulajdonos a takarítást is a CIC-en át akarja, `VCN_DELETE` külön, tudatos bővítés.
- **[M] A VCN alapértelmezett komponensei** (route table, security list, DHCP options) a VCN létrehozásával jönnek létre. A kapott oldalak a külön komponens-létrehozás jogát (`DHCP_CREATE` + `VCN_ATTACH` stb.) írják le, az alapértelmezettek létrehozásához szükséges jogot **nem találtam meg**. Ez csak a `create_vcn` éles hívásán dől el. Kezelés: az első írás a `create_vcn`; bukásnál megállás, újrapróba nélkül, a tulajdonos dönt a bővítésről; maradék-erőforrás a tulajdonosi takarítással.
- **A tulajdonosi írások** (D1 bootstrap, D3 három külső változtatás, D4 törlés, takarítás) a tulajdonos saját OCI-identitásával (`POC` profil) mennek, **nem** az író identitással, és nem kérnek IAM-változást. A megfigyelő policy (`observer.json`, `a8954ea8…`) változatlan.
- A bővítés **tulajdonosi lépés**; nem hajtottam végre, nem is kértem.

## 4. A forgatókönyv a valódi OCI-n
Az író identitás írásai: D6 három `create`. Minden más írás tulajdonosi, a CIC számára „külső”. A számláló: CIC-írás D1–D5 = 0, D6 = 3.
| fázis | történik | ki ír |
|---|---|---|
| D1 Bootstrap | a tulajdonos a „történeti állapotot” OCI CLI-vel létrehozza: VCN `cic-v0-vcn`, Subnet, Instance (a §2 szerint) | tulajdonos |
| D2 Observe | három tulajdonosi adoptálás (az író identitás olvas), S0 snapshot | CIC: 0 írás |
| D3 Evolve | **három külső változtatás**: (1) VCN `team=net` → `net-a`, snapshot S1; (2) Instance `env=prod` → `stage`, S2; (3) VCN `team=net-a` → `net-b`, S3 | tulajdonos |
| D4 Delete | a tulajdonos törli az Instance-t (terminate, boot volume törlésével), a Subnetet, a VCN-t, **ebben a sorrendben**; a Relay mindegyik lezárása bizonyítékon (a lezárás előtt a VCN lezárása a függői előtt `HAS_DEPENDENTS`); S4 = megerősített hiány | tulajdonos; CIC: 0 írás |
| D5 Select and promote | **S2** kiválasztása (nem S3, nem S4), próbafutás `--authorise` nélkül, promóció az `intent` ágra | CIC: 0 írás |
| D6 Reconstruct | `--authorise`: `create_vcn` → `create_subnet` → `create_instance`; S5 snapshot | CIC: 3 írás |
**Fontos tulajdonosi buktató:** az OCI CLI `--freeform-tags` frissítése a **teljes** tag-készletet cseréli. A D3 minden lépésénél az összes meglévő tag megadandó (VCN: `env`, `team`, `cic_approval`; Instance: `env`, `cic_approval`), különben a CIC marker-tagje elvész, és a megfigyelés eltér.
**[M] Valódi OCI-n még nem mért:** (a) a lezárás bizonyítéka, miközben a terminated Instance órákig listázva marad (a bíró `TerminalStates`-szel kezeli, a szimulátor viszont az objektumot eltávolítja); (b) a 65536 bájtos válaszkorlát a terminated Instance listájával; (c) a `create_vcn` éles útja (§3); (d) az Instance publikus címének hiánya.

## 5. S2 kiválasztása és a rekonstruált állapot elfogadási feltételei
A rekonstruált állapot (S5) akkor **fogadható el**, ha **mind** igaz:
1. `v0_compare.py`: `MATCH`, nincs eltérés a név, cidr, shape, availability domain, tag (a marker nélkül) és reláció mezőkön az S2-höz képest;
2. az új OCID-k mind különböznek a régiektől; az új Subnet az új VCN-ben van, az új Instance az új Subnetben (a relációt a Relay saját olvasása igazolja);
3. **az S3-tól pontosan a VCN `team` taggel tér el** (S2: `net-a`, S3: `net-b`): ez bizonyítja, hogy a kiválasztott állapot épült vissza, nem az utolsó;
4. a CIC-írások száma D1–D5 alatt 0, D6 alatt 3;
5. offline: mind a 9 csomag (3 adoption, 3 create, 3 binding) `ACCEPTED`, a 3 lezárás a ledgerhez képest 0 hibával;
6. az OCI-n **független olvasással**: az Instance VNIC-jén nincs publikus cím (ez a szimulátoron „nem látszik”, itt külön mérés, nem a Relay olvasása); a Subnet privát;
7. a Baseline 08 mért értékei nem lazulnak: a mutációs és docgate-kapuk a végleges Relay-commiton zöldek.
Ami **nem** állítható akkor sem: az Instance verdiktje a dokumentált okból INCOMPLETE marad (cpu/memória/disk/spot `unprovable`); a workload-adat és az image-tartalom nem része az állapotnak.

## 6. A három egyidejű nézet
`docs/v0-real-chain/views-v0.sh <iac-repo> <compartment-ocid>` (csak olvas, **nem futtattam**): egy tmux-ablak három panellel — (1) OCI: VCN/Subnet/Instance lista és állapot (OCI CLI `list`, 5 másodpercenként, `POC` profil); (2) Git: az `state` és `intent` ágak gráfja az IaC-repóban; (3) Relay: a `cic-real-relay` konténer logja. A nézetek a futás közben mutatják, hogy a CIC-írás D5-ig nem jelenik meg a Relay-logban, miközben az OCI-oldal a tulajdonosi írásokra változik.

## 7. Futtatás idején ellenőrzendő bizalmi anyagok (a lista, nem az ellenőrzés eredménye)
| ellenőrzés | mikor | forrás |
|---|---|---|
| primitives-rekord érvényes (< 2026-12-31 13:22:39 UTC) | a futás elején **és** a végén, a bizonyíték-ellenőrzés előtt | a rekord PEM-je; `verify-real.sh` |
| a hat 2027-es elem és az egyesített policy | futás előtt | `registry-trust-policy-v0-real.json` `5de8a199…` |
| író Vault-token: 2 órás, a futás kezdetén ≥ 90 perc hátra | a futás előtt | `writer-vault-setup.sh` |
| `swapoff -a`, titkosított tár nyitva, Vault feloldva | a futás előtt | `relay-up-real.sh` ellenőrzései |
| az író API-kulcs ujjlenyomata `f5:24:12:26…` egyezik a Vaultéval | a futás előtt | a pin-dokumentum szerint |
| a Relay-commit zöld CI-n áll | a pin rögzítése előtt | PR #348 |
Utána: token visszavonása és az ellenőrzése, csak azután Vault/tár zárása, IAM visszaállítása, `swapon -a`.

## 8. Építendő (nem fejlesztés a v0-hoz, csak a valódi futás összekötése) és döntések
| # | tétel | kell hozzá |
|---|---|---|
| B-1 | a Relay CI zöldítése: a javítás kész és pusholva (`982c4c2`), a CI-futás eredménye hátra | a kapuk küszöbe változatlan |
| B-2 | a `v0-orchestration/demo/run_d1_d6.sh` valódi változata: a szimulátor-lépések (`world_edit.py`) helyett tulajdonosi szünetek a D1/D3/D4 pontokon, a driver a `drive-real.sh` útján | a szkriptek szerkezete változatlan; a harness `drive.sh` helyett `drive-real.sh` |
| B-3 | `relay-up-real.sh` pin-sorai az új GO digestjeire | új GO |
| D-1 | **P-1 vagy P-2** (§0) | tulajdonos |
| D-2 | Oracle modul/WASM készlet (§1) | tulajdonos, a mérés után |
| D-3 | `VCN_DELETE` az íróra (alapértelmezés: nem) és a `VCN_CREATE` bővítés jóváhagyása (§3) | tulajdonos |
| D-4 | a `cic-v0-vcn` név és a CIDR-ek (§2) | tulajdonos |
Ami nem változik: a jogosultsági és bizonyítási határok, a Baseline 08, az új rendszerfunkció hiánya. **Valódi OCI-hívás, IAM-módosítás, merge: HOLD.**
