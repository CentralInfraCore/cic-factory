# v0 valódi OCI — R lépés eredménye és javított IAM-terv (2026-12-28)

R GO felhasználva: egy futás, `POC` profil, eu-frankfurt-1, `cic-poc-m1`, csak olvasás (get/list/limits), újrapróba nélkül. Szkript sha256 `67878aa7a7579fabaf1f66cbe5cef860aac2b1c5b191c943bf6b175cc3026d37`, írási igét nem tartalmaz; 12 hívás, mind rc=0. Nyers válaszok a titkosított tárban: `runs/20261228T094529Z-v0-R-capacity-readonly`. IAM-módosítás és OCI-írás nem történt.

## Mért
- 3 availability domain: `EU-FRANKFURT-1-AD-1..3`.
- **`VM.Standard.E4.Flex` nem érhető el:** a shape-listában nincs; a `standard-e4-core-count` és `standard-e4-memory-count` limit mindhárom AD-n `available 0`. A tervezett 2 OCPU / 16 GB VM tehát **nem hozható létre**.
- Elérhető shape-ek (compartment): `VM.Standard.A1.Flex` (ARM, 1–80 OCPU), `VM.Standard.A2.Flex` (ARM, 1–78), `VM.Standard.E2.1.Micro` (nem flex, 1 OCPU/1 GB), `BM.Standard.A1.160`.
- Block storage limit (boot volume): `total-storage-gb` 200 elérhető mindhárom AD-n, 0 használt.
- Image-lista (E4 szűrővel): Oracle Linux 10.2 / 9.8 / 8.10 (2026.12.11 kiadás, x86). **ARM-kompatibilis image-et és az A1/A2/Micro limiteket ez a futás nem kérdezte**: nem mért.

## Árazás (OCI nyilvános költségbecslő API, 2026-12-28-án lekérve, USD, pay-as-you-go listaár)
| tétel | ár |
|---|---|
| E4 OCPU | 0,025 / OCPU-óra |
| E4 memória | 0,0015 / GB-óra |
| A1 OCPU, A1 memória | 0 / óra (a listában nulla) |
| Block volume tárhely | 0,0255 / GB-hó |
| Block volume teljesítmény | 0,0017 / VPU-GB-hó |
A pénzügyi hatás A1 esetén gyakorlatilag a 50 GB boot volume: ≈ 1,3 USD/hó tárhely + a teljesítményegység (VPU-szint függő, ≈ 0,9 USD/hó 10 VPU-n, **nem mért beállítás**) ≈ 2 USD/hó ≈ 0,003 USD/óra. A régi E4-es becslés (0,074 USD/óra) erre a tenancyre nem releváns.

## Blokkoló döntés: a shape
A shape az intent adata, nem a szerződésbe égetett érték (`create_only: shape`, `shapeConfig` mezők), tehát a váltás **nem rendszerfejlesztés**, de a mért szimulált forgatókönyv paramétere (E4 Flex, 2 OCPU, 16 GB) megváltozik, és a valódi futás nem szimulátor-azonos. Javaslat: **`VM.Standard.A1.Flex`, 1 OCPU, 6 GB** (a minimum), ARM image-dzsel. Korlát: a mért szimulált Instance-profil nem ARM-specifikus (nem mért: az A1-es válaszalak és a `shapeConfig` egész/lebegő ábrázolása); az Instance verdiktje amúgy is INCOMPLETE marad. Ehhez egy újabb, szűk olvasás (R2) kell: A1/A2/Micro limitek AD-nként, ARM image, shape-részletek.

## IAM-terv javítva (Oracle `corepolicyreference`, 2026-12-28-án lekérve; a szövegek ellenőrzése dokumentum-szinten, **végrehajtáskor nem mért**)
Új, a doksiból következő pontok az előző tervhez képest:
- `CreateSubnet`/`DeleteSubnet` jogigénye: `manage subnets` **és `manage vcns`, `manage route-tables`, `manage security-lists`**. A VCN-jog így széles (VCN törlését is engedné). Javasolt szűkítés: `... manage vcns in compartment cic-poc-m1 where request.permission != 'VCN_DELETE'` (a feltétel-szintaxis **nem mért**; ha nem működik, az írási lépés előtt visszakérdezek).
- `LaunchInstance`: `manage instances`, `read instance-images`, `use vnics`, `use subnets`, `read app-catalog-listing` (+ `use network-security-groups`, csak ha NSG kerül be: nem kerül).
- `TerminateInstance`: `manage instance-family`, és a csatolt boot volume miatt `use volumes`/törlési jog (**nem mért**, hogy elég-e).
- `ListVnicAttachments`/`GetVnicAttachment`: az `inspect instances` is kell. `GetBootVolume`/`ListBootVolumes`: `inspect volumes`.

**Megfigyelő** (a mostani `inspect vcns` mellé): `read subnets`, `read instance-family` (instances, vnic- és boot-volume-csatolások), `inspect volumes`, mind `in compartment cic-poc-m1`.
**Író** (`cic-poc-writers`, külön user és kulcs): `manage subnets`, `manage vcns where request.permission != 'VCN_DELETE'`, `manage route-tables`, `manage security-lists`, `manage instance-family`, `read instance-images`, `use vnics`, `use subnets`, `use volumes`, `read app-catalog-listing`: mind `in compartment cic-poc-m1`. Nincs tenancy-szintű jog, nincs VCN-törlés (a feltételtől függően), nincs publikus IP.

## F-04 függőségvédelem — mit olvas a CIC
A függőségvédelem az Instance→Subnet kapcsolatot a `GET /20160918/vnicAttachments?compartmentId=&instanceId=` válasz `subnetId` mezőjéből olvassa, a Subnet→VCN kapcsolatot a `vcnId`-ből; a boot volume-ot a `bootVolumeAttachments` és a `bootVolumes/<id>` hívás adja. Az IAM-terv ezekre ad olvasási jogot; az, hogy az **éles OCI-válasz alakja** (lapozás, mezőnevek, számábrázolás) megegyezik a szimulátoréval, **nem mért**: a valódi futás első megfigyelése ezt méri meg, eltérésnél megállás.

## Futtatási terv (ideiglenes, a shape döntésig)
R2 (szűk olvasás) → shape rögzítése → I (tulajdonosi IAM-változás a fenti szöveggel) → a megfigyelő ellenőrzése olvasással → W: a 12 lépéses forgatókönyv (adoptálás, create_subnet, create_instance, megfigyelés, külső drift, megfigyelés, engedélyezett helyreállítás, függőségvédelem, törlés, újralétrehozás, offline ellenőrzés, végső takarítás), legfeljebb 10 provider-írás, a Subnetet és a VM-et a CIC hozza létre, a VCN marad. A W előtt a konkrét policy-állapotot és a terv digestjét újra bemutatom.
