# v0 valódi OCI — írási fázis eredménye (2026-12-28)

Pin (tulajdonosi GO): Relay `d98f1b3ab5d7bd504a31c555990fbd1133c5a7ee`, `instance-params-micro.json` sha256 `15e501ca6c1d024e9d303b290672422562158f402ae48fdf72337cf887a5bcd0`, `PINS.real.env` `4287d7c03b20e89e26be4155e562da89396ea5d9606f5e4e7e9956fc790ceb91`; előzően a `0fcef6bc…` pinnel (A1.Flex). A relay bináris sha256 mindvégig `61c67fc7…` (termelési kód nem változott).

## Mért, a valódi OCI-n (eu-frankfurt-1, `cic-poc-m1`)
| lépés | eredmény |
|---|---|
| adoptálás: VCN, Subnet | ADOPTED (főkönyv; a VCN-t nem írtuk) |
| `create_subnet` | COMPLETED, bekötve |
| `create_instance`, A1.Flex AD-1 | **OCI 500**, UNCERTAIN; az ellenőrző olvasás szerint nem jött létre Instance (feltehetően host-kapacitás; a törzs nem látszik) |
| `create_instance`, E2.1.Micro (Always Free) | COMPLETED, bekötve, publikus IP nélkül |
| külső drift (tulajdonos): `env=drift` tag | az OCI-ban beállítva |
| engedélyezett helyreállítás `update_instance` | COMPLETED, `env=prod` (OCI olvasással megerősítve) |
| függőségvédelem: `delete_subnet` Instance mellett | **elutasítva**, HTTP 422 `DEPENDENTS_PRESENT` (a VNIC private IP-je a szolgáltatótól, az Instance a főkönyvből); provider-írás nem történt |
| `delete_instance`, `delete_subnet` + zárás | REQUESTED → RELEASED mindkettő |
| újralétrehozás: `create_subnet` | COMPLETED, bekötve |
| újralétrehozás: `create_instance` | az OCI-ban létrejött, a CIC megfigyelése **`RESPONSE_TOO_LARGE`** miatt nem kötötte be |

Provider-írás összesen 8 (a 10-es keretből), a végső takarítás a tartalék úton (tulajdonos, OCI CLI) történt: Instance terminate (boot volume nem maradt: `[]`), Subnet delete. Az OCI végállapota: nincs élő Instance, nincs Subnet, a VCN `AVAILABLE` és változatlan (`team=net`, `env=prod`).

## Nem teljesült a tervből (őszintén)
- A **végső takarítás a CIC-en át** (második ciklus törlése) nem történt meg: a második Instance nem volt bekötve. A takarítás a rögzített tartalék úton történt.
- **A Subnet/Instance láncellenőrzése offline** nem készült (a vektorok a létrehozás után készíthetők, nem futtattam); az Instance verdikt INCOMPLETE marad (I-1). A VCN láncellenőrzése `full_acceptance: ACCEPTED` (lásd `real-vcn-observation-2026-12-28.md`).
- Az A1.Flex nem indult el (500).

## Feltárt, valódi blokkolók
1. **A1.Flex create: OCI 500** (kapacitás-gyanú); az Always Free micro működött.
2. **`max_response_bytes: 4096`** a hostsign-ban kevés a valódi `list_instances`-hez, mert a TERMINATED Instance-ok órákig listázva maradnak (5203 bájt): `RESPONSE_TOO_LARGE`, bekötetlen élő Instance. Javítás: korlát emelés (új release/pin) vagy a lista szűrése; nem végeztem el.
3. A `create_instance` után az Instance `PROVISIONING`, a megfigyelés ezt még elbírta.

## Bizonyíték (titkosított tár)
`runs/20261228T104816Z-v0-real-write-stopped/`, `runs/20261228T110045Z-v0-real-write-lifecycle/` (`SHA256SUMS` `7bf3f7c7f58f6149…`).

## Lezárás (tulajdonosi lépések)
író Vault-token visszavonása és ellenőrzése → Vault/tár zárása → IAM visszaállítás (policy, csoport, user, API-kulcs) → `swapon -a`; ágtörlés/push a tulajdonosé.
