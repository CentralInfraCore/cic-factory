# v0 valódi OCI PoC — futtatási pin (2026-12-28, ELŐKÉSZÍTÉS; írási GO nélkül nem él)

A pin egyetlen mondata: **ezekkel a bemenetekkel, ezekkel a digestekkel kérem az írási GO-t.** Titkot nem tartalmaz (tokent, kulcsot, jelszót nem). OCI-azonosítók rövidítve (a teljes értékek a titkosított tárban és a tulajdonos konfigurációjában vannak).

## 1. Környezet
| elem | érték |
|---|---|
| profil, realm, régió | `POC`, oc1, eu-frankfurt-1 |
| compartment | `cic-poc-m1` (id `ocid1.compartment.oc1..03a762…`) |
| meglévő VCN (adoptált, nem írt) | `cic-poc-m1`, `ocid1.vcn.oc1.eu-frankfurt-1.d6f31c…`, 10.0.0.0/16 + 10.1.0.0/16 |
| írási identitás | user `cic-poc-writer` (`ocid1.user.oc1..aaaaaaaa7342…`), csoport `cic-poc-writers` |
| író API-kulcs ujjlenyomata | `f5:24:12:26:e3:47:2f:28:eb:50:14:02:06:fd:3d:07` (Vault: `transit-m1/cic-poc-writer-oci`, rsa-2048, nem exportálható; az OCI feltöltés kimenete egyezik) |
| IAM-állapot (mért 2026-12-28) | `cic-poc-writers-v0` 12 statement és `cic-m1-observe-v0` 5 statement, ACTIVE, bájtra egyezik a fájlokkal |

## 2. Digestek
| tárgy | sha256 |
|---|---|
| `docs/v0-oci-iam/writer.json` | aae2293e9239f7460558fb5e51b6b8463c72bb82e485d2b3f88425ae7776ca45 |
| `docs/v0-oci-iam/observer.json` | a8954ea8a36130c5738e6edc5410f5b30152a6cb50104164f335d5d1dafbee97 |
| `docs/v0-oci-iam/vault-policy-cic-poc-writer.hcl` | 6ef4d52a7814ba21d792f6aa283f8663b9ccd17881c3ea11effb640e7324b89c |
| `docs/v0-oci-iam/writer-vault-setup.sh` | 377cdfb8aa60f896ae253db693b58b2b9458dd5782b18a3d31626b7222239e12 |
| `docs/v0-oci-vegleges-futtatasi-terv-2026-12-28.md` (a terv) | 416adf3a402f88a7ca4a2e40544cfe27f6c0aba738a5e1a53ff2518dd8cf28fe |
| registry policy (aktív 2027) `registry-trust-policy-2027.json` | abb44f74e422ac805d23e152891518fe77f7dcf7eabd1938b44f0b9c77b84ad3 |
| compute-resource `-src2027` (aláírt) | 368e82598fca673b96c50b3ed1ddb3caab4a2093fcc9e8ffb5af436dd32bcddf |
| network-space `-src2027` (aláírt) | 2b71c0af4e0ac8dc3f541050ceeb69956b803530803004b6d168cd6213920f07 |
| subnet `-src2027` (aláírt) | 4c3763b60be79fdfd9e91506bc7f47d98760f569b4a9250e421e41c3a620ea90 |
| Oracle WASM (f04o, nyers) `artifacts/oracle-module-f04o.wasm` | 479fa6520802d6818c921be88e27f18955526b5bdd4417eae7851405809d98aa |
| kiértékelő (engine) bináris | 16089aba96fd69741b93f014008d6bc97d4646e239fba8c75b3def47f81c9eef |
| relay commit (pin: `PINS.f04o.env`) | e4f384efb235153be4e16eae0de744880b8912f7 (a fa tiszta: 0 változás) |
| Oracle modul commit | 88f8f105c8b5a9096ae608f657f154d67f58a145 |
| builder image | `golang@sha256:18ca4da30c300da23df0aa5a8e4c2bd2d1bffdebdd157069347b9460a121273a` |

## 3. Intent (az egyetlen változás a mért forgatókönyvhöz képest: a shape-adatok)
- Subnet `prod-subnet`: 10.0.1.0/24, privát, tag `env=prod`.
- Instance `prod-instance`: `VM.Standard.A1.Flex`, `shapeConfig` 1 OCPU / 6 GB, boot volume 50 GB, image `Oracle-Linux-9.8-aarch64-2026.12.11-1`, AD `EU-FRANKFURT-1-AD-1`, tag `env=prod`, publikus IP nincs.
- Szerződés, séma, modul, kapuk, policy változatlan; a szintetikus OCPU–CPU megfeleltetés NEM kerül alkalmazásra.

## 4. Bizalmi besorolás a futásban (egyértelműen)
- **Séma-release:** a három `-src2027` kiadás a valódi 2027-es láncon aláírt, és az aktív policy-val befogadott (offline mérve, merge után is).
- **Modul (Oracle WASM) és a futásbeli anyag (manifest, correspondence):** az M1 **demó-bizalmi** mechanizmuson, futásidejű szintetikus aláírókkal; nem CICSourceCA2027 lánc. A Relay admission-ellenőrzése nem lazul.
- **OCI-hitelesítés:** az író kulccsal, a Vault Transit aláírásán át (valódi).

## 5. NYITOTT, a pin nem fedi: két eltérés a mért demóhoz képest (ezeket az írási GO előtt el kell dönteni)
1. **Hálózat:** a mért demó izolált, kimenő útvonal nélküli hálózaton fut, a provider egy szimulátor (`--add-host` a stub IP-re). A valódi OCI-hoz a Relay-nek kimenő hozzáférés kell az `iaas.eu-frankfurt-1.oraclecloud.com`-hoz, TLS-ellenőrzéssel, a tiltott címtartományok megtartásával, a hostsign host-listája változatlan. Ez az indító (`relay-up.sh`) valódi-módú változata, nem új funkció; az M1 jelölt (`58d3336`, `m3.sh`) mintát adott rá. **Nem mért**, hogy az f04o Relay a valódi OCI-n ezzel lefut.
2. **Séma-bájtok:** a `demo_kind_vectors.py` a Subnetet a `subnet.v0.1.0-src2026.yaml`-ból, az Instance-t az **aláíratlan munkapéldányból** (`compute-resource.yaml`, `v0.1.dev`) veszi, és újraírja szintetikus aláírókkal. A futás tehát nem a három **valódi `-src2027`** kiadás bájtjait használja. A valódi lánc befogadása külön, offline mért; a futásba kötéshez a script fájlnevei és a `REGISTRY_COMMIT` pin változna (a pinelt fa módosítása, tulajdonosi döntés).

## 6. Szükséges lépések az írási GO előtt
(a) tulajdonos: `writer-vault-setup.sh` futtatása (író Vault policy + token); (b) az 5. pont két eltérésének eldöntése; (c) az első fázis (adoptálás és megfigyelés) **csak olvasásként** az író identitással: ez a saját kulcsos olvasás-ellenőrzés a meglévő mechanizmuson; ha bármely olvasás elbukik, megállás; (d) az írási GO a policy-állapot és a terv digestjének újabb bemutatása után.
