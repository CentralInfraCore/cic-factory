# v0 valódi OCI D1–D6 — eredmény (két objektum: VCN + Subnet), 2026-12-30

Státusz: **mért** a „Mért" részekben, a „Dokumentált" és „Nyitott" részek külön jelölve. Helyi anyag, nem publikált; az evidencia a
`v0-orchestration/runs/real-5/` alatt van (`SHA256SUMS`, 417 sor), a nyers OCI-audit az OCI-fiók e-mail-címét tartalmazza: publikálás előtt szűrni kell.

## 1. Mit mértünk

A valódi, Frankfurt régióbeli OCI-n lefutott a v0 D1–D6 forgatókönyv **VCN + Subnet** objektumokkal (Instance nélkül). Relay `8c1c565`
(CIC_Relay #349 mergelve, azaz #348 `c6fe78b` + az adoptált azonosítók paraméterezése), Oracle-modul és WASM a rögzített pinek szerint
(`PINS.v0-d1d6.env`), futási rekord `real-5`, író token 2 órás, a futás végén visszavonva és igazolva.

| Fázis | Mért eredmény |
|---|---|
| D1 (tulajdonos) | VCN `cic-v0-vcn` és `prod-subnet` létrehozva, 12:03 UTC |
| D2 | 2 adoptálás (valódi OCID-kkal), S0 `sha256:d9f5ef54…` |
| D3 (tulajdonos) | S1 VCN `team=net-a` (`c6f042ae…`), S2 Subnet `env=stage` (`7bee3d13…`), S3 VCN `team=net-b` (`95af886c…`), mind különböző digest; a Relay a valódi Subnet-címkét is látta |
| D4 (tulajdonos) | a VCN lezárása a függők előtt `HAS_DEPENDENTS` (422); Subnet és VCN lezárása sikeres; S4 (megerősített hiány) `bae215ab…` |
| D5 | audit D1 óta 0 író hívás; S2 promóciója (intent `fa52e5e`); a száraz futás nem küldött semmit |
| D6 | 2 létrehozás, mindkettő `http 200`, bound; S5 `cfc7e4bc…` **MATCH** az S2-vel (hibalista üres), az S3-tól 1 ponton tér el |
| Ellenőrzés | 6 csomag ACCEPTED, 2 lezárás hibák nélkül |
| Független audit | az író összesen **2** nem-GET hívást tett: `CreateVcn` 12:47:07 és `CreateSubnet` 12:47:08 UTC; az owner 7 írása (D1, D3, D4) elkülönül |
| OCI a végén | csak a `cic-poc-m1` VCN; a `cleanup` (13:12 UTC) törölte a Relay két objektumát |

## 2. Hogyan jutottunk ide (a kísérletek)

- **12-28 (korábbi valódi futás):** A1.Flex kapacitáshiba is előfordult (a pontos részletek a korábbi baseline-jegyzetekben).
- **12-29 `real-1`:** E2.1.Micro `Out of host capacity`; a VCN-t és a Subnetet töröltük.
- **12-29 `real-2`:** D1 sikeres (3 objektum), a D2-ben az **Instance adoptálása `POLICY_TARGET`-tel elutasított**. A hostsign policy jól utasított el: a release-építő csak a demo-azonosítókat kötötte, a valódi Instance/Subnet OCID-t nem. A szimulátor ezt elfedte. Javítás: CIC_Relay #349 (`CIC_DEMO_ADOPT_INSTANCE_ID` / `CIC_DEMO_ADOPT_SUBNET_ID`, szigorú egész-azonosító forma, pozitív és negatív kontroll a boot volume olvasásig; a policy szabályai nem lazultak).
- **12-30 reggel:** a `d1`/`d1b` legalább ötször kapott `Out of host capacity` hibát (E2.1.Micro, AD-1). A tenancy limitje: E2 Micro csak AD-1-ben (2), AD-2/AD-3-ban 0; A1.Flex 2 OCPU / 12 GB mindhárom AD-ben, de egy 1 OCPU / 6 GB próba mindháromban kapacitáshibát adott. Ez szolgáltatói oldali, nem CIC-hiba.
- **Forgatókönyv-változtatás (a tulajdonos döntése):** az infra-oldali bizonyítás Instance nélkül. `V0_KINDS=vcn,subnet`; alapértelmezés a három objektum. Szintetikusan előbb mérve: 2 objektum — 2 létrehozás, 6 csomag, 2 lezárás, MATCH; a 3 objektumos regresszió — 3 létrehozás, 9 csomag, 3 lezárás, MATCH.

## 3. Leletek a szimulátorhoz képest (mért)

1. **A Relay által létrehozott Subnet eltér az eredetitől:** `prohibit-public-ip-on-vnic = False` (az eredeti, tulajdonos által létrehozott `True`). Az S2 és az S5 kivetítésében ez a mező nincs benne, ezért a `MATCH` nem látja; az összevetés `not_claimed` listája az Instance publikus címét említi, a Subnet-flaget nem. Nem kezeltük: a Subnet-létrehozás szerződése a CIDR-t, nevet és címkét adja át.
2. **Az `audit-writes` vakfoltos volt:** a tenancy-gyökér compartmentet kérdezte, a POC compartment gyerek, ezért 4 esemény jött 55 helyett és a „0" nem volt mérés. Javítva (`--compartment-id "$SCOPE"`), újramérve a fenti eredménnyel. Lecke: a kapu nem bukhatott volna.
3. **`v0_execute_intent.py` a szimulátor útvonalán keresett:** a valódi release a `CIC_REAL_RT` alatt van; a D5 száraz futása és a D6 ezen elhasalt, **a Relay hívása előtt**, így nem történt írás. A száraz futás hibáját a `| tee` elnyelte, ezért a futtató nem állt meg; javítva (hiba esetén megáll), és külön `resume_d5_real.sh` készült, hogy a D2–D4 ne ismétlődjön (a törölt objektumok nem adoptálhatók újra).
4. **Az író token `revoke -self`-je tiltott:** a token `-no-default-policy`-val készült. A visszavonás az admin tokennel megy (`vault token revoke <token>`), az ellenőrzés a writer tokenes `vault token lookup` (`invalid token`). A `writer-vault-setup.sh` üzenete javítva.

## 3a. Döntés (tulajdonos, 2026-12-30)

A Subnet `prohibit-public-ip-on-vnic` eltérése **ismert korlát marad**: a Subnet-létrehozás szerződése nem viszi át, az összevetés (`MATCH`) nem fedi, a v0 hatóköre nem bővül. A korlát a v0 állításaiban kimondandó, nem javítandó ezen a szálon.

## 4. Dokumentált, nem mért

- Az Oracle-modul Instance-művelete és a hozzá tartozó hostsign-olvasások (attachments, boot volume) ezen a futáson nem szerepeltek; a #349 kontrolljai ezt policy-szinten fedik, valódi adoptálással nem mértük.
- Az OCI audit napló késése percekben mérhető; az utolsó mérés a futás után ~20 perccel történt.

## 5. Nyitott

- A három objektumos valódi futás (Instance) a kapacitásra vár; a #349 javítása azon az ágon még valódi OCI-n nem ismételt.
- A helyi commitok (workdir, orchestration) nincsenek pusholva; az evidencia a titkosított tárba még nem került át; az IAM `VCN_CREATE` bővítés bent van.

## 6. Szabálykövetés

Szolgáltatói hiba esetén megálltunk és a konkrét hibát vizsgáltuk; automatikus jogosultságbővítés nem volt; a Relay a D1–D5 alatt nem írt; az OCI-írásokat (D1, D3, D4, takarítás) a tulajdonos végezte a saját profiljával, a Relay írását kizárólag a D6 két létrehozása adja.
