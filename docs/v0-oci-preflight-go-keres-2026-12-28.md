# v0 valódi OCI — felmérés és összevont GO-kérés (2026-12-28)

Állapot: **csak helyi olvasás történt**; OCI-hívás, aláírás, tanúsítványkiadás, push nem.

## Kész
- Séma-release `compute-resource.v0.1.0-src2027.yaml`: aláírva, helyi commit `a10e0306…` (registry ág), unsigned `168cb707…`, signed `368e8259…`; a Relay ellenőrzője a 2027-es policy-val elfogadja (`docs/v0-schema-release-2027/`). Push/PR/merge: nincs.
- 2027-es bizalmi anyag a meglévő mechanizmusokon, **még nem aktiválva**: `registry-trust-policy-2027.json` (`AdmitPolicy`), `signing-trust.2027.env`. A modul oldalán a Relay három detached bemenetet vár: `CIC_SOURCE_CA_BUNDLE`, `CIC_MODULE_SIGN_AUTHORITIES`, a modul `.pem`/`.envelope.json`/`.sig` fájljai.

## Helyi OCI-konfiguráció (`~/.oci/config`, kulcs nem olvasva)
| profil | tenancy-régió | kulcsfájl |
|---|---|---|
| `DEFAULT` | oc19 realm, eu-frankfurt-2 | van, 0600 |
| `POC` | oc1, eu-frankfurt-1 (a korábbi valódi VCN-mérés célja) | van, 0600 |

- A valódi teszt-compartment, VCN és az identitás azonosítói a **zárt titkosított tárban** vannak (`~/.local/share/cic-m1`, `plain/` most üres); a `config` onnan olvasható csak a tulajdonos megnyitása után. Ezért a compartment és az identitás megfelelősége **helyben nem igazolható**.
- IAM-jogosultság helyből nem mérhető; csak OCI olvasó híváson át.
- A korábbi rehearsal `target.json`-ok szintetikusak: nem egyeznek a `POC` profillal (ez várt).
- Írási IAM (VCN/Subnet/Instance) a lezárási lista szerint nem létezik: külön jóváhagyás.

## Ahol a lánc megszakad: Oracle WASM aláírása a 2027-es lánccal
A modell létezik, de a híd megszakad: (1) a 2027-es levél EKU-ja nem CodeSigning, a Relay betöltője azt követeli; (2) nincs production envelope-előállító (csak a demó tesztíró). Digest-kötött GO a WASM aláírásra ezért **most nem adható**; a digest az envelope előállítása után ismert.

## Összevont GO-kérés (javaslat, a tulajdonos szavaival erősítendő meg)
**A. OCI olvasási preflight** (egy lépés): a `POC` profil, eu-frankfurt-1, az M1-es teszt-compartment; legfeljebb: identitás (`GetUser`), compartment olvasás, VCN/Subnet/Instance lista és a hozzájuk tartozó policy-lista olvasása; írás nincs; újrapróba nincs; a válaszok titkosított tárba kerülnek. Előfeltétel: a tulajdonos megnyitja a tárat (swap ki, jelszó).
**B. Aláírás** csak, ha a tulajdonos dönt a CodeSigning-levélről (kiadása a CICDeveloperCA2027-ről) és az envelope-előállítóról; különben a modul marad a demó futásidejű bizalmán (M1 precedens), a séma és a Relay policy a valódi 2027-es láncon.
