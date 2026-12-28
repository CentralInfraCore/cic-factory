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
