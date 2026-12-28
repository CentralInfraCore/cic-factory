# v0 valódi OCI PoC — végleges, alkalmazható IAM-policy lista (2026-12-28, v2)

**v2: az A. és B. szakasz szövege helyett a `docs/v0-oci-iam/writer.json` (12 statement, sha256 `aae2293e…ca45`) és az `observer.json` (5 statement, sha256 `a8954ea8…ee97`) az érvényes, közvetlenül a CLI `--statements file://` bemenete.** A v2 javítások a lap alján.

Állapot: **előkészített szöveg, nem alkalmazva.** Az IAM létrehozását és az író identitás kulcskezelését a tulajdonos végzi; én IAM-et nem módosítok, OCI-írást nem végzek. A futtatási terv elfogadva (A1.Flex, 1 OCPU, 6 GB, 50 GB boot, `docs/v0-oci-vegleges-futtatasi-terv-2026-12-28.md`).

A `manage vcns` VCN_ATTACH/VCN_DETACH-ot is tartalmaz, a `use vcns` nem (a tulajdonos ellenőrizte a dokumentációban), ezért minden VCN-jog `manage` + `request.permission` feltétel: a VCN-ből csak `VCN_READ`, `VCN_ATTACH`, `VCN_DETACH`. A feltétel-szintaxis a tenancyn **nem tesztelt** (a tulajdonos és én sem); az első alkalmazás a próba.

## A. Író (`cic-poc-writers`) — mind `in compartment cic-poc-m1`
Műveletenkénti jogosultságok (Oracle policy reference szerint): CreateSubnet = SUBNET_CREATE + VCN_ATTACH + ROUTE_TABLE_ATTACH + SECURITY_LIST_ATTACH + DHCP_ATTACH; DeleteSubnet = SUBNET_DELETE + VCN_DETACH + ROUTE_TABLE_DETACH + SECURITY_LIST_DETACH + DHCP_DETACH; LaunchInstance = INSTANCE_CREATE + INSTANCE_IMAGE_READ + VNIC_CREATE + VNIC_ATTACH + SUBNET_ATTACH; TerminateInstance = INSTANCE_DELETE + VNIC_DELETE + SUBNET_DETACH; UpdateInstance = INSTANCE_UPDATE; UpdateSubnet = SUBNET_UPDATE.
```
Allow group cic-poc-writers to manage vcns in compartment cic-poc-m1 where any {request.permission = 'VCN_READ', request.permission = 'VCN_ATTACH', request.permission = 'VCN_DETACH'}
Allow group cic-poc-writers to manage subnets in compartment cic-poc-m1 where any {request.permission = 'SUBNET_READ', request.permission = 'SUBNET_CREATE', request.permission = 'SUBNET_UPDATE', request.permission = 'SUBNET_DELETE', request.permission = 'SUBNET_ATTACH', request.permission = 'SUBNET_DETACH'}
Allow group cic-poc-writers to manage route-tables in compartment cic-poc-m1 where any {request.permission = 'ROUTE_TABLE_ATTACH', request.permission = 'ROUTE_TABLE_DETACH'}
Allow group cic-poc-writers to manage security-lists in compartment cic-poc-m1 where any {request.permission = 'SECURITY_LIST_ATTACH', request.permission = 'SECURITY_LIST_DETACH'}
Allow group cic-poc-writers to manage dhcp-options in compartment cic-poc-m1 where any {request.permission = 'DHCP_ATTACH', request.permission = 'DHCP_DETACH'}
Allow group cic-poc-writers to manage instances in compartment cic-poc-m1 where any {request.permission = 'INSTANCE_CREATE', request.permission = 'INSTANCE_READ', request.permission = 'INSTANCE_UPDATE', request.permission = 'INSTANCE_DELETE'}
Allow group cic-poc-writers to manage vnics in compartment cic-poc-m1 where any {request.permission = 'VNIC_CREATE', request.permission = 'VNIC_DELETE', request.permission = 'VNIC_ATTACH'}
Allow group cic-poc-writers to read instance-images in compartment cic-poc-m1
```
Nincs VCN_UPDATE/CREATE/DELETE, nincs `manage all-resources`, nincs tenancy-szintű jog. **Nem mért:** a boot volume törlése terminate-kor (ha az OCI VOLUME_*-jogot kér, az első `delete_instance` ezt hibaként mutatja; ilyenkor megállok, és a boot volume-ot a tulajdonos törli, költsége elhanyagolható).

## B. Megfigyelő (`cic-m1-observers`) — a meglévő `inspect vcns` marad, plusz csak olvasás
```
Allow group cic-m1-observers to read subnets in compartment cic-poc-m1
Allow group cic-m1-observers to read instance-family in compartment cic-poc-m1
Allow group cic-m1-observers to inspect volumes in compartment cic-poc-m1
```
(`read instance-family`: instances, vnic-attachments, boot-volume-attachments; a boot volume-csatolás listázásának pontos jogosultság-neve a lekért oldalon nem szerepelt, ezért a család-szintű olvasás, csak olvasás.)

