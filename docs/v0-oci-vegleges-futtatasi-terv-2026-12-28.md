# v0 valódi OCI PoC — R2 eredmény és végleges futtatási terv (2026-12-28)

R2 GO felhasználva: egy futás, `POC` profil, eu-frankfurt-1, `cic-poc-m1`, csak olvasás (get/list/limits), újrapróba nélkül. Szkript sha256 `bbecd8c42b89a6a709b7c48a29b4345c079c9fee30db7b0756246d6bb19d35d3` (írási igét nem tartalmaz), 11 hívás, mind rc=0; nyers válaszok a titkosított tárban `runs/20261228T094905Z-v0-R2-a1-readonly`. **IAM-módosítás és OCI-írás nem történt.** Más shape-et nem vizsgáltam (az A1 elérhető).

## 1. R2 mért eredménye
| ellenőrzés | eredmény |
|---|---|
| `VM.Standard.A1.Flex` mindhárom AD shape-listájában | igen; OCPU 1–80, memória 1–512 GB (1–64 GB/OCPU), 6 GB/OCPU alapérték |
| A1 core limit AD1/AD2/AD3 | elérhető 2, használt 0 |
| A1 memória limit AD1/AD2/AD3 | elérhető 12 GB, használt 0 |
| kérés (1 OCPU, 6 GB) | belefér a limitbe |
| Oracle Linux ARM image | van: `Oracle-Linux-10.2/9.8/8.10-aarch64-2026.12.11-1` (2026-12-19), méret ≈ 47 GB; 12 találat |
| boot volume keret (R-ből) | 200 GB elérhető/AD, 0 használt; 50 GB belefér |
| költség (nyilvános OCI-ár, R-ből) | A1 OCPU és memória 0 USD; block volume 0,0255 USD/GB-hó + teljesítmény 0,0017/VPU-GB-hó → 50 GB ≈ 2 USD/hó ≈ 0,003 USD/óra (VPU-szint nem mért beállítás) |
**Nem mérhető API-val:** a tényleges host-kapacitás (az A1 gyakran "Out of host capacity" hibát ad létrehozáskor). Ez csak a W lépés `create_instance`-ánál derülhet ki: hiba esetén megállok, újrapróba nélkül, és jelentek.

## 2. Rögzített erőforrás-paraméterek
- **VCN:** a meglévő `cic-poc-m1` VCN, adoptálva; a CIC nem hoz létre, nem módosít, nem töröl VCN-t.
- **Subnet** `prod-subnet`: a CIC hozza létre (`create_subnet`); 10.0.1.0/24, privát (`prohibitPublicIpOnVnic=true`), tag `env=prod`, a VCN alapértelmezett route table/security list/DHCP-jével (új nem készül).
- **Instance** `prod-instance`: a CIC hozza létre (`create_instance`); shape `VM.Standard.A1.Flex`, `shapeConfig` 1 OCPU / 6 GB, boot volume 50 GB, image `Oracle-Linux-9.8-aarch64-2026.12.11-1` (azonosítója a tárban az R2 kimenetben), AD `EU-FRANKFURT-1-AD-1`, tag `env=prod`, **publikus IP nincs**, SSH-kulcs nincs.
- **A shape-váltás kizárólag az intentben történik** (shape, shapeConfig, imageId, availabilityDomain, boot volume mérete); szerződés, séma, modul, kapuk és policy nem módosul. A szintetikus OCPU↔CPU megfeleltetést **nem alkalmazom** a valódi OCI-ra: az `ocpus`/`memoryInGBs` értékek mértékegysége és ábrázolása (egész vs. lebegő, GB vs. GiB) az első valódi GET-ből derül ki; eltérésnél a verdikt marad INCOMPLETE/DRIFT, és megállok, nem "javítom" a normalizálást.

## 3. IAM-policyk (a tulajdonos hajtja végre; csak a `cic-poc-m1` compartmentben)
Forrás: Oracle core services policy reference, 2026-12-28-án lekérve. A művelet→jogosultság megfeleltetés a doksiból:
- `CreateSubnet` = SUBNET_CREATE + VCN_ATTACH + ROUTE_TABLE_ATTACH + SECURITY_LIST_ATTACH + DHCP_ATTACH; `DeleteSubnet` = SUBNET_DELETE + VCN_DETACH + ROUTE_TABLE_DETACH + SECURITY_LIST_DETACH + DHCP_DETACH. A VCN-ből tehát csak **VCN_ATTACH/VCN_DETACH/VCN_READ** kell; VCN_UPDATE, VCN_CREATE, VCN_DELETE **nem**.
- `LaunchInstance` = INSTANCE_CREATE + INSTANCE_IMAGE_READ + VNIC_CREATE + VNIC_ATTACH + SUBNET_ATTACH; `TerminateInstance` = INSTANCE_DELETE + VNIC_DELETE + SUBNET_DETACH; `UpdateInstance` = INSTANCE_UPDATE.
- A drift és helyreállítás a **Subneten/Instance-on** történik (tag), **nem a VCN-en**, ezért VCN_UPDATE nem kell.

