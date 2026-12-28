# v0 valódi OCI — teljes folyamat futtatási terve (2026-12-28, TERV; írási GO nélkül nem él)

Cél: „egy VCN, egy Subnet, egy privát VM teljes, bizonyítható életciklusa" **egyetlen, megszakítás nélküli menetben**, a már mért darabokból. A terv csak azt állítja, amit mértünk; ami nem mért, **[M]**-mel jelölt, és a megfelelő kapu előtt mérni kell.

## 0. Határidő és előfeltételek
- **Primitives P-1:** a `primitives/@v0.2.1` ellenőrzése `Current` módban **2026-12-31 13:22 UTC-ig** ismételhető; a futás és az offline ellenőrzés ezen belül legyen (a bizonyíték keletkezzen az ablakban).
- Relay: a `main` `4d49851…` (PR #345) állapotára új pin; a worktree `_wt/relay-v0-real` detached `591984d`, a `PINS.real.env` és a `relay-up-real.sh` pin-ellenőrzése frissítendő (**új pin = új GO**).
- Az ingyenes Instance (`VM.Standard.E2.1.Micro`, AD-1, 50 GB boot, publikus IP nélkül): a paraméterfájl változatlan `15e501ca…`; az A1.Flex **nem** része a tervnek (500, ok ismeretlen).
- Hibák, amiket a terv már kezel: `RESPONSE_TOO_LARGE` (korlát 65536, **[M] valódi futáson még nem mért**), logikai VCN-név = `cic-poc-m1`, adoptálás **előtt** nem fut a `set`.

## 1. Építendő, mielőtt futtatunk (nincs OCI-hívás, nincs írás)
| # | tétel | miért | kapu |
|---|---|---|---|
| B1 | **A létrehozás utáni vektorgyártó** (`real_kind_vectors.py`): a valódi `-src2027` Subnet/Compute séma + aláírt correspondence + az OCI által adott azonosítók → a `request-<kind>.json` és a `verify/kinds/<kind>/` anyag, ugyanazzal a policy-val és primitives-rekorddal | e nélkül a Subnet/Instance láncellenőrzése nem fut (eddig sosem automatizált) | helyi teszt a mért VCN-esettel analóg módon; egy minta-azonosítóval szárazon, az ellenőrző kimenete rögzítve |
| B2 | **Egy menetet vezérlő forgatókönyv** (`run-real.sh`): a lépések sorrendje, minden lépés után a feltétel ellenőrzése, megállás bármely eltérésnél, újrapróba nélkül | a mostani futás kézzel, lépésenként ment | szárazon a szimulátoron (szintetikus baseline-nal) végigfutni |
| B3 | A **kimenő hálózat**: marad a relay saját hostja + tiltott tartományok (nem hoszt-tűzfal); a doksiban rögzített korlát | sudo/tűzfal nem kell | nincs |
| B4 | Új pin: Relay `main` commit, `instance-params-micro.json`, `PINS.real.env`, a B1/B2 scriptek digestje | a tulajdonosi GO digest-kötött | digestek az írási GO-kérésben |

## 2. Tulajdonosi lépések (a GO előtt/után)
1. `sudo swapoff -a`, a titkosított tár megnyitása, az M1 Vault indítása és feloldása.
2. **IAM újra felépítése** a már mért `writer.json`/`observer.json` szerint (csoport, felhasználó, API-kulcs, policyk); az IAM-et én nem hozom létre. **[M]** A korábbi futás szerint a `request.permission` feltételek CreateSubnet/LaunchInstance-re működtek (micro shape).
3. `writer-vault-setup.sh` → új, **2 órás** futási token. A futás tervezett hossza ~35–40 perc (korábbi mérés: kb. 40 perc a teljes ciklusra), a token elég; a futás kezdete előtt a hátralévő idő legyen ≥ 90 perc.
4. A külső drift-írás (az Instance `env` tagja) **a te lépésed a forgatókönyv megjelölt pontján**.

## 3. A futtatás sorrendje (egy menet, provider-írás ≤ 10, a már mért tervvel azonos)
Minden lépés után a relay-állapot és (ahol van) az OCI-oldali olvasás egyezik; eltérésnél megállás, újrapróba nélkül.
| # | lépés | írás? | feltétel a továbblépéshez |
|---|---|---|---|
| 1 | relay indítása `write` fázisban (pin-ellenőrzés), VCN adoptálás | nem | `ADOPTED` |
| 2 | VCN megfigyelés (`set`), offline ellenőrzés | nem | `CONFORMANT`, `full_acceptance: ACCEPTED` |
| 3 | `create_subnet` + kötés | 1 | `COMPLETED`, `bound: true`; OCI olvasás: `AVAILABLE` |
| 4 | **B1: Subnet-vektorok** a létrehozott azonosítóval, Subnet megfigyelés + offline ellenőrzés | nem | verdikt CONFORMANT [M] |
| 5 | `create_instance` (micro) + kötés | 1 | `COMPLETED`; hiba (pl. 500/kapacitás) esetén **megállás**, a Subnet marad, jelentés |
| 6 | **B1: Instance-vektorok**, megfigyelés + offline ellenőrzés | nem | verdikt INCOMPLETE (elfogadott: cpu/mem/disk/spot `unprovable`) |
| 7 | **tulajdonos: külső drift** (`env=drift`) | tulajdonosi | OCI olvasás mutatja a driftet |
| 8 | megfigyelés (DRIFT), engedélyezett helyreállítás `update_instance` `env=prod` | 1 | OCI olvasás: `env=prod` |
| 9 | függőségvédelem: `delete_subnet` Instance mellett | **nincs** | `DEPENDENTS_PRESENT` (422); provider-írás nincs |
| 10 | `delete_instance` + lezárás, `delete_subnet` + lezárás | 2 | mindkettő `RELEASED`; a lezárás előtt a **TERMINATED Instance miatt a lista nagyobb**: a 65536-os korlát igazolása [M] |
| 11 | újralétrehozás: `create_subnet`, `create_instance` + kötés | 2 | `COMPLETED` mindkettő; `RESPONSE_TOO_LARGE` esetén megállás |
| 12 | offline evidenciaellenőrzés (VCN, Subnet, Instance), az egész lánc lezárása | nem | a verdiktek a 4./6. lépés szerint |
| 13 | végső takarítás **a CIC-ből**: `delete_instance` + lezárás, `delete_subnet` + lezárás; a VCN marad | 2 | `RELEASED`; OCI olvasás: nincs Instance/Subnet |
Provider-írás összesen: 3(1) + 5(1) + 8(1) + 10(2) + 11(2) + 13(2) = **9**, a tulajdonosi drift-íráson kívül.

## 4. Megállási és visszaállítási szabályok
- Bármely kapu bukásánál vagy váratlan OCI-hibánál **megállok**, újrapróba nélkül; jelentés, a te döntésed következik.
- Visszaállítás: CIC-törlés; ha a CIC nem tud (pl. bekötetlen erőforrás), tartalék az OCI CLI (`terminate --wait-for-state SUCCEEDED`, `subnet delete`, boot volume ellenőrzés: `[]`); a VCN-hez nem nyúlunk.
- A futás végén (te): a token **visszavonása és az ellenőrzése**, majd Vault/tár zárása, IAM visszaállítása, `swapon -a`; a bizonyíték a titkosított tárba.

## 5. Mit ne várjunk (őszintén)
- A Subnet/Instance offline ellenőrzése (4., 6. lépés) **új, nem mért automatizmus**; ha a vektorgyártó (B1) nem tud valódi azonosítóval érvényes anyagot adni, a lépés „nem mért"-ként jelölt, és a futás nem hazudja sikernek.
- Az Instance verdikt INCOMPLETE marad (I-1).
- Az Intent/Approval aláírói, a manifest-aláíró, a modul-aláíró lánc és az Oracle WASM futási bizalma szintetikus (dokumentált, elfogadott).
- A kapacitás (Always Free micro) nem garantált; a 5. és 11. lépés megállhat.

## 6. Mikor indulhat
B1–B4 kész és a szárazon futtatás zöld → új, digest-kötött **írási GO-kérés** a pinekkel → tulajdonosi előkészítés (2. pont) → futás. Az időablak: 2026-12-31 13:22 UTC előtt.
