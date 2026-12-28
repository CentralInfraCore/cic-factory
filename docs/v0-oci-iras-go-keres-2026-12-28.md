# v0 valódi OCI PoC — írási GO-kérés (előkészítés, 2026-12-28)

**Állapot: kérés, nem végrehajtás.** Ebben a körben nem történt IAM-módosítás, OCI-írás és új OCI-hívás. A GO-kérés a tulajdonos explicit jóváhagyására vár; a költség és a nem mért pontok alább külön jelölve.

## 1. Kiindulás (mért: `docs/v0-oci-read-preflight-eredmeny-2026-12-28.md`)
- Tenancy-profil `POC`, eu-frankfurt-1, compartment `cic-poc-m1`; benne 1 VCN `cic-poc-m1` (10.0.0.0/16 és 10.1.0.0/16, tagek `env=prod`, `team=net`), **Subnet és Instance nincs**.
- IAM most: `cic-m1-observers` csoport egyetlen szabálya: `inspect vcns in compartment cic-poc-m1`. Más compartment-szintű policy nincs.
- Séma-bizalom: mindhárom séma (VCN, Subnet, Instance) a valódi 2027-es láncon, az aktív policy-val befogadott; a modul az M1 demó-bizalmán marad (nem valódi lánc).

## 2. Erőforrások (a mért forgatókönyv paramétereivel: `v0-2026-12-18/demo/provider-sim/world-four.json`)
| erőforrás | ki hozza létre | paraméter |
|---|---|---|
| VCN | **meglévő, adoptáljuk** (nem hozunk létre, nem törlünk) | a `cic-poc-m1` VCN |
| Subnet `prod-subnet` | **a CIC** (`create_subnet`) | 10.0.1.0/24, **privát** (`prohibitPublicIpOnVnic=true`), tag `env=prod` |
| Instance `prod-instance` | **a CIC** (`create_instance`) | `VM.Standard.E4.Flex`, 2 OCPU, 16 GB, boot volume 50 GB, tag `env=prod`, **publikus IP nincs** |
Nincs internet/NAT gateway, route/security list módosítás, SSH-kulcs, publikus IP. OCI CLI-vel előre semmi nem jön létre.

**Nem mért, nyitott paraméterek** (csak olvasó lekérdezéssel kapható; ehhez külön, szűk olvasási GO kell): availability domain neve, image azonosító (a world-ben szimulált), az E4 Flex szolgáltatási kerete (limits) a compartmentben. Ha az E4 Flex nem elérhető, a shape-váltás a szerződést (pinelt kérés) érinti: ilyenkor megállok és visszakérdezek.

## 3. IAM-változások (a tulajdonos hajtja végre; javasolt szövegek, az erőforrás-típus és ige helyességét OCI-doksival végrehajtás előtt ellenőrizni kell: ez **nem mért**)
**Megfigyelő** (`cic-m1-observers`; marad az `inspect vcns`), plusz csak olvasás a compartmentben:
- `Allow group cic-m1-observers to read subnets in compartment cic-poc-m1`
- `Allow group cic-m1-observers to read instances in compartment cic-poc-m1`
- `Allow group cic-m1-observers to read vnic-attachments in compartment cic-poc-m1`
- `Allow group cic-m1-observers to read volume-family in compartment cic-poc-m1` (boot volume és csatolása)

**Írási identitás** (új user + csoport `cic-poc-writers`, új API-kulcs, a privát kulcs a Vaultban, mint az M1 megfigyelőnél):
- `Allow group cic-poc-writers to manage subnets in compartment cic-poc-m1`
- `Allow group cic-poc-writers to manage instance-family in compartment cic-poc-m1`
- `Allow group cic-poc-writers to use vnics in compartment cic-poc-m1`
- `Allow group cic-poc-writers to use volume-family in compartment cic-poc-m1` (a boot volume az instance törlésével együtt megy)
- A VCN címkéjének visszaírásához (`update_vcn`, a mért drift-helyreállítás) a legszűkebb jog a **nyitott pont**; `manage vcns` nem kerül kiadásra, VCN létrehozás/törlés **nincs** a jogok között. Ha az `update_vcn` a VCN-en nem megoldható szűkebb joggal, a VCN-driftet a tulajdonos hozza és állítja vissza (mint az M3-ban), és a CIC-írás csak Subnetre és Instance-re szól.
- Nincs tenancy-szintű jog; minden szabály a `cic-poc-m1` compartmentre szól. Az írási identitás a Relay Vault-aláírású hívásaihoz kell; a megfigyelő és az író kulcsa külön.