**Elsődleges, jogosultság-szintű szöveg** (a legszűkebb; a `{…}` jogosultság-lista szintaxisát a lekért oldal nem mutatta, ezért **nem mért**, kipróbálás: a tulajdonos létrehozza és az OCI elfogadja-e):
- Író: `Allow group cic-poc-writers to {SUBNET_READ, SUBNET_CREATE, SUBNET_UPDATE, SUBNET_DELETE, VCN_READ, VCN_ATTACH, VCN_DETACH, ROUTE_TABLE_ATTACH, ROUTE_TABLE_DETACH, SECURITY_LIST_ATTACH, SECURITY_LIST_DETACH, DHCP_ATTACH, DHCP_DETACH, INSTANCE_CREATE, INSTANCE_READ, INSTANCE_UPDATE, INSTANCE_DELETE, INSTANCE_IMAGE_READ, VNIC_CREATE, VNIC_DELETE, VNIC_ATTACH, SUBNET_ATTACH, SUBNET_DETACH} in compartment cic-poc-m1`
- Megfigyelő (a meglévő `inspect vcns` mellé): `Allow group cic-m1-observers to {SUBNET_READ, INSTANCE_READ, VNIC_ATTACHMENT_READ, VOLUME_INSPECT} in compartment cic-poc-m1`; a boot volume-csatolás listázásának jogosultság-neve a lekért oldalon **nem szerepelt**, így az a verb-szintű tartaléktól függ.
**Tartalék, verb-szintű szöveg**, ha a jogosultság-lista nem fogadható el (szélesebb, de még compartment-szintű és VCN-törlést/-létrehozást nem enged, ha a VCN-re csak `use` jár; a `use vcns` a VCN_UPDATE-et is tartalmazza, ezt a szélesedést a tulajdonosnak kell elfogadnia):
- Író: `manage subnets`, `use vcns`, `manage route-tables`, `manage security-lists`, `manage dhcp-options`, `manage instances`, `read instance-images`, `use vnics`, `use subnets`, mind `in compartment cic-poc-m1`; a boot volume törléséhez szükséges külön jog **nem mért** (ha a terminate nem törli, a boot volume-ot a tulajdonos törli; költsége elhanyagolható).
- Megfigyelő: `read subnets`, `read instance-family`, `inspect volumes`.
Nincs tenancy-szintű jog, nincs VCN-létrehozás/-törlés, nincs publikus IP. Az író saját user, saját API-kulcs (a privát kulcs a Vaultban), a megfigyelő kulcsától külön.

## 4. F-04 függőségvédelem és megfigyelési olvasások
A védelem az Instance→Subnet kapcsolatot a `vnicAttachments?compartmentId=&instanceId=` válasz `subnetId`-jából, a Subnet→VCN kapcsolatot a `vcnId`-ből olvassa; a boot volume a `bootVolumeAttachments` és a `bootVolumes/<id>` hívásból jön. Az éles válaszalak (mezőnevek, lapozás, számábrázolás) egyezése a szimulátoréval **nem mért**; a W első megfigyelése méri, eltérésnél megállás.

## 5. Futtatási terv (W, a mért forgatókönyv sorrendjében; minden írás saját Decision + Approval + egy provider-írás)
1. adoptálás (olvasás) · 2. `create_subnet` · 3. `create_instance` (kapacitáshiba esetén megállás, újrapróba nélkül) · 4. megfigyelés · 5. külső drift a tulajdonos által (az Instance `env` tagje az OCI-ban; ez tulajdonosi írás, a W GO része) · 6. megfigyelés (DRIFT) · 7. engedélyezett helyreállítás (`update_instance` tag) · 8. függőségvédelem: a Subnet törlése Instance mellett a CIC-ben elutasítva, provider-írás nincs · 9. `delete_instance`, `delete_subnet` · 10. újralétrehozás (`create_subnet`, `create_instance`) · 11. offline evidenciaellenőrzés · 12. végső takarítás: `delete_instance`, `delete_subnet` (a VCN marad).
Provider-írás összesen legfeljebb 10 (create 4, update 1, delete 4, plus a tulajdonos drift-írása).
Az Instance verdiktje INCOMPLETE marad (dokumentált korlát).

## 6. Visszaállítás
- Erőforrások: a 9. és 12. lépés CIC-engedélyezett törlés; tartalék a tulajdonos OCI CLI-vel (`compute instance terminate`, majd `network subnet delete`, a boot volume ellenőrzése); a VCN-hez nem nyúlunk.
- IAM: kiinduló állapot a tárban (`runs/20261228T074855Z-v0-iam-readonly-preflight/7-policy-list-tenancy.json`): az új szabályok és a `cic-poc-writers` csoport, user és API-kulcs törlése; a megfigyelőnél csak az `inspect vcns` marad; az író kulcsának Vault-beli visszavonása és ellenőrzése, csak utána a Vault/tár zárása.
- Megállási feltétel: bármely kapu bukásánál vagy váratlan OCI-hibánál megállok, újrapróba nélkül.

## 7. A W-hez szükséges GO-k sorrendje
(I) a tulajdonos létrehozza az IAM-et a 3. pont szerint és az író kulcsot; (E) az író és a megfigyelő hozzáférését én ellenőrzöm olvasással, nem íróval; (W) az OCI-írás kimondott, külön GO-val, a policy-állapot és a terv digestjének újabb bemutatása után.
