# v0 valódi OCI — a valódi lánc rákötése és a meglévő VCN megfigyelése/adoptálása (2026-12-28)

Állapot: **a valódi OCI-kapcsolat, a VCN megfigyelése és adoptálása megtörtént; szolgáltatói írás nem történt.** A szintetikus baseline (relation5/f04/f04o, Relay `e4f384e`, `PINS.f04o.env`) és az aktív registry-policy (`abb44f74…`) változatlan.

## Mit kötöttem rá
| elem | érték |
|---|---|
| séma | a három publikált, aláírt `-src2027` kiadás (VCN `2b71c0af…`, Subnet `4c3763b6…`, Compute `368e8259…`) bájtra |
| correspondence | a három 2027-es lánccal aláírt, nem publikált kiadás (`82ffb215…`, `a50e47fe…`, `de6e5250…`) |
| release-policy | az egyesített `registry-trust-policy-v0-real.json`, sha256 `5de8a19953f37ac80143f6f3c2d66d75d8186412629a110d267167e500f778d0`, **csak a valódi PoC-release-ben** (a release-írás elutasítja, ha a digest nem ez) |
| primitives | a valódi `primitives/@v0.2.1` rekord (P-1: a mérés ablaka 2026-12-31 13:22 UTC-ig; utána `Current` módban nem ismételhető) |
| szintetikus maradt (elfogadott, dokumentált) | az Intent/Approval aláírói és a bizalmi csomag, a manifest-aláíró, a Forms-azonosság, a modul-aláíró lánc (demó-PKI), az Oracle WASM futási bizalma |
| fallback | nincs: a vektorírás megáll, ha a séma/correspondence/rekord nem aláírt kiadás; a relay a policy-digestet a release-ben rögzíti |

## Új Relay-ág (`feature/v0-real-oci`, helyi, nincs push)
`e4f384e` ← `a0ff346` (valódi indítási paraméterek) ← `c4e5c19` (`scripts/real_vcn_vectors.py`) ← `3dd8d02` / `0fcef6b` (a VCN logikai neve a meglévő VCN megjelenítési neve). **Termelési Go-kód nem változott** (a diff a baseline-hoz képest csak tesztfájl és egy script); a relay bináris sha256 azonos a két release-ben: `61c67fc75e0a7ed86b6bb9f81c5600e761d4335453e2444eb647ec17b954efec`. Teljes mutációs kampányt ezért nem indítottam.

**Indítási paraméterek (shape, AD, kép, shapeConfig, boot volume, VNIC):** az Instance aláírt tagszerződésének (`oracle-instance-v0-real`, `CICMemberContractV3`) create-only tagjai (`sourceDetails`, `shapeConfig`, `createVnicDetails`), tehát csak a Decision SCS-én át (Decision–Approval–Execute lánc) juthatnak a szolgáltatóhoz; az Instance-sémát nem módosítottam. A szerződés `measured: synthetic` marad (szolgáltatói írás nem mérte), a relay `oracle-instance-v0-real`-t befogadta. A paraméterfájl (`instance-params.json`, sha256 `8ab5d91f754f5132…`): A1.Flex, 1 OCPU, 6 GB, 50 GB boot, OL 9.8 aarch64 kép, `assignPublicIp:false`, AD `…EU-FRANKFURT-1-AD-1`.

## Mért (valódi OCI, csak olvasás, író identitás `cic-poc-writer`)
- Relay indítva `read` fázisban (`CIC_ABI_ALLOWED_EFFECTS=local,external-read`): **a relay maga utasít el minden szolgáltatói írást**; Vault-aláírás `transit-m1/cic-poc-writer-oci` (nem exportálható), a futási token a nyitott tárból, nem nyomtatva.
- Közvetlen ellenőrző olvasás (egy aláírt GET a VCN-re, egy a VCN-listára): `200`, a VCN `AVAILABLE`, `10.0.0.0/16`+`10.1.0.0/16`, tag `env=prod`, `team=net`; a lista egyszer mutatja → **az író olvasási joga működik** (a `request.permission` feltételes szabályok olvasásra hatnak).
- **Blokkoló, amit a mérés feltárt és javítottam:** a demó logikai VCN-neve `prod-vcn`; a valódi VCN neve `cic-poc-m1`, ezért az első `adopt-observe` `ADOPT_NOT_SHOWN` („a lista 0-szor mutatja"). Javítás: a logikai név a paraméterfájlból jön (`vcn_name`), a bindings-kulcs is ezt használja. Az első `set` a **könyv-pozíció** hiánya miatt bukott el küldés előtt (0 host-interakció): az adoptálás előtt a főkönyv üres, ezért a sorrend adopt → set.
- `adopt-vcn`: **ADOPTED**, a csomag a főkönyvben (helyi állapotváltozás, szolgáltatói írás nincs).
- `set` (megfigyelés→bind→kiértékelés): minden lépés SUCCEEDED/ALLOWED, a megfigyelés 2 host-interakció, **`verdict_object: CONFORMANT`**.
- **Offline ellenőrzés** (`o1verify` + `wp4_verify_packages`, a release verifier-anyagával): `evidence: VERIFIED`, `acceptance: ACCEPTED`, **`full_acceptance: ACCEPTED`** a valódi sémán, valódi correspondence-en, egyesített policy-n és valódi primitives-rekordon.
- Bizonyíték a tárban: `runs/<UTC>-v0-real-read-vcn/` (`SHA256SUMS` sha256 `760a2cd5416fc078…`).

## Korlátok / nyitott (őszintén)
1. **Hálózati egress nincs szűkítve a hoston:** a relay a saját rögzített hostjára (`iaas.eu-frankfurt-1.oraclecloud.com`, a modul-manifest és a realization context) és a tiltott címtartományokra támaszkodik, TLS-ellenőrzéssel (mint az M1/M3 valódi futásoknál); a relay a környezeti proxyt szándékosan nem veszi figyelembe, a hoszt tűzfalszabály sudo-t igényelne.
2. A **Subnet és Instance valódi vektorai** (séma+correspondence+céltárgy) a létrehozás **után** készíthetők el, mert a szolgáltatói azonosítók ekkor derülnek ki; ezek nélkül a létrehozott objektumok láncellenőrzése nem fut. Az Instance verdiktje INCOMPLETE marad (I-1: `cpu_cores`, `memory_mb`, `disk_gb`, `spot` `unprovable`).
3. Mérés nélküli: `request.permission` feltételek hatása a **írásokra** (CreateSubnet/LaunchInstance engedélyezése), a boot volume létrehozás/törlés engedélye, az `assignPublicIp:false` + felső szintű `subnetId` együttes elfogadása a LaunchInstance-nél, „Out of host capacity".
4. A futási Vault-token 2 órás (kb. 12:10 UTC-ig él); írási fázis előtt vagy közben az `writer-vault-setup.sh` újrafuttatása (a tulajdonosé) adhat új tokent.
5. A primitives-ellenőrzés 2026-12-31 13:22 UTC után `Current` módban nem ismételhető (P-1).