## 4. Műveletek (összes OCI-írás, a mért sorrend; minden írás saját Decision + Approval + egy provider-írás)
1. adoptálás (olvasás) · 2. `create_subnet` · 3. `create_instance` · 4. megfigyelés (olvasás) · 5. külső drift a tulajdonos által (tag az OCI-ban, nem a CIC írja) · 6. megfigyelés (DRIFT) · 7. engedélyezett helyreállítás (`update_subnet`/`update_instance` tag) · 8. függőségvédelem: a Subnet törlése Instance mellett a CIC-ben **elutasítva, provider-írás nincs** (az OCI maga is 409-et adna) · 9. `delete_instance`, `delete_subnet` · 10. újralétrehozás (`create_subnet`, `create_instance`) · 11. offline evidenciaellenőrzés · 12. **végső takarítás: `delete_instance`, `delete_subnet`** (a VCN marad, ahogy volt).
Összesen legfeljebb 2+2+2+2+2 = 10 provider-írás (create 4, update 2, delete 4). Az Instance verdiktje INCOMPLETE marad (dokumentált korlát: spot és a hálózati interfészek az eredeti sémából megnevezett hiányok).

## 5. Költség (becslés, **nem ellenőrzött**: listaár emlékből, a tényleges árat az OCI költségbecslőn kell megnézni)
E4 Flex ≈ 0,025 USD/OCPU-óra + ≈ 0,0015 USD/GB-óra → 2 OCPU + 16 GB ≈ **0,074 USD/óra**; boot volume 50 GB ≈ 1,3 USD/hónap ≈ 0,002 USD/óra. Egy többórás futás ≈ **néhány tized USD**; ha véletlenül futva marad, ≈ 1,8 USD/nap. A subnet és az IAM ingyenes. A 12. lépés a futó költséget megszünteti.

## 6. Visszaállítás
- **Erőforrások:** a demó 9. és 12. lépése CIC-engedélyezett törlés. Tartalék, ha a CIC-út elakad: a tulajdonos OCI CLI-vel `compute instance terminate` (boot volume törléssel), majd `network subnet delete` a `cic-poc-m1` compartmentben; a VCN-hez nem nyúlunk.
- **IAM:** a helyreállítási állapot a mért kiinduló policy-lista (a titkosított tár `runs/20261228T074855Z-v0-iam-readonly-preflight/7-policy-list-tenancy.json`). Visszaállítás: az új szabályok törlése, a megfigyelőnél csak az `inspect vcns` marad; a `cic-poc-writers` csoport, a user és az API-kulcs törlése; a Vaultból a író kulcs visszavonása és ellenőrzése, csak utána a Vault/tár zárása.
- **Megállási feltétel:** bármely kapu bukásánál vagy váratlan OCI-hibánál megállok, újrapróba nélkül, és jelentek. Új rendszerfunkciót nem fejlesztek, csak a futás által feltárt valódi blokkolót javítom, előbb megkérdezve.

## 7. Összevont GO-kérés (megerősítendő)
**R. Szűk olvasási GO** (egy futás, `POC` profil, eu-frankfurt-1, csak `cic-poc-m1`): availability domain lista, a használt image keresése, E4 Flex limit. Előfeltétel: tár megnyitva.
**I. IAM-módosítás** a 3. pont szerint — a tulajdonos hajtja végre (admin identitás), én nem.
**W. OCI-írás** a 4. pont szerinti ≤10 provider-írásra, kizárólag az új író identitással, a `cic-poc-m1` compartmentben, a költség és a visszaállítás ismeretében.
Sorrend: R → (tulajdonos) I → megfigyelő-ellenőrzés olvasással → W. Mindegyik külön, szóban megadott GO-t kér; a W előtt a konkrét IAM-állapotot és a futtatási terv digestjét újra bemutatom.
