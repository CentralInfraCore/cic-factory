# v0 valódi OCI — olvasási preflight eredménye (2026-12-28)

GO: POC profil, eu-frankfurt-1, kizárólag az M1 teszt-compartment, csak olvasás, egy futás, újrapróba nélkül. Futtatva egyszer; 9 `get`/`list` hívás, mind rc=0. Szkript sha256 `f8d0ab388bbc3d1c97217ddf7f831e34ea9997447007c1d123a32e881c885cbb` (írási igét nem tartalmaz). Nyers válaszok a titkosított tárban (`runs/20261228T074855Z-v0-iam-readonly-preflight`), ide nem kerültek.

## Mért
| elem | eredmény |
|---|---|
| compartment | `cic-poc-m1`, ACTIVE |
| VCN | `cic-poc-m1`, AVAILABLE, CIDR `10.0.0.0/16` + `10.1.0.0/16`, tagek `env=prod`, `team=net`; a compartmentben 1 VCN |
| Subnet, Instance | **0 db** a compartmentben |
| megfigyelő identitás | user `cic-m1-observer` (ACTIVE, csoport `cic-m1-observers`) |
| policy | `cic-m1-inspect-vcns`: `Allow group cic-m1-observers to inspect vcns in compartment cic-poc-m1`; + tenancy admin policy; a compartmentben nincs saját policy |

## Következtetés a demóra
- Az M1 megfigyelő csak a **VCN-t** láthatja (`inspect vcns`). Subnet és Instance olvasásához (és a három-objektumos acceptance valódi futásához) további jogosultság és létező erőforrás kell: ez **OCI-írás/IAM-változtatás, HOLD**.
- A hívásokat a `POC` profil identitása végezte (a megfigyelő user kulcsa nem ez; a user azonosítója eltér a target.json-ban lévőtől). A megfigyelő saját jogait ezért **nem hívással mértem**, hanem a policy szövegéből olvastam. A `POC` profil admin-jellegű; az olvasás sikere nem bizonyít a megfigyelőre.

## Bizalmi besorolás (rögzítve)
- **Séma:** valódi 2027-es láncon aláírt és a Relay ellenőrzőjével elfogadott release (`docs/v0-schema-release-2027/`).
- **Modul (Oracle WASM):** a meglévő M1 **demó-bizalmi** mechanizmuson marad (futásidejű, szintetikus aláírók; a CICSourceCA2027 láncra NEM kötött). A Relay admission-ellenőrzése nem lazul. Ez nem valódi láncú modul-aláírás.
- **Backlog:** CodeSigning PKI (levél a CICDeveloperCA2027-ről), production envelope-előállító. **HOLD:** minden OCI-írás.