## C. Alkalmazás (a tulajdonos; nem futtatom) — vázlat, a helyőrzőket ő tölti ki
```
oci iam group create --name cic-poc-writers --description "CIC PoC writer (cic-poc-m1 only)"
oci iam user create  --name cic-poc-writer  --description "CIC PoC writer identity"
oci iam group add-user --group-id <writers-group> --user-id <writer-user>
oci iam user api-key upload --user-id <writer-user> --key-file <public-key.pem>      # a privát kulcs a Vaultban marad
oci iam policy create --compartment-id <tenancy> --name cic-poc-writers-v0 --description "v0 PoC writer" --statements file://writer.json
oci iam policy create --compartment-id <tenancy> --name cic-m1-observe-v0  --description "v0 PoC observer read" --statements file://observer.json
```
A policy-t a meglévő `cic-m1-inspect-vcns` mintájára tenancy szinten, `in compartment cic-poc-m1` helyhatállyal kell létrehozni. Elutasított statementnél (főleg a `where any {…}` feltétel) a tulajdonos az üzenetet visszaadja, és én javítom a szöveget, **szélesítés nélkül**.

## D. Alkalmazás utáni ellenőrzés (olvasás, az én részem; GO-t kér)
1. Policy-lista olvasása: a két új policy szövege egyezik-e a fenti statementekkel (digest a tárban).
2. Megfigyelő: a saját kulcsával `get vcn`, `list subnets`, `list instances`, `list vnic-attachments` olvasások — a Subnet/Instance listák üresek, hibamentesek.
3. Író: **olvasó** próba a saját kulcsával (`get vcn`), írás nincs; a negatív próba (pl. VCN törlése) **nem fut**, mert az írás.
4. Kimenet: a végleges futtatási pin (policy-digest, terv-digest, image, intent, kulcs-ujjlenyomatok), majd az írási GO-kérés.

## v2 javítások (a tulajdonos észrevétele + kódellenőrzés)
**F-04 függőségvédelem — mit olvas valójában** (`docs/design/specs/dependents-reads.md`, Oracle-modul `88f8f105`): VCN-nél `GET subnets?vcnId=`, **Subnetnél `GET privateIps?subnetId=`**, **Instance-nál `GET volumeAttachments?instanceId=`**. Jogosultság (Oracle policy reference): `ListPrivateIps` = `PRIVATE_IP_READ`; `ListVolumeAttachments` = `VOLUME_ATTACHMENT_INSPECT` + `VOLUME_INSPECT` + `INSTANCE_INSPECT`; `ListVnicAttachments` = `VNIC_ATTACHMENT_READ` (+ `INSTANCE_INSPECT`); `ListInstances`/`GetInstance` = `INSTANCE_READ`. Hogy az éles futásban a host-olvasásokat melyik kulcs írja alá (az exportált `hostsign.json` az `list_*` olvasásokat az író kulcshoz sorolja, az F-04 olvasásokat nem nevezi), a kódból nem dönthető el, ezért **mindkét csoport megkapja** ezeket az olvasási jogokat (nem szélesít írást). A D. lépés olvasó próbái megmutatják.
**Instance törlése csatolt kötettel:** `TerminateInstance` = `INSTANCE_DELETE` + `VNIC_DELETE` + `SUBNET_DETACH`, és ha kötet csatolt: `VOLUME_ATTACHMENT_DELETE` + `VOLUME_WRITE` + `INSTANCE_DETACH_VOLUME`. Ezek bekerültek az íróhoz (szűkítve). A PoC-ban blokk-kötet nem csatolódik; a boot volume csatolása számít-e ide, a doksi nem mondja, ezért a jog megvan.
**Boot volume takarítás:** az Oracle-modul **nem kéri explicit** a boot volume törlését (a `module/` forrásban nincs `preserveBootVolume` sem, a terminate kérés a modul `ProposeDeleteInstance`-éből jön paraméter nélkül); a provider alapértelmezése érvényes (az OCI API szerint `preserveBootVolume` alapértéke hamis, vagyis a boot volume törlődik: **dokumentáció szerinti, nem mért**). Ha a futás után a boot volume megmarad, a tulajdonosi takarítás a PoC dokumentált, elfogadott kivétele; költsége ≈ 0,003 USD/óra. Új komponens nem készül.
**Maradó bizonytalanság:** a `where any {request.permission = …}` szintaxis és a boot volume-csatolás olvasásának jogosultság-neve (`read instance-family` a megfigyelőnél tartaléknak) nem mért; az első alkalmazás és a D. lépés olvasásai döntik el.
