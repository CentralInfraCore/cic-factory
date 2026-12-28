# v0 valódi OCI — a valódi 2027-es lánc rákötése: előkészítés (A út, I-1), 2026-12-28

Állapot: **a három correspondence-jelölt kész és a Relay saját parserével ellenőrzött; aláírás még nem történt.** A jelöltek aláíratlanok, a `candidates/` alatt (sha256 lent). Aláírás csak digest-kötött, kimondott GO-ra, a már használt módszerrel (`tools.registry_sign`: szerzői Vault Transit 2027-es kulcs + CIC Source CA 2027 ellenjegyzés), helyi, **nem publikált** kiadásként (mint a 2026-12-17-i VCN correspondence); a registry kapui nem érintettek.

| jelölt | tartalom | sha256 |
|---|---|---|
| `network-space.correspondence.v0.1.0.yaml` | a 2026-12-17-i `before-signing.yaml` bájtra (`/2`, `NetworkSpaceOracleCloud` v0.1.0, VCN) | `d2ff1712b544ad23eec9c0149514ab5dd97e869d94dfca31333a802f14629f02` |
| `subnet.correspondence.v0.1.0.yaml` | a demó Subnet-correspondence `spec`-je bájtra (`/3`, egységmentes) + `metadata` blokk | `17dcb9fc22f8202f11b8fba78a442295ce40dc0d67f450604a659bb3d5403e8e` |
| `compute-resource.correspondence.v0.1.0.yaml` | **I-1**: `/4`, forrás-séma `ComputeResourceOracleCloud` **v0.1.0**; `cpu_cores`, `memory_mb`, `disk_gb`, `spot` = `unprovable` (`not-reported`), egység-állítás nélkül; `os_image` nested, `availability_zone` direct, `tags` map-records | `4ca45e0ec55c249fa9391ad86443b2109ba3fedeff8b1895d5ca41286c5a74fa` |

## Mért
- A Relay `objreqmap.ParseCorrespondence` (változatlan) mindhármat elfogadja; negatív kontroll (`unprovable` ok nélkül) elutasítva. A Relay-fa változatlan.
- A Relay csak a `spec`-et olvassa; a `metadata` és az aláírás-blokkok nem érintik a leképezést. A Subnet és VCN `spec`-je a demóval azonos.
- `tools.registry_sign` bármely egyetlen fájlra fut (nincs fájlnév-minta), mellé ideiglenes fájlt ír: aláíráskor másolaton futtatom.

## Nyitott (döntés kell): a primitives release
A `primitives/@v0.2.1` release (`release/cic-primitives-v0.2.1.yaml`) szerzői tanúsítványa **2026-12-31 13:22:59 UTC-kor lejár**; új 2027-es kiadása a `cic-primitives` repo `make release` útján készülne (docker `builder`, verzióemelés, tag, külön PR). Két út:
- **P-1:** a v0.2.1 marad, a primitives-policy a 2026-os gyökérre horgonyoz, a futás és az ellenőrzése **2026-12-31 13:22 UTC előtt** megtörténik (valódi aláírás, érvényességi ablakban; utána `Current` módban nem ellenőrizhető újra).
- **P-2:** új, 2027-es primitives release (új verzió → a Relay `primitives-v0.2.1.yaml.fixture` és a pinek változnak), külön repo és PR.

## Aláírás elvégezve (2026-12-28, tulajdonosi GO: a három digestre, P-1)
Módszer: `tools.registry_sign` másolaton (szerzői Vault Transit 2027-es kulcs, tanúsítvány `fb63fa66…`; CIC Source CA 2027 ellenjegyzés), `vault-mtls-client` forrásból újrafordítva (sha256 `5bc6b560…`). Mindhárom rc=0; a countersign szervert leállítottam (8443 zárva).
| aláírt fájl (`signed/`) | sha256 | build_hash |
|---|---|---|
| `network-space.correspondence.v0.1.0.yaml` | `82ffb215bf155176812da3b033cd717627635e7fa9d66742deb6d0cb7b2b66d5` | `0v8XErVE…xinkwI=` (egyezik a 2026-12-17-i aláírás build_hash-ével: azonos tartalom) |
| `subnet.correspondence.v0.1.0.yaml` | `a50e47fedcf713a9fb6b4be423a717f8f9f483d523a41be7348c455d784ac045` | `F9y5/CL4…VAPo4=` |
| `compute-resource.correspondence.v0.1.0.yaml` | `de6e525050c19f73e33669a4605a79c50fbe7374a2484126c39bbd14517c11cd` | `TKReDsVc…adPo=` |
Mérés: `verify_release_signature` OK mindhárom; egy bájt módosítása után elutasítva; pontosan egy `release` és egy `cic_countersign` blokk; a Relay `registryrelease.Verify` (`Current`, ugyanaz a hívás, amit a materializáció `judgeCorrespondence` végez) az **aktív 2027-es policy-val** mindhármat befogadja, most és 2027-01-05-én. **Nem publikált** helyi kiadások (mint a 12-17-i VCN-é).

## P-1: a primitives release mérése (2026-12-28)
A valódi `primitives/@v0.2.1` rekord (`release/cic-primitives-v0.2.1.yaml`, sha256 `e5d8268aede0d24f…`, a 2026-12-17-i anyaggal egyező) a Relay változatlan `registryrelease.VerifyPrimitive`-jével, `Current` módban: **a 2026-os operátori policy-val (`poc-m3-2026-12-17/schema-release-admission/release-policy.json`) befogadva** ma és 2026-12-31T13:00Z-kor; **elutasítva** 2027-01-05-én (`CHAIN_NOT_ANCHORED`, `SIGNER_NOT_AUTHORIZED`) és a 2027-es policy-val is. Tehát a P-1 működik, a futásnak és az ellenőrzésének **2026-12-31 13:22 UTC előtt** kell megtörténnie; utána a primitives-ellenőrzés `Current` módban nem ismételhető (dokumentált korlát).

## Egyesített valódi policy (v0-real), 2026-12-28 — **tulajdonosi megerősítést kér**
A Relay tesztoldali release-írója **egyetlen** policy-t ír a release- és a primitives-ellenőrzés helyére is (`demo_semantic_test.go`: `c.policy` → `verify/release-policy.json` és `verify/primitive-release-policy.json`). A 2027-es sémák/correspondence-ek és a 2026-os primitives rekord egy policy alatt csak úgy fogadhatók be, ha a policy mindkét láncot horgonyozza. Ezért készült az **egyesítés** (a 2027-es aktív policy és a 2026-12-17-i policy anchors/intermediates/signers/revocations uniója, semmi szűkítés vagy új szereplő): `registry-trust-policy-v0-real.json`, sha256 `5de8a19953f37ac80143f6f3c2d66d75d8186412629a110d267167e500f778d0`. Az aktív `abb44f74…` policy változatlan, a baseline policyk érintetlenek.
Mért (a Relay változatlan ellenőrzőivel): az egyesített policy mind a **hat 2027-es aláírt elemet** (3 séma + 3 correspondence) befogadja most és 2027-01-05-én, és a **valódi primitives v0.2.1 rekordot** most (2026-12-31 13:22 UTC előtt); utána a primitives elutasítva (dokumentált P-1 korlát).
