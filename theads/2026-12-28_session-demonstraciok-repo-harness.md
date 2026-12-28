# Session napló — a Relay PR #345, a cic-demonstrations repo és a reprodukciós harness (2026-12-28)

**Visszamenőleg készült**, 2026-12-28-án, a session `.jsonl` transcriptjéből (`f766a997-4892-416c-ac78-856353c8d9a1`); nem menet közben vezetett napló. Az előző napló (`2026-12-28_session-v0-valodi-oci-irasi-fazis.md`) 2026-12-28 11:24 UTC-ig tart; ez a folytatása. Tartalma: a hostsign válaszkorlát javítása és a Relay PR #345, a futtatási terv, a `cic-demonstrations` repo átszervezése (02–07 baseline, README), a reprodukciós harness és a címkék. Az események utáni állapot: a `cic-demonstrations` `main`-je tartalmazza a 01–07 baseline-t és a harness-t; a cic-factory két helyi commitja (`22b7e8f`, `6e31b1f`) nincs pusholva.


### 2026-12-28 11:24 — Claude

~~~~~
Az átnézés tiszta: a titokmintákra nincs találat. A 31 találat nagy része a terminál promptjában a helyi felhasználónév. Mellette `etag`, nyilvános kulcs és a canary-literálok szöveges említése áll, privát kulcs vagy token nincs benne. A promptnevet a korábbi naplók is szó szerint őrzik.

**Mi készült el:**
- `theads/2026-12-28_session-v0-valodi-oci-irasi-fazis.md`, helyi aláírt commit `3ce6320`, **push nélkül**.
- A napló a 2026-12-21 20:59 UTC után, korábban nem naplózott szakaszt fedi (2026-12-22-től 12-28 11:24 UTC-ig). A fejléce kimondja, hogy visszamenőleg készült a transcriptből.
- Az eszköz (`tools/session-transcript.py`) 567 blokkot vett át (174 felhasználói, 393 Claude), 41 rendszerüzenetet és 2 olvashatatlan sort kihagyott.
- Maszkolt: 31 OCID, 14 e-mail-cím, 21 home-útvonal. A titokkereső nem talált maradék mintát (rc=0).

**A naplózást a commit után ellenőriztem**, de a commit helyi, történetmódosítás nélkül, így ha bármi gond lenne, egy követő commit javítja.

Nyitva maradt a te oldaladon: a Vault és a tár zárása, az IAM visszaállítása (policy, csoport, user, API-kulcs), `sudo swapon -a`, a push és az ágak törlése. A naplót csak külön szóra pusholom.
~~~~~


### 2026-12-28 11:25 — Felhasználó

~~~~~
Az IAM visszaállítva, mehet a push
~~~~~


### 2026-12-28 11:25 — Claude

~~~~~
Az ütköző fájl azonos az origin változatával, ezért biztonságosan félretehető. Átnevezem (nem törlöm), utána a merge és a push.
~~~~~


### 2026-12-28 11:26 — Claude

~~~~~
A push megtörtént: a cic-factory `main` az `origin`-nal azonos, `4c0f476..d5661c3`, force és története-átírás nélkül.

**Amit tettem:**
- A lokális `main` 34 commit előtt és 223 mögött volt (eltért az `origin`-tól). Az `origin/main`-t egy merge committal (`d5661c3`, hook-aláírt) beolvasztottam, ütközés nélkül.
- Egy untracked fájl (`theads/2026-12-03_session-regi-pr-lezaras.md`) ütközött az origin változatával. A két verzió bájtra azonos volt, ezért átneveztem, nem töröltem: `[MASKED:home-path]/.claude-personal/jobs/f766a997/tmp/2026-12-03_session-regi-pr-lezaras.md.local`.
- Pusholt tartalom: a v0 valódi OCI dokumentáció (`docs/v0-real-chain/`, `docs/v0-oci-iam/`, a futtatási pin és tervek), a 2027-es kiadási és PKI-dokumentumok, és a theads-napló `3ce6320`.

**Nem pusholtam, mert nem a te szavad vonatkozott rájuk:**
- A Relay `feature/v0-real-oci` ág és a registry `release/…-src2027` ágak (helyiek maradnak).
- A többi untracked `theads/` napló (korábbi session-ök).

A te oldaladon maradt a Vault és a tár zárása és a `sudo swapon -a`. Az ágak törlése is a tiéd.
~~~~~


### 2026-12-28 11:27 — Felhasználó

~~~~~
kérem a vault zárolásának parancsát
~~~~~


### 2026-12-28 11:27 — Claude

~~~~~
A token már vissza van vonva, ezért csak a Vault tárolójának megállítása, a titkosított tár zárása és a swap visszakapcsolása marad. Az `m3.sh close` ennél több lépést is tartalmaz (újra visszavon), ezért az alábbi három lépést ajánlom, ebben a sorrendben:

```
docker stop cic-m1-vault
~/sync/git.partners/CentralInfraCore/_wt/relay-m1-two-cidr/scripts/m1_evidence_store.sh close
sudo swapon -a
```

Mielőtt lezárod, két ellenőrzés:
- Az `docker ps --filter name=cic-m1-vault` legyen üres a stop után.
- A `mountpoint ~/.local/share/cic-m1/plain` legyen `is not a mountpoint` a store zárása után. A bizonyíték a `runs/` alatt marad, titkosítva.

Ha a store zárás azt írja, hogy a mount foglalt, először nézd meg, hogy nem fut-e még konténer vagy shell abból a könyvtárból (`lsof +D ~/.local/share/cic-m1/plain`). Én nem tartok nyitva semmit: a relay és a hálózat már leállt.
~~~~~


### 2026-12-28 11:28 — Felhasználó

~~~~~
<pasted_content id="e2f6">
sinkog@pizza:~/sync/claude_factory/CIC/workdir$ oci bv boot-volume list --profile POC --region eu-frankfurt-1 --availability-domain GZpn:EU-FRANKFURT-1-AD-1 --compartment-id [MASKED:oci-ocid] --query "data[?\"lifecycle-state\"!='TERMINATED'].{n:\"display-name\",s:\"lifecycle-state\"}"
[]
sinkog@pizza:~/sync/claude_factory/CIC/workdir$ docker stop cic-m1-vault
cic-m1-vault
sinkog@pizza:~/sync/claude_factory/CIC/workdir$ ~/sync/git.partners/CentralInfraCore/_wt/relay-m1-two-cidr/scripts/m1_evidence_store.sh close
sinkog@pizza:~/sync/claude_factory/CIC/workdir$ sudo swapon -a
[sudo: authenticate] Password:       
sinkog@pizza:~/sync/claude_factory/CIC/workdir$  docker ps --filter name=cic-m1-vault
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
sinkog@pizza:~/sync/claude_factory/CIC/workdir$ mountpoint ~/.local/share/cic-m1/plain
[MASKED:home-path]/.local/share/cic-m1/plain is not a mountpoint
sinkog@pizza:~/sync/claude_factory/CIC/workdir$ 
</pasted_content id="e2f6">
~~~~~


### 2026-12-28 11:28 — Claude

~~~~~
A lezárás rendben megtörtént, a kimenet alapján:
- A Vault konténer leállt, a `docker ps` üres.
- A titkosított tár zárva (`is not a mountpoint`).
- A swap vissza van kapcsolva (`swapon -a`).
- A boot volume lista `[]`, tehát az OCI-ban nincs maradék.

**Az állapot most:**
- **OCI:** nincs élő Instance, Subnet vagy boot volume. A VCN `cic-poc-m1` változatlan (`team=net`, `env=prod`). Az IAM visszaállítását te jelezted.
- **Titkok:** az író token visszavonva, a Vault és a tár zárva.
- **Repo:** a cic-factory `main` pusholva (`d5661c3`), a theads-napló bent. A Relay `feature/v0-real-oci` ág és a registry ágak helyiek, nincsenek pusholva.

**Nyitott pontok (nem blokkolók):**
- A hostsign `max_response_bytes: 4096` valódi blokkoló a `list_instances`-nél, és az A1.Flex 500 oka ismeretlen. Mindkettő rögzítve van a `docs/v0-real-chain/real-write-phase-2026-12-28.md`-ben.
- A Subnet és az Instance offline láncellenőrzése nem készült el, az Instance verdikt INCOMPLETE marad (elfogadott korlát).
- A primitives v0.2.1 ellenőrzése 2026-12-31 13:22 UTC után `Current` módban nem ismételhető.
- A registry ágak törlése és a Relay-ág sorsa a te döntésed.

Ha új munkát kezdesz (például a válaszkorlát javítását vagy a Subnet/Instance vektorait), azt új GO-val és új pinnel indítom.
~~~~~


### 2026-12-28 11:55 — Felhasználó

~~~~~
javítsd a hostsign válaszkorlátot
~~~~~


### 2026-12-28 11:56 — Claude

~~~~~
A hostsign válaszkorlát javítva, de csak a valódi futás release-ében, és az OCI-hoz nem nyúltam. A release (`r5`) helyi, a relay nincs elindítva.

**Mit változtattam:**
- A valódi futás host-policyja (`limits`) a `max_response_bytes` értékét 4096-ról 65536-ra emeli. Ez ugyanaz a határ, amit más, már mért folyamatok használnak. A kérés-korlát (4096) és az időkorlát (2000 ms) változatlan.
- A szintetikus baseline ugyanúgy 4096-ot használ, mert az emelés csak akkor érvényes, ha a valódi paraméterfájl be van állítva. Más trust- vagy kapu-feltétel nem lazult.
- Az új Relay-commit `8bd0aceedbfe1e8d52a2142fb6f7790bffe94173` a `feature/v0-real-oci` ágon, aláírva és helyi. A termelési kód nem változott: a relay bináris sha256 továbbra is `61c67fc7…`. A release-ben `max_response_bytes: 65536` látszik.

**Új pin:**
- Relay: `8bd0aceedbfe1e8d52a2142fb6f7790bffe94173`.
- `PINS.real.env`: `ce5fe0db14c3102e53d26f812be9b8e02aeaafec5dee99034d93e87025f2cbef`.
- `instance-params-micro.json`: változatlan, `15e501ca…`.
- A pin-dokumentáció a cic-factoryban helyi commit (`22b7e8f`), push nélkül.

**Mérés nincs:** a javítás valódi OCI-n még nem futott. A korábbi `RESPONSE_TOO_LARGE` mérésből (5203 bájt a két TERMINATED Instance mellett) a 65536 bőven elég, de csak egy új valódi futás bizonyítaná. Ahhoz újra kellenek: a nyitott tár és Vault, új író token (ez a te lépésed, új GO-val), az IAM újra felépítése, és `sudo swapoff -a`. Az IAM-et visszaállítottad, így jelenleg nincs író jog.

Ha akarod, a következő lépés csak egy olvasó mérés lenne: a javított release-szel a VCN-t megfigyelnénk, hogy a limit nem hoz regressziót. Írás a javítás igazolásához nem kell. Új futtatás csak a te explicit GO-ddal és tokenedmmel indul.
~~~~~


### 2026-12-28 11:57 — Felhasználó

~~~~~
pushold a Relay ágat
~~~~~


### 2026-12-28 11:58 — Claude

~~~~~
A Relay ág felkerült: `feature/v0-real-oci` az `origin` (CIC_Relay) új ága, 6 aláírt commit az `e4f384e` baseline fölött (`a0ff346` … `8bd0ace`). Force és történetmódosítás nélkül, a `main` és a baseline ágak érintetlenek.

PR-t nem nyitottam. Mivel a PR az ág lezárásához kell, jelzem, ha akarod: az ág csak tesztfájlokat és egy scriptet tartalmaz (`scripts/real_vcn_vectors.py`), termelési Go-kód nincs benne. A merge a te döntésed.
~~~~~


### 2026-12-28 11:59 — Felhasználó

~~~~~
nyisd meg a PR-t a Relay ágra
~~~~~


### 2026-12-28 11:59 — Claude

~~~~~
A PR megnyílt: https://github.com/CentralInfraCore/CIC_Relay/pull/345, `feature/v0-real-oci` → `main`, 6 commit, 7 fájl (187 sor hozzáadva, 19 törölve).

A leírás kimondja:
- **Változás:** csak tesztfájl és egy script (`scripts/real_vcn_vectors.py`), termelési Go-kód nincs benne. A relay bináris azonos a baseline-éval (`61c67fc7…`).
- **Hatókör:** minden változás inaktív, hacsak a `CIC_REAL_INSTANCE_PARAMS` nincs beállítva, a szintetikus folyamatok változatlanok.
- **Mért:** a VCN megfigyelése CONFORMANT és `full_acceptance ACCEPTED`. Az írási fázis a micro shape-en lefutott.
- **Nincs fedve:** a Subnet/Instance offline láncellenőrzése, az Instance INCOMPLETE verdikt, a hoszt-szintű egress-szűkítés. A 65536 bájtos válaszkorlát még nincs újramérve valódi futáson.
- **Blokkolók:** az A1.Flex 500-as hibája és az eredeti 4096 bájtos korlát (utóbbi javítva).

A PR-leírás nem tartalmaz AI-attribúciós sort, a globális szabályod szerint. A CI még nem futott le rajta, a merge a te döntésed.
~~~~~


### 2026-12-28 12:07 — Felhasználó

~~~~~
nézd meg a PR CI-ját és mergeld
~~~~~


### 2026-12-28 12:10 — Claude

~~~~~
Pusholva (`ce19c65`), a CI fut. Várom az eredményt.
~~~~~


### 2026-12-28 12:12 — Claude

~~~~~
Egy valódi hiba maradt: a Black formátumellenőrzés a `real_vcn_vectors.py`-n. Javítom.
~~~~~


### 2026-12-28 12:21 — Claude

~~~~~
A PR #345 mergelve a CIC_Relay `main`-be: merge commit `4d4985175639c72fbbfedf02ad0b46f348f39a74`, HEAD-hez kötve (`591984d`), mind a CI-ellenőrzés zöld volt (`mergeStateStatus: CLEAN`).

**A CI az első körben piros volt, három okból:**
- **docgate:** a `main` függvénynek nem volt doc kommentje a `real_vcn_vectors.py`-ban, ezt pótoltam.
- **Black:** a script formázása nem felelt meg, ezt `black`-kel javítottam (két külön commit).
- **objqueue / mutation-pr / completeness:** az ág 29 commit-tal le volt maradva a `main` mögött (hiányzott a `tools/objmutexec`). A `main`-t bemergeltem az ágba (nem rebase, nincs történetmódosítás), utána ezek zöldek lettek.

A fix commitok csak formázás és doc komment, a viselkedés nem változott.

**A `main` állapota:**
- A PR 6 eredeti commit-ja, a 3 javítás és a merge commit van benne.
- A termelési Go-kód nem változott. A `main`-ben a valódi OCI futás támogatása inaktív, hacsak a `CIC_REAL_INSTANCE_PARAMS` nincs beállítva.

**Nem ellenőriztem:** a merge utáni `main` CI-ját (post-merge push-trigger). Ezt külön ellenőrizzem, ha kéred.

A helyi `feature/v0-real-oci` ág és a worktree (`_wt/relay-v0-real`) megmaradt. A távoli ág törlése a te döntésed.
~~~~~


### 2026-12-28 12:21 — Felhasználó

~~~~~
nézd meg a post-merge CI-t
~~~~~


### 2026-12-28 12:27 — Claude

~~~~~
A post-merge CI a `main` merge commitján (`4d49851`) zöld. A vizsgált pontok:
- A hét workflow-futás közül hat sikeres (`verify`, `docgate`, `manifest-check`, `wp4-acceptance`, `o1-cross-repo`, `engine-cross-repo`, `engine-cross-repo-v2`), a hetedik a `cancel-siblings`, ami kihagyva fut.
- A check-run szinten 11 sikeres és 7 kihagyott van, **bukás és megszakítás nincs**.
- A `verify` (a leghosszabb) is `success`-szel zárt.
- A `cir01-objqueue` és `cir01-rustqueue` ezen a commiton nem futott. A pull request-en igen, ott zöldek voltak.

Az eredményt ezzel a `main`-en igazoltnak tekintem, a fa a merge commitnak felel meg (`4d49851`).
~~~~~


### 2026-12-28 12:29 — Felhasználó

~~~~~
pisholva van aRelay ág
~~~~~


### 2026-12-28 12:30 — Claude

~~~~~
Igen, a Relay ág fent van, és a PR #345 tartalma már a `main`-ben van. A `feature/v0-real-oci` távoli ága a merge után is megmaradt. A törlése a te dolgod, én nem törlök ágat.

A helyi worktree (`_wt/relay-v0-real`) is megmaradt, a pin-scriptek (`PINS.real.env`, `relay-up-real.sh`) ezen az ágon dolgoznak. Ha az ágat törlöd, előbb szólj, hogy a pinek új, `main` alapú helyre mutassanak.
~~~~~


### 2026-12-28 12:31 — Felhasználó

~~~~~
töröld a Relay ágat
~~~~~


### 2026-12-28 12:32 — Claude

~~~~~
A `feature/v0-real-oci` ágat töröltem, távolit és helyit is. A törlés előtt ellenőriztem, hogy az ág teljesen bent van az `origin/main`-ben.

- **Távoli ág:** törölve, a `git ls-remote` már nem látja.
- **Helyi ág:** törölve (`591984d` volt a csúcsa). A worktree (`_wt/relay-v0-real`) detached HEAD-en maradt ugyanazon a commiton, hogy a pin-scriptekhez ne kelljen újat felvenni.
- **A pinelt commitok elérhetők maradnak:** a `8bd0ace` (és a többi) a `main` története része, a merge commit szülőjeként.

Egy figyelmeztetés: a `relay-up-real.sh` írási fázisa a worktree HEAD-jét a `8bd0ace` pinhez hasonlítja. A worktree most a `591984d`-n áll, ezért egy következő írási futásnál az a pin-ellenőrzés elutasítana. Új valódi futásnál úgyis új pin kell, azt akkor frissítem a `main` állapotához.
~~~~~


### 2026-12-28 12:33 — Felhasználó

~~~~~
elméletileg minden le tud futtni az egész elképzel workflo?
~~~~~


### 2026-12-28 12:33 — Claude

~~~~~
Elméletileg igen, de ma még nem fut végig egyben. A teljes elképzelt folyamatból egy lépés sem hiányzik koncepcionálisan, de néhány híd még nincs bekötve.

**Valódi OCI-n már lefutott, és mértem:**
- A meglévő VCN adoptálása, megfigyelése és CONFORMANT verdikt, offline `full_acceptance: ACCEPTED`.
- A Subnet és az Instance létrehozása a CIC-ből, az aláírt tagszerződésen át. Az A1.Flex 500-at adott, az Always Free micro működött.
- A külső drift, az engedélyezett helyreállítás és a függőségvédelem (`DEPENDENTS_PRESENT` elutasítás).
- A törlés és a lezárás, az újralétrehozás, majd a takarítás.

**Ami még nem futott végig egyben, és mi akadályozza:**
1. **A második ciklus bekötése:** a válaszkorlát hibán bukott. A javítás (65536 bájt) a `main`-ben van, de valódi OCI-n még nem mértem, ezért ez egy jelölt javítás, nem igazolt.
2. **A Subnet és az Instance offline láncellenőrzése:** a vektorok csak a létrehozás után készíthetők, mert az azonosítókat az OCI adja. Ezt a lépést sosem automatizáltam. Az Instance verdikt INCOMPLETE marad, mert a correspondence a cpu/memória/disk/spot mezőt `unprovable`-nek jelöli. Ez elfogadott korlát.
3. **A végső takarítás a CIC-ből:** a terv ezt kérte, a tartalék OCI CLI-vel történt.
4. **A teljes folyamat egy menetben:** egyetlen futásban ez még nem ment végig. Minden lépést külön futtattam, a kapacitáshiba és a válaszkorlát miatt két részre szakadt.

**Ami eleve nem a CIC dolga a folyamatban:** az IAM felépítése és visszaállítása, a Vault-token adása és visszavonása, a drift-írás. Ezek tulajdonosi lépések maradnak.

**Ami nem valódi, hanem szintetikus a láncban (dokumentáltan):** az Intent/Approval aláírói, a manifest-aláíró, a modul-aláíró lánc és az Oracle WASM futási bizalma.

**Őszinte becslésem:** egy következő futás elvileg végigmehet, ha a javított korláttal kezdünk, az Instance-t ismét micro shape-en hozzuk létre, és a Subnet/Instance vektorait a létrehozás után legyártjuk. Ezt viszont még nem mértem, tehát csak feltevés. Ha akarod, felállítok egy olyan futtatási tervet, amelyik ezt az egy hiányzó láncot (vektorok a létrehozás után) is automatizálja, hogy a következő menet tényleg egyben fusson.
~~~~~


### 2026-12-28 12:35 — Felhasználó

~~~~~
készíts futtatási tervet a teljes folyamatra
~~~~~


### 2026-12-28 12:35 — Claude

~~~~~
A teljes folyamat futtatási terve elkészült: `docs/v0-real-chain/teljes-futtatasi-terv-2026-12-28.md`, helyi aláírt commit `6e31b1f`, push nélkül.

**Mi van benne:**
- **Cél:** a VCN, a Subnet és a privát VM teljes életciklusa egyetlen menetben, csak a már mért darabokból. Ami még nem mért, azt a terv **[M]**-mel jelöli.
- **Sorrend:** 13 lépés kapukkal. Adoptálás és VCN-megfigyelés, Subnet létrehozás, Instance (micro), drift és helyreállítás, függőségvédelem, törlés, újralétrehozás és a végső takarítás a CIC-ből. A CIC összesen 9 provider-írást végez, a drift-írás a tiéd.
- **Megállás:** bármely kapu bukásánál megállok, újrapróba nélkül. A visszaállítás a CIC-törlés, tartaléknak az OCI CLI.

**Amit előbb meg kell építeni (nincs OCI-hívás, nincs írás):**
- **B1:** a létrehozás utáni vektorgyártó a Subnet és az Instance offline láncellenőrzéséhez. Ezt eddig sosem automatizáltam, ez a legnagyobb kockázat.
- **B2:** egy menetet vezérlő forgatókönyv, lépésenkénti feltétel-ellenőrzéssel.
- **B3, B4:** a kimenő hálózat korlátjának rögzítése és az új pin. A pin tartalmazza a Relay `main` commitját, a paraméterfájl és a `PINS.real.env` digestjét, valamint a B1/B2 scriptek digestjét.

**A te lépéseid:** `swapoff`, tár és Vault megnyitása, az IAM újra felépítése, új 2 órás futási token és a drift-írás a forgatókönyv megjelölt pontján. Utána a token visszavonása és ellenőrzése, a zárás és az IAM visszaállítása.

**Őszinte korlátok:**
- A 65536 bájtos válaszkorlát valódi futáson még nem mért. A terv a 10. lépésben igazolja.
- A Subnet és az Instance offline ellenőrzése új, mérendő automatizmus. Ha a B1 nem ad érvényes anyagot, a lépés nem mért marad, nem jelölöm sikernek.
- Az Instance verdikt INCOMPLETE marad.
- A kapacitás nem garantált, az Instance létrehozása megállhat.
- **Időablak:** a primitives v0.2.1 ellenőrzése `Current` módban 2026-12-31 13:22 UTC-ig ismételhető, tehát a futásnak előtte kell lennie.

Ha jóváhagyod a tervet, a B1–B2 építésével kezdem, szárazon, OCI-hívás nélkül. A valódi futás csak új, digest-kötött írási GO-val indul.

Elkezdhetem a B1–B2 építését a terv szerint?
~~~~~


### 2026-12-28 13:37 — Felhasználó

~~~~~
teljes elérési utat
~~~~~


### 2026-12-28 13:37 — Claude

~~~~~
A terv teljes elérési útja:

`[MASKED:home-path]/sync/claude_factory/CIC/workdir/docs/v0-real-chain/teljes-futtatasi-terv-2026-12-28.md`

Helyi aláírt commit: `6e31b1f`, push nélkül.
~~~~~


### 2026-12-28 13:58 — Felhasználó

~~~~~
öszintén miért nincs meg a "e nélkül a Subnet/Instance láncellenőrzése nem fut (eddig sosem automatizált)"?
~~~~~


### 2026-12-28 13:59 — Claude

~~~~~
Őszintén: nem találtam rá mért technikai akadályt. A hiányt részben a munka sorrendje okozta, részben az én indoklásom gyenge.

**Mi történt valójában:**
- A VCN-es vektorgyártót (`real_vcn_vectors.py`) azért építettem meg, mert a GO első köre a meglévő VCN megfigyelése és adoptálása volt, és ahhoz kellett az offline `full_acceptance`.
- A Subnet és az Instance correspondence-ét ugyanebben a szakaszban írtuk alá. Az írási fázis ezután már a futás lebonyolítására ment: pin, kapacitáshiba, micro shape, drift, takarítás. A két fajta offline ellenőrzése nem volt kérve, és én sem tettem hozzá, így kimaradt.
- Az írási fázis eredményeként ezt le is írtam: „Subnet/Instance offline chain verification was not produced". Hibaként nem kezeltem, csak nyitott korlátként.

**Ami a tervben elnagyolt:**
- A „létrehozás után készíthetők a vektorok, mert az azonosítókat az OCI adja" mondatot feltevésként írtam le, nem ellenőrzöttem. A VCN-nél a vektorok a valódi megfigyelés adataiból épültek, de azt nem néztem meg, hogy a Subnet és az Instance anyaga mennyiben függ a létrehozás utáni OCID-októl, és mennyi gyártható előre.
- A bizonyíték (a ledger, a kérések, az Instance és Subnet megfigyelései) a 12-28-i írási futásból megvan a titkosított tárban (`…-v0-real-write-lifecycle`). Ezen a nyers anyagon már most mérhető lenne, hogy az offline ellenőrzés mennyire fut, és hol bukik. Ezt nem néztem meg.

**Ezért a terv B1 pontja így pontatlan:** nem „új, ismeretlen automatizmus", hanem egy mérés nélküli feltevés. Az első lépés az lehetne, hogy a meglévő lifecycle-bizonyítékon megpróbálom lefuttatni a Subnet és az Instance ellenőrzését, és megnézem, mi hiányzik. Ehhez nyitva kell lennie a tárnak (swap, Vault nem kell, csak a gocryptfs), tehát a te szavad kell hozzá.

Megnyitod a tárat, hogy a meglévő bizonyítékon megmérjem a Subnet és az Instance offline ellenőrzését?
~~~~~


### 2026-12-28 14:00 — Felhasználó

~~~~~
ne hatagudj de a visszaállításnál viszont használod csipőből
~~~~~


### 2026-12-28 14:00 — Claude

~~~~~
Igazad van, ez következetlen.

- **Visszaállításnál ugyanazt a hiányt nem vettem komolyan.** A tervben a tartalékot („OCI CLI") úgy írtam le, mintha kész, ellenőrzött lépés lenne. Valójában menet közben rögtönöztem, és hibás is volt: a megtört sorú parancs, és a `--wait-for-state TERMINATED` rossz értéke. Egy próbát sem futtattunk rá előre.
- **A tartalék megkerüli a láncot.** Az OCI CLI-s törlés nem megy át a Decision–Approval–Execute folyamaton, nincs aláírt bizonyítéka, és a CIC könyve nem tud róla. A 12-28-i futásban az újralétrehozott, de be nem kötött Instance emiatt maradt a CIC-n kívül: a CIC nem tudta törölni, mert nem volt bekötve. A takarítást te végezted kézzel.
- **A két pont ellentmond egymásnak.** A vektoroknál azt mondom, hogy nem tudjuk, mi hiányzik, és mérni kell. A visszaállításnál azt, hogy a tartalék működik. Egyikre sincs mérésem arra az esetre, amikor valami be nem kötött marad.

**A tervben ezt kijavítom:**
- A 13. lépés (CIC-ből törlés) csak kötött erőforrásra mért. Be nem kötött erőforrásra nincs mért CIC-útvonal.
- A tartalék nem „kész", hanem **nem mért, tulajdonosi** lépés, mert az írási jog és a döntés a tiéd. Előre, szárazon (olvasással) kell ellenőrizni a parancsait.
- Hozzáveszem azt a megállási szabályt is, hogy ha egy létrehozás be nem kötött állapotban marad, a futás megáll, és a tartalék csak a te kifejezett szavadra indul.

Átírjam így a futtatási tervet (a visszaállítási rész és a megállási szabály), és commitoljam helyben?
~~~~~


### 2026-12-28 14:01 — Felhasználó

~~~~~
na jó akkor varázsolunk ez nem v0 ne haragudj ez egy valami amit senki nem lát át
~~~~~


### 2026-12-28 14:01 — Claude

~~~~~
Igazad van, és nem kell bocsánatot kérned. A terv túlnőtt a v0-n, és ezt én hagytam.

**Mi a v0, és mi lett belőle:**
- A v0 célja a valódi OCI-n mért életciklus volt, a dokumentált korlátokkal. Ez megvan: a VCN megfigyelése és adoptálása, a Subnet és az Instance létrehozása, a drift és a helyreállítás, a függőségvédelem, a törlés, mind mérve, a bizonyíték a tárban.
- A 13 lépéses „minden egy menetben" terv új építményt kér: vektorgyártó, vezérlő forgatókönyv, új pin, új IAM, új token. Közben a visszaállításról és a vektorokról is kiderült, hogy feltevésre épülnek. Ezt valóban senki nem látja át, én sem teljesen.
- A te szabályod is ezt mondta: új rendszerfunkciót csak akkor, ha az OCI-futás valódi blokkolót tár fel. A válaszkorlát ilyen volt, és megjavítottuk. A többi (egy menetben futás, offline ellenőrzés a Subnetre és az Instance-ra) nem blokkoló, hanem szépítés.

**Javaslatom:** nem építek semmit. A tervet megjelölöm „v0 utáni, nem indított, nem kötelező" állapottal, és hozzáírom a két pontosítást: a vektorgyártó feltevés, a visszaállítás tartaléka nem mért. A v0 lezárása a már mért eredmény marad, az Instance INCOMPLETE és a többi korlát változatlan.

Átírjam így a tervfájl fejlécét, és commitoljam helyben, építés nélkül?
~~~~~


### 2026-12-28 14:02 — Felhasználó

~~~~~
nem sokkalta kevesebb és mégis ..... első kör kérnék egy olyan repot mely tartalmazzni fogja a PoC verzióit
~~~~~


### 2026-12-28 14:02 — Claude

~~~~~
Első körben ezt javaslom, és még nem hoztam létre semmit.

**Már létezik két közeli dolog**, ezért előbb tisztázni kell, hogy kell-e új:
- a helyi `~/sync/git.partners/CentralInfraCore/cic-infra-poc`
- a GitHubon a publikus `cic-demonstrations`

**Az új repo első köre (minimális):**
- Csak helyi git repo, aláírt commitokkal. GitHub-repót nem hozok létre külön GO nélkül.
- Tartalom: egy `README.md` és egy `VERSIONS.md`, ami minden PoC-verzióhoz csak mutatókat tartalmaz, kódmásolatot nem.
- A verziókhoz tartozik a pinelt Relay commit, a séma- és policy-digest, az elfogadási dokumentum és az állapot (elfogadott, szintetikus vagy valódi OCI).
- Az induló verziók: a szintetikus baseline (`relation5`, `f04`, `f04o`, Relay `e4f384e`), az izolált PoC elfogadás (`ff37be1`) és a v0 valódi OCI futás (Relay `main` `4d49851`, 2026-12-28).

Két döntés kell tőled:

1. Új repót kérsz, vagy a meglévő `cic-demonstrations`-be vagy `cic-infra-poc`-ba kerüljön ez a verziólista?
2. Mi legyen az új repo neve, ha új?

Mit válasszak: új helyi repo `cic-poc-versions` néven, csak mutatókkal?
~~~~~


### 2026-12-28 14:02 — Felhasználó

~~~~~
mi van a cic-demonstrations-ban jelenleg?
~~~~~


### 2026-12-28 14:03 — Claude

~~~~~
A `cic-demonstrations` egy publikus repo, ami **reprodukálható technológia-demonstrációs baseline-okat** tartalmaz. A leírása szerint nem release-repo.

**Jelenleg:**
- **Tartalom:** `README.md`, `REPRODUCE.md`, `DIGESTS.md`, `SHA256SUMS`, `VALIDATION-STATUS.md`, `LICENSE.md`, `LICENSING.md` és a `baselines/` könyvtár.
- **Egyetlen baseline van:** `01 — 2026-11-30`, ami az authentikált WASM-végrehajtást és az Engine kiértékelő határát mutatja. Három repo van pinelve, mindhárom `baseline-01-2026-11-30` taggel:
  - CIC_Relay `2db0cbb2…`
  - cic-module-oracle-cloud `6f59c5ef…`
  - cic-primitive-engine `1501043e…`
- **Állapot:** befagyasztott. A fejlesztői reprodukció PASS, a külső reprodukció **függőben**.
- **Utolsó változás:** 2026-11-30, két commit (a baseline és egy licenc-pontosítás). A legutóbbi push 2026-12-05 volt.
- A README kimondja, hogy „nem hivatalos CIC-kiadás, nem produkciós elfogadás, és nem állítja, hogy létezik teljes infrastruktúra-kezelő PoC".

**Mi nincs benne:** a későbbi PoC-verziók (az izolált PoC elfogadás 12-10-én, a szintetikus baseline 12-22-én, a v0 valódi OCI futás 12-28-án). Mivel a repo struktúrája már baseline-sorozatra van építve, az új verziók `baselines/02-…`, `03-…` könyvtárként illenének bele, ugyanazzal a formátummal.

Tehát a kérdés, hogy a PoC-verziókat ide vegyük-e fel, vagy külön repo kell. Ez publikus repo, tehát amit ide teszünk, az látható lesz. A régi baseline README-je kifejezetten tagad egy teljes PoC-t, ami a későbbi, elfogadott PoC-val nem lenne egyértelmű.

Melyiket válasszam: a `cic-demonstrations` bővítése új baseline-okkal, vagy külön, új, helyi repo a PoC-verzióknak?
~~~~~


### 2026-12-28 14:04 — Felhasználó

~~~~~
legyen ez és úgy hogy brancheken szépen dokumetálva külön külön....
~~~~~


### 2026-12-28 14:04 — Claude

~~~~~
Rendben: a `cic-demonstrations` marad, és minden PoC-verzió külön ágra kerül, külön dokumentálva. Előbb megnézem, hogyan épül fel a meglévő baseline, hogy ugyanazt a formát kövessem.
~~~~~


### 2026-12-28 14:05 — Claude

~~~~~
Beállítottam a tartós helyi klónt. Most létrehozom a két ágat a külön dokumentációval, pusholás nélkül.
~~~~~


### 2026-12-28 14:05 — Claude

~~~~~
Elkészült az első kör a `cic-demonstrations` helyi klónjában. **Semmit nem pusholtam**, a repo publikus, ezért előbb nézd át.

**Hely:** `[MASKED:home-path]/sync/git.partners/CentralInfraCore/cic-demonstrations`

**Két új ág, mindegyiken külön dokumentum, aláírt helyi commit, a `main` érintetlen:**
- **`baseline/02-2026-12-22-synthetic-f04o`** (`bff1245`): `baselines/02-2026-12-22-synthetic-f04o/BASELINE-02.md` és `SHA256SUMS`.
  - Ez a szintetikus F-04 Oracle-integráció: Relay `e4f384ef…`, modul `88f8f105…`, 13 + 18 + 6 mérés.
  - A szintetikus szolgáltató korlátját kimondja.
- **`baseline/03-2026-12-28-real-oci-v0`** (`807e012`, `11db345`): `baselines/03-2026-12-28-real-oci-v0/BASELINE-03.md` és `SHA256SUMS`.
  - Ez a valódi OCI futás: mért lépések, a két feltárt blokkoló, és a nyílt korlátok.
  - A Instance INCOMPLETE, a Subnet és az Instance offline ellenőrzése hiányzik, és a második ciklus takarítása OCI CLI-vel történt.

A dokumentumok angolul vannak, OCID, e-mail, név és token nélkül (ellenőriztem).

**Nem került be a 2026-12-10-i izolált PoC elfogadás.** A pinelt Relay-commitja (`ff37be1`) nincs a publikus `main`-ben, és a 01-es baseline Relay-commitja (`2db0cbb`) sem, az csak a taggel érhető el. Publikus repóban nem hivatkozhatok olyan commitra, amit a közönség nem lát. Erre a te döntésed kell.

**Nincs még:** a `main` README-jében az index-tábla a 02 és 03 sorokkal, és a `VALIDATION-STATUS.md` frissítése. Ezek a `main`-t módosítanák, ezért külön kérem.

Pusholjam a két ágat (`baseline/02…` és `baseline/03…`) a `cic-demonstrations` távoli repóba, a `main` érintetlenül hagyásával?
~~~~~


### 2026-12-28 14:07 — Felhasználó

~~~~~
main-re tedd rá a repo kialakítását és hogy különböző branchenken levő különbőző demonstrációk érhetőek el de nem szabad felsorolni a brancheket ... mert ezt nem akarom frissíteni jelenleg max ha lezárom a repot
~~~~~


### 2026-12-28 14:07 — Felhasználó

~~~~~
[Request interrupted by user]
~~~~~


### 2026-12-28 14:07 — Felhasználó

~~~~~
és angolul
~~~~~


### 2026-12-28 14:07 — Claude

~~~~~
A `main`-en elkészült a repo szervezésének leírása angolul. Helyi aláírt commit: `b0f4dee`, push nélkül.

**Mi került a `main`-re:**
- **README, új szakasz „How this repository is organised":** a `main` a szabályokat, a licencet és a Baseline 01-et tartalmazza. Minden későbbi demonstráció a saját ágán él, és csak ott van dokumentálva.
- **Ágnevek:** a névminta `baseline/<NN>-<date>-<short-name>`. Az olvasó egy `git ls-remote --heads … 'baseline/*'` paranccsal listázhatja őket, a `main` **nem sorolja fel** az ágakat, így nem avul el.
- **Mit tartalmaz egy ág:** a saját `BASELINE-<NN>.md`-t (pinek, mérések, korlátok, státusz) és a `SHA256SUMS`-t, kódmásolat nélkül.
- **Garanciák:** minden ág önmagára hiteles, nem release és nem teljes PoC-állítás, és befagyasztás után csak javító commit mehet rá.
- **`VALIDATION-STATUS.md`:** egy mondat jelzi, hogy a későbbi baseline-ok státusza a saját águkon van, és ezt a fájlt nem frissítjük hozzájuk.

Ellenőriztem, hogy a `main` fájljaiban nem szerepel konkrét ágnév.

**A push állapota:** a `main` (`b0f4dee`) és a két baseline ág (`bff1245` a 02-hez, `807e012` és `11db345` a 03-hoz) helyi. A repo publikus, ezért pusholni a te szavadra fogok.

Pusholjam a `main`-t és a két baseline ágat (`baseline/02-2026-12-22-synthetic-f04o`, `baseline/03-2026-12-28-real-oci-v0`) a `cic-demonstrations` távoli repóba?
~~~~~


### 2026-12-28 14:08 — Felhasználó

~~~~~
mehet a push a main-ra vagy kérek rá egy PR-t
~~~~~


### 2026-12-28 14:09 — Claude

~~~~~
A `main`-t nem pusholtam közvetlenül, hanem PR-t nyitottam: https://github.com/CentralInfraCore/cic-demonstrations/pull/2 (`docs/repo-organisation` → `main`, a `main` nincs védve, ezért ez volt a megfontoltabb út). A merge a te döntésed.

**Pusholt ágak:**
- `docs/repo-organisation` (`b0f4dee`): a README és a `VALIDATION-STATUS.md` módosítása, ez a PR tartalma.
- `baseline/02-2026-12-22-synthetic-f04o` (`bff1245`)
- `baseline/03-2026-12-28-real-oci-v0` (`11db345`)

A két baseline ág új, nincs rajtuk PR, ahogy kérted: csak ágként élnek. A távoli `main` érintetlen (`269ef5f`). A helyi `main`-t az `origin/main`-re állítottam vissza, a commit az új ágon van, így a későbbi merge nem ütközik.

A PR leírása angol, AI-attribúció nélkül. Az ágak publikusan láthatók, a baseline-dokumentumok tartalmát előbb ellenőriztem (OCID, név, e-mail, token nincs bennük).

A 2026-12-10-i izolált PoC továbbra sincs felvéve, mert a pinelt commitja nem publikus. Ha később döntesz róla, a minta ugyanez, új ággal.
~~~~~


### 2026-12-28 14:09 — Felhasználó

~~~~~
mehet a push a main-ra vagy kérek rá egy PR-t
~~~~~


### 2026-12-28 14:09 — Claude

~~~~~
A PR már megnyílt: https://github.com/CentralInfraCore/cic-demonstrations/pull/2. Állapota `OPEN` és `CLEAN`, a csúcsa `b0f4dee`. A távoli `main` még a régi, `269ef5f`, mert közvetlenül nem pusholtam rá.

A két lehetőség közül a PR-t választottam, mert a repo publikus. A két baseline ág (`baseline/02-…`, `baseline/03-…`) is fent van.

Ha mégis közvetlen pusht szeretnél a `main`-re, szólj. Egyébként a PR-t te mergeled, vagy szólj, és megteszem.
~~~~~


### 2026-12-28 14:09 — Felhasználó

~~~~~
mergeld a 2-est
~~~~~


### 2026-12-28 14:09 — Claude

~~~~~
A PR #2 mergelve a `cic-demonstrations` `main`-be: merge commit `1ccf914c4b221cdfc86d3438fce197f4f1beaf54`, a `b0f4dee` csúcshoz kötve.

A repóban nincs CI-workflow, ezért post-merge CI-t nem ellenőriztem. A helyi klónt még nem húztam le. A `docs/repo-organisation` ág a távolin megmaradt, a törlése a tiéd.
~~~~~


### 2026-12-28 14:10 — Felhasználó

~~~~~
töröld a docs/repo-organisation ágat
~~~~~


### 2026-12-28 14:10 — Claude

~~~~~
A `docs/repo-organisation` ágat töröltem, a távolit és a helyit is. Törlés előtt ellenőriztem, hogy teljesen bent van az `origin/main`-ben.

A helyi `main` most egyezik a távolival (`1ccf914`). A távolin megmaradt: `main`, `baseline/02-2026-12-22-synthetic-f04o`, `baseline/03-2026-12-28-real-oci-v0`, és a korábbról meglévő `docs/current-measured-state`. Ez utóbbihoz nem nyúltam.
~~~~~


### 2026-12-28 14:12 — Felhasználó

~~~~~
kérem a két PR-t baseline/02-2026-12-22-synthetic-f04o baseline/03-2026-12-28-real-oci-v0 is nézzük meg elméletileg miegynik egy-egy külön könyvtár ugye?
~~~~~


### 2026-12-28 14:12 — Claude

~~~~~
A két PR megnyílt, mindkettő **draft**, a `main`-re mutat, és ütközésmentes (`CLEAN`):
- **PR #3:** https://github.com/CentralInfraCore/cic-demonstrations/pull/3 (Baseline 02, szintetikus f04o). Két fájl: `BASELINE-02.md` és `SHA256SUMS`.
- **PR #4:** https://github.com/CentralInfraCore/cic-demonstrations/pull/4 (Baseline 03, valódi OCI v0). Két fájl: `BASELINE-03.md` és `SHA256SUMS`.

**A kérdésedre: igen, mindegyik külön könyvtár.**
- A 02 csak a `baselines/02-2026-12-22-synthetic-f04o/` alá ír.
- A 03 csak a `baselines/03-2026-12-28-real-oci-v0/` alá ír.
- A Baseline 01 (`baselines/01-2026-11-30/`) és a közös fájlok egyikben sem változnak. A két PR egymással sem ütközik.

**Egy ellentmondásra figyelj:** az imént mergelt README azt mondja, hogy a későbbi demonstrációk a saját águkon élnek, a `main`-en nincsenek. Ha ezt a két PR-t mergeled, a két könyvtár a `main`-re is felkerül, vagyis a `main` ismét tartalmazna későbbi baseline-t, és a „nincs felsorolva a `main`-en" elv megszűnne. Ezért tettem őket draftnak: áttekintésre jók, de a merge ellentmond a most rögzített szervezésnek.

Ha a „branchen élnek" a célod, a PR-okat nem kell mergelni, az ágak enélkül is elérhetők. Ha mégis a `main`-en akarod őket, akkor a README szövegét kell hozzáigazítani.
~~~~~


### 2026-12-28 14:13 — Felhasználó

~~~~~
mergeld a 2 PR-t de ne töröld a brancheket (azon történik innentől a fejlesztés ugymond devel ága)
~~~~~


### 2026-12-28 14:13 — Claude

~~~~~
Mindkét PR mergelve a `cic-demonstrations` `main`-be, az ágakat nem töröltem.

- **PR #3** (Baseline 02): merge commit `5c22e6f`.
- **PR #4** (Baseline 03): merge commit `bc9e9eb`. Mindkettő a saját csúcshoz kötve (`--match-head-commit`), előbb ready-re állítottam őket.
- A `main` fájlfájában ott van a `baselines/02-2026-12-22-synthetic-f04o/` és a `baselines/03-2026-12-28-real-oci-v0/`, mindkettő `BASELINE-0N.md`-vel és `SHA256SUMS`-szal.
- Az ágak megmaradtak: `baseline/02-2026-12-22-synthetic-f04o` és `baseline/03-2026-12-28-real-oci-v0` (plusz a korábbi `docs/current-measured-state`, amihez nem nyúltam).
- A repóban nincs CI-workflow, post-merge CI-t nem ellenőriztem. A helyi klónt még nem húztam le.

**Egy következmény, amit érdemes kezelni:** a most mergelt README még azt mondja, hogy a `main` csak a szabályokat és a Baseline 01-et tartalmazza, és a későbbi demonstrációk csak az ágakon vannak. Ez már nem egészen igaz, mert a `main`-en is megvan a 02 és a 03 könyvtár. A szöveg így félrevezető lehet, mert az ágak a fejlesztési vonalak (a „devel" ágak), a `main` pedig a lezárt pillanatképeket mutatja.

Átírjam a README „How this repository is organised" szakaszát úgy, hogy ezt pontosan mondja ki (`main` = befagyasztott pillanatképek, az ágak = a további fejlesztés vonalai), a branch-lista továbbra sem szerepelne?
~~~~~


### 2026-12-28 14:14 — Felhasználó

~~~~~
main ág alapvetően gyűjtő lesz ami könyvtárszerkezettel a működő demonstrációkat tartalmazza a branchek meg folynak a fejlesztések és izolált történetet
~~~~~


### 2026-12-28 14:15 — Claude

~~~~~
A README-javítás PR-ban van: https://github.com/CentralInfraCore/cic-demonstrations/pull/5 (`docs/main-collects-branches-develop` → `main`). Csak a README és a `VALIDATION-STATUS.md` változik, 7 sor hozzáadva, 8 törölve. A merge a te szavadra vár.

**Az új szöveg:**
- **`main` a gyűjtő:** minden demonstráció külön `baselines/<NN>-<date>-<short-name>/` könyvtárként szerepel, abban az állapotban, ahogy rögzítették. A saját `BASELINE-<NN>.md` mondja ki a pineket, a mérést, a korlátokat és a státuszt. A `main` csak rögzítéskor kap új könyvtárat, nem fejlesztési vonal.
- **Az ágak a fejlesztési vonalak:** a további munka a `baseline/<NN>-…` ágakon folyik, saját, izolált történettel, és előresodródhatnak a `main` mögül. A `main` nem követi őket commitonként.
- **Az ágak továbbra sincsenek felsorolva** (ellenőriztem: konkrét ágnév nincs a README-ben), csak a `git ls-remote` parancs szerepel a listázásukhoz.
- **Garanciák:** egy könyvtár nem tartalmaz forráskódot, mindegyik önmagára hiteles, és semmi nem release vagy teljes PoC-állítás. A `main`-en rögzített könyvtárat nem írom át, javítás csak új commit lehet.

Egy szándékos eltérés a te megfogalmazásodtól: nem „működő" demonstrációkat írtam, hanem „rögzített" állapotot, mert a 03 maga is leírja, hogy az Instance INCOMPLETE és két blokkolót tárt fel. A „működő" szó túlállítás lenne.
~~~~~


### 2026-12-28 14:16 — Felhasználó

~~~~~
akkor az eddigi demonstrációk benne vannak?
~~~~~


### 2026-12-28 14:16 — Claude

~~~~~
Részben. A `main`-en jelenleg három demonstráció van, a többi nincs.

**Benne van (a `main` fájlfájában ellenőrizve):**
- **01 — 2026-11-30:** az authentikált végrehajtás és az Engine kiértékelő határa (a repo eredeti baseline-ja).
- **02 — 2026-12-22:** a szintetikus F-04 Oracle-integráció (`f04o`).
- **03 — 2026-12-28:** a v0 valódi OCI futás.

**Nincs benne, amiről tudok:**
- **A 2026-12-10-i izolált PoC elfogadás.** A pinelt Relay-commitja (`ff37be1`) nincs a publikus `main`-ben, ezért nem hivatkozhatom rá. Erre a döntésed kell.
- **A szintetikus baseline-sorozat korábbi tagjai** (`relation4`, `relation5`, `pinned4`, `f04`). Ezek helyi baseline-dokumentumként léteznek a v0 mappában, de nem rögzítettem őket. A 02 az `f04o`-t rögzíti, ami ezekre épül és a regressziót is méri.
- **A 2026-12-05-i `poc-baseline`** (a cic-factory-ban `poc-baseline-2026-12-05` tag néven szerepel). Nem néztem meg, hogy ez külön demonstráció-e vagy a 01-gyel átfed.

Ez nem teljes leltár: csak azt tudom, amit a munkám során láttam. Ha pontos listát akarsz, végigmegyek a cic-factory baseline-jain és címkéin, és megnézem, melyik publikusan hivatkozható.

A PR #5 (a README szervezési szakasza) még nincs mergelve, a te szavadra vár.

Végigmenjek a baseline-okon és címkéken, és adjak egy leltárt arról, melyik kerülhet fel publikusan?
~~~~~


### 2026-12-28 14:17 — Felhasználó

~~~~~
máe mergeltem .... szóval csiáld meg a leltárt
~~~~~


### 2026-12-28 14:18 — Claude

~~~~~
Megvan a leltár, csak olvasással. A GitHub-oldali elérhetőséget commitonként ellenőriztem (`gh api`).

| Demonstráció | Dátum | Pinelt commitok | Publikusan elérhető? | Állapot a `cic-demonstrations`-ban |
|---|---|---|---|---|
| **01** | 2026-11-30 | Relay `2db0cbb`, modul `6f59c5e`, Engine `1501043` | igen, `baseline-01-2026-11-30` taggel | **benne van** |
| **pinned4** | 2026-12-21 | Relay `92006be`, modul `35a3d3d`, registry `194c9cd` | igen, mindhárom a GitHubon | nincs benne |
| **relation4** | 2026-12-21 | Relay `b64b6a2`, modul `e508c9e`, registry `a30faf6` | igen | nincs benne |
| **relation5** | 2026-12-21 | Relay `949818f`, modul `5644888`, registry `a30faf6` | igen | nincs benne |
| **f04** | 2026-12-22 | Relay `78ed788` | igen | nincs benne (a 02 az utódja, `f04o`) |
| **f04o** | 2026-12-22 | Relay `e4f384e`, modul `88f8f10` | igen | **benne van (02)** |
| **v0 valódi OCI** | 2026-12-28 | Relay `4d49851` | igen | **benne van (03)** |
| **Izolált PoC elfogadás** | 2026-12-10 | Relay `ff37be1` | **nem**: a commit nincs a GitHubon | nincs benne, nem is vehető fel így |

**Mit jelent ez:**
- **Felvehető, ha akarod:** `pinned4`, `relation4`, `relation5` és `f04`. A commitjaik mind a GitHubon vannak. A Relay-commitok a `main` ősei, a modul-commitok az Oracle-repóban a `main` előtt járnak (ágon vannak, nem a `main`-ben). A registry-commitok a `main` ősei.
- **Nem vehető fel:** az izolált PoC (`ff37be1`). Publikus repóban nem hivatkozhatok olyan commitra, amit a közönség nem lát. Ennek két útja van: vagy a commit publikussá válik (a Relay publikálási döntésedhez kötött), vagy a baseline hivatkozás nélkül, csak a mérésekkel kerül le, ami viszont nem reprodukálható.
- **Nem néztem:** a `poc-baseline-2026-12-05` címke és a `poc-origin` a cic-factoryban nem egyértelműen demonstráció. A `poc-origin` a cic-factory munkakönyvtárában nem is oldódott fel, ezért nem tudom besorolni.

**A két ellentmondás, amire figyelni kell:**
- Az a négy (`pinned4`, `relation4`, `relation5`, `f04`) történeti, szintetikus baseline. A 02 (`f04o`) ezeket tartalmazza regresszióként, ezért önálló felvételük a repóban főleg a nyomonkövethetőséget szolgálná, új információt nem adna.
- A `pinned4` és a `relation*` doksik magyar nyelvűek, és hivatkoznak helyi privát ágakra (`private/v0-integration`). Publikus verzió csak átírva, a privát ágnevek nélkül lenne helyes.

Felvegyem a négy történeti baseline-t (`pinned4`, `relation4`, `relation5`, `f04`) külön ágakra és könyvtárakba a 02/03 mintájára, angolul, a privát ágnevek nélkül?
~~~~~


### 2026-12-28 14:19 — Felhasználó

~~~~~
igen, vedd fel a négy történeti baseline-t lényeg hogy reprodukálható legyen MINDEGYIK minden lépés benne legyen git clone-tól kezdve a futtatandó parancsokig elvárt eredményen át minden
~~~~~


### 2026-12-28 14:20 — Claude

~~~~~
Vállalom, de előbb a felmérés eredménye, mert ezt „csak felvenni" nem lehet, és nem akarom, hogy olyat állítsak, ami nem reprodukálható.

**Amit a négy baseline futtatásához a mostani állapotban használunk, és nincs repóban:**
- **A futtató eszköz:** a `v0-2026-12-18/demo/` (env-scriptek, mérés-scriptek, a szolgáltató-szimulátor, a világ-fájlok, a forgatókönyvek). Ez csak a gépeden van, nem repo.
- **Gépfüggő útvonalak:** a PINS fájlok és 9 script a `[MASKED:home-path]/...` és a `_wt/...` worktree-kre hivatkozik, és elutasítja a nem pontosan a pinre állított fát.
- **Az Engine kiértékelő bináris:** `ENGINE_BIN` egy helyi `poc-m3-2026-12-17/tools/cic-primitive-eval`, a digestje ismert, de a build-receptjét még nem azonosítottam.
- **A WASM modul:** helyi build (`artifacts/oracle-module-*.wasm`), amelyik nem bit-reprodukálható, és nem az Oracle repó aláírt modulja. A „valódi" modul nincs lecserélve.
- **Futásonkénti kulcsok:** a Vault dev módban, memóriában fut, ezért a hash-ek nem azonosak futásról futásra. Csak a verdiktek és az elfogadási eredmények reprodukálhatók, a bájtok nem.
- **Pinned4 külön gond:** az Instance-séma a registry **munkapéldánya**, nem commit. Ezt tiszta klónból nem lehet pontosan újraépíteni.

**Ami rendben van:** a pinelt Relay-, registry- és modul-commitok mind a GitHubon vannak, a baseline-ok mérési eredményei és elvárt kimenetei dokumentáltak.

**A javaslatom a „minden lépés benne van" követelményre:**
1. Egy **közös, paraméterezett futtató csomag** (útvonalfüggetlen, `git clone`-tól kezdve), a harness-scriptekkel, a szimulátorral és a világ-fájlokkal, egyszer a `main`-en.
2. **Baseline-onként** egy könyvtár a saját ágon: pinek, pontos parancsok sorrendben, elvárt kimenet (verdiktek, számok, hash-ek ott, ahol determinisztikusak), és mi nem reprodukálható.
3. Mindegyiket **tényleg lefuttatom tiszta klónból**. Ahol ez nem megy (a `pinned4` a munkapélda miatt valószínűleg nem), azt pontosan leírom, miért, és nem jelölöm reprodukálhatónak.
4. Sorrend: `f04`, `relation5`, `relation4`, `pinned4`.

Ez több órás munka (egy futás ~tízezer fájlt termel), és a harness-scriptek publikussá válnának. Közben nem fejlesztek új funkciót, csak becsomagolok és igazolok.

A közös harness-scriptek (futtató eszköz, szimulátor, világ-fájlok) kerüljenek publikusan a `cic-demonstrations` `main`-jére a fenti terv szerint?
~~~~~


### 2026-12-28 14:20 — Felhasználó

~~~~~
igen, mehet csináld
~~~~~


### 2026-12-28 14:21 — Claude

~~~~~
Felmérem, hogyan indult a 13 mérés és hogyan épült a WASM és a motor; ezután építem a hordozható csomagot.
~~~~~


### 2026-12-28 14:22 — Claude

~~~~~
Az Engine-binárist próbálom bitre azonosan újraépíteni; a Baseline 01 saját építési receptjét használom.
~~~~~


### 2026-12-28 14:37 — Claude

~~~~~
Az f04 tiszta-klónos reprodukciója közel a végéhez, eddig minden lépés EQUAL. Megvárom a végét.
~~~~~


### 2026-12-28 14:43 — Claude

~~~~~
Itt tartok:

**Kész:**
- Az `f04` tiszta-klónos reprodukciója lefutott. A 13 lépés mind exit 0 és a rögzített naplóval azonos (EQUAL).
- Az Engine-bináris a pinelt commitból bitre azonosan újraépül (`16089aba…`).
- A Relay-bináris a tiszta klónból a rögzített sha256-ot adja.
- Egy hibát találtam és javítottam: a rögzített naplók végén egy `FINALDONE` sor volt a régi futtatómból. Ezt kivettem.
- A naplóösszevetést szigorítottam: a számokat már nem maszkolom, így a PASS-számlálók is összehasonlítódnak. Az f04 futás ezzel is minden lépésben EQUAL.

**Most fut (háttérben, egymás után):**
- A `relation5` már a 4. lépésnél jár, utána jön a `relation4`, majd a `pinned4`. Egy baseline kb. 15 perc.
- A harness a `cic-demonstrations` klónjában a `harness/portable-runner` ágon van (helyi, push nélkül).

**Még hátra van:**
- A `pinned4`-hez nincs rögzített lépés-napló, csak a dokumentum táblázata. Ahhoz az elvárt eredményeket a doksiból kell leírnom.
- A négy baseline-dokumentum (angolul) és az ágak.
- Az f04 végső, teljes újrafuttatása a lefagyasztott harness-szel.
- A PR a harnessre.

Folytatom, amint a `relation5` lefut.
~~~~~


### 2026-12-28 15:01 — Claude

~~~~~
A `relation5` tiszta-klónos reprodukciója PASS (13/13 lépés EQUAL, a Relay-bináris sha256 egyezik a rögzítettel). A `relation4` fut, utána a `pinned4`. Várom.
~~~~~


### 2026-12-28 15:06 — Claude

~~~~~
Itt tartok:

- **Lefutott, PASS:** `f04` (13/13 lépés EQUAL), `relation5` (13/13) és `relation4` (13/13). Mindhárom tiszta klónból, a pinelt commitokból, a Docker-képekkel. Az Engine-bináris bitre azonosan épül újra, és a Relay-bináris sha256-ja egyezik a rögzítettel.
- **Most fut:** a `pinned4`. Ehhez nincs rögzített lépés-napló, csak a dokumentum táblázata, ezért az elvárt eredményeket abból kell megírnom.
- **Utána:**
  - A négy baseline angol dokumentuma és ága.
  - A végső, lefagyasztott harness teljes újrafuttatása.
  - A PR a harnessre.

Mikor a `pinned4` lefutott, jelentem.
~~~~~


### 2026-12-28 15:06 — Felhasználó

~~~~~
hol tartasz a pinned4-gyel
~~~~~


### 2026-12-28 15:06 — Claude

~~~~~
A `pinned4` a 7. lépésnél, a mérésekben tart:

- **Kész:** a pinelt forrásokat klónozta, az Engine bitre azonosan épült újra, és a Relay-bináris sha256-ja egyezik a rögzítettel (`08a3b7ee…`). A release megíródott.
- **Fut:** a 12 mérés. Kb. 15 perc, 15:06 UTC-kor indult.
- **Ami még hiányzik hozzá:** a `pinned4`-hez nincs rögzített lépés-napló, ezért a naplóösszevetés nincs rá (`NO-RECORDED-LOG`). Az ellenőrzés most csak annyit tud, hogy minden lépés exit 0-val lefut. Utána a kimenetet a baseline-dokumentum táblázatához (9/9 lánc ACCEPTED, `kind-negative` 17/17, lifecycle 14/14, adoption-lifecycle 11/11 és a többi) hasonlítom, és abból írom meg az elvárt naplókat. Az ilyen elvárt napló a saját futásomból származik, ezért a dokumentumban ki is mondom, hogy ez nem független rögzítés, hanem a dokumentum állításaihoz mért ellenőrzés.

Szólok, ha lefutott.
~~~~~


### 2026-12-28 15:23 — Claude

~~~~~
Itt tartok:

- **Reprodukálva, PASS (tiszta klónból, 13/13 vagy 12/12 lépés EQUAL):** `f04`, `relation5`, `relation4`. A `pinned4` első futása is lefutott (12/12 exit 0).
- **Most fut:** a `pinned4` második futása, ami azt igazolja, hogy az első futásból rögzített naplók stabilak. 4/12 lépésnél jár, kb. 8 perc van hátra.
- **Elkészült, még nem commitolt:**
  - A harness (`harness/`: futtató, összevető, a négy baseline pinje, a WASM-artefaktok, a rögzített naplók) és a README.
  - A LICENSING.md kiegészítése.
  - A négy baseline angol dokumentuma (04–07) generálva, a mért eredményekkel.

**Következő lépések:** a második `pinned4` futás eredménye, a harness commitja és PR-ja `main`-re, utána a négy baseline-ág a dokumentumokkal.
~~~~~


### 2026-12-28 15:33 — Claude

~~~~~
Mind a négy történeti baseline fent van a `cic-demonstrations`-ban, külön ágon, külön dokumentummal, és mind reprodukálható tiszta klónból egy paranccsal. A harness PR-ban vár a mergere.

**Mérve (tiszta klónból, a pinelt commitokkal, 2026-12-28):**

| Baseline | Ág | Eredmény |
|---|---|---|
| pinned4 | `baseline/04-2026-12-21-synthetic-pinned4` | `REPRODUCTION: PASS`, 12/12 lépés, két futás egyezik |
| relation4 | `baseline/05-2026-12-21-synthetic-relation4` | PASS, 13/13 lépés EQUAL |
| relation5 | `baseline/06-2026-12-21-synthetic-relation5` | PASS, 13/13 EQUAL |
| f04 | `baseline/07-2026-12-22-synthetic-f04` | 13/13 EQUAL |

- **Az Engine-bináris** a pinelt commitból bitre azonosan épül újra, és a Relay-bináris sha256-ja mindegyiknél egyezik a rögzítettel.
- **A parancs:** `git clone …cic-demonstrations && cd cic-demonstrations/harness && ./reproduce.sh <név>`, kb. 15 perc, kulcs és token nélkül.
- **A harness** PR #6: https://github.com/CentralInfraCore/cic-demonstrations/pull/6 (a `main` még a régi).
- **Mit tartalmaz egy dokumentum:** a pineket, a `git clone`-tól kezdő parancsot, az elvárt végső sort, minden lépés elvárt eredményét, az "egyenlő" jelentését és a korlátokat.

**Amit nem lehet reprodukálni, és ki is mondom a dokumentumokban:**
- **A WASM modul:** helyi TinyGo build, nem bitre reprodukálható. A rögzített artefaktot hash-sel szállítjuk, és nem az aláírt `module.wasm`. A builder-image nem publikus.
- **A `pinned4`:** nincs eredeti lépés-naplója. A rögzített naplók az első tiszta futásból vannak, ellenőrizve a doksi állításaival, a második futás ezekkel egyezik. Ez stabilitás, nem független rögzítés.
- **Külső reprodukció** nincs, és `python:3.11` csak címkével van rögzítve.

Két hibát találtam menet közben, és javítottam: a rögzített naplókban egy régi futtató `FINALDONE` sora volt, és az összevető a számokat maszkolta, ezért a PASS-számlálók nem hasonlítódtak össze. Most a számok is összehasonlítódnak, és ezzel is mind EQUAL.

A négy baseline-ágra nem nyitottam PR-t, ahogy a korábbi szervezés szerint ezek fejlesztési vonalak. Mergeljem a harness PR #6-ot, és nyissak PR-t a négy baseline-ra is, hogy a `main`-en is megjelenjenek?
~~~~~


### 2026-12-28 15:35 — Felhasználó

~~~~~
mergeld a PR-t és nyisd meg a négy baseline PR-jait
~~~~~


### 2026-12-28 15:36 — Claude

~~~~~
A PR #6 (a harness) mergelve a `cic-demonstrations` `main`-be: merge commit `a67a673`, a `2abd5b7` csúcshoz kötve. A repóban nincs CI-workflow, ezért post-merge CI-t nem ellenőriztem.

A négy baseline PR megnyílt a `main`-re. Mind ütközésmentes (`CLEAN`), és csak a saját két fájlját viszi (`BASELINE-NN.md`, `SHA256SUMS`), mivel a harness már a `main`-en van:
- **#7** Baseline 04, `pinned4`: https://github.com/CentralInfraCore/cic-demonstrations/pull/7
- **#8** Baseline 05, `relation4`: https://github.com/CentralInfraCore/cic-demonstrations/pull/8
- **#9** Baseline 06, `relation5`: https://github.com/CentralInfraCore/cic-demonstrations/pull/9
- **#10** Baseline 07, `f04`: https://github.com/CentralInfraCore/cic-demonstrations/pull/10

A PR-okat nem mergeltem, mert csak a nyitásukat kérted. Az ágak megmaradnak a fejlesztési vonalaknak. Szólj, ha mergeljem őket is.
~~~~~


### 2026-12-28 15:36 — Felhasználó

~~~~~
mergeld a négy baseline PR-t
~~~~~


### 2026-12-28 15:36 — Claude

~~~~~
Mind a négy baseline PR mergelve a `cic-demonstrations` `main`-be, az ágakat nem töröltem. Mindegyik a saját csúcsához kötve ment be:

- **#7** (Baseline 04, `pinned4`): `ead2615`
- **#8** (Baseline 05, `relation4`): `4ee71b3`
- **#9** (Baseline 06, `relation5`): `616c8c0`
- **#10** (Baseline 07, `f04`): `4230dd3`

**A `main`-en most hét demonstráció-könyvtár van:** 01, 02 (`f04o`), 03 (valódi OCI), 04 (`pinned4`), 05 (`relation4`), 06 (`relation5`) és 07 (`f04`). Mellettük ott a `harness/`. Mind a hat `baseline/…` ág (02–07) megmaradt a fejlesztési vonalaknak.

A repóban nincs CI-workflow, ezért post-merge CI-t nem ellenőriztem.

Nem került fel továbbra sem a 2026-12-10-i izolált PoC elfogadás, mert a pinelt Relay-commitja nincs a GitHubon. Erre a te döntésed kell.
~~~~~


### 2026-12-28 15:41 — Felhasználó

~~~~~
találtam egy hibát Ami hiányzik: "az első két perc
A jelenlegi README még mindig a november 30-i baseline-t helyezi középpontba. Egy új látogató könnyen úgy távozhat, hogy észre sem veszi a december 28-i valódi OCI-demonstrációt." ez egy review mivel mindent visszavezettünk a main-be ezért a main readme-je elavult
~~~~~


### 2026-12-28 15:42 — Claude

~~~~~
A review megállapítása jogos volt: a `main` README-je még a 2026-11-30-i baseline-t tette a középpontba. A javítás PR-ban vár: https://github.com/CentralInfraCore/cic-demonstrations/pull/11 (`docs/readme-start-here` → `main`, csak a `README.md`). A merge a te szavadra vár.

**Mi változik az első két percben:**
- **A tetején a legfrissebb demonstráció áll:** a 2026-12-28-i valódi OCI futás (Baseline 03). A korlátai rögtön mellette vannak: nem futtatható újra a tulajdonos tenancyje nélkül, két valódi blokkolót talált, az Instance verdikt INCOMPLETE.
- **Egy parancs a futtathatókhoz:** `git clone` → `cd harness` → `./reproduce.sh relation5` (vagy `pinned4`, `relation4`, `f04`). Kb. 15 perc, kulcs és token nélkül.
- **Egy tábla mind a hét demonstrációról a `main`-en:** dátum, mit mutat, szintetikus vagy valódi szolgáltató, reprodukálható-e és hogyan, és az állapot.
- **A Baseline 01 részletei lejjebb kerültek,** tartalmilag változatlanul.

**A táblában nyíltan szerepel, ami nem reprodukálható:**
- A 03 nem futtatható újra (a tulajdonos tenancyje, identitása és Vaultja kell hozzá).
- A 02 (`f04o`) nincs egy-parancsos reprodukcióra csomagolva, csak a pinek és a mérések dokumentáltak.
- Senki nem reprodukálta a baseline-okat a fejlesztőkön kívül.
- A számozás a rögzítés sorrendje, nem a kronológia (a 04–07 később került be, mint a 02 és 03).

**Egy javítás a saját szövegemen:** az első változatban a 03-ról azt írtam, hogy a törlés után az újralétrehozás a CIC-n át megtörtént. Ez túlállítás volt: az újralétrehozott Subnet kötve lett, de a második VM nem, és a végső takarítást te végezted a CIC-n kívül. A README ezt most pontosan mondja.

Az ágak továbbra sincsenek felsorolva a `main`-en. Viszont a tábla a `main` könyvtárait listázza, ezért új baseline `main`-re kerülésekor ezt a táblát is frissíteni kell. Az ágak fejlődése nem igényli.
~~~~~


### 2026-12-28 15:42 — Felhasználó

~~~~~
mergeld a 11-et
~~~~~


### 2026-12-28 15:42 — Claude

~~~~~
A PR #11 mergelve a `cic-demonstrations` `main`-be: merge commit `afade8e`, a csúcshoz kötve. A GitHubon megjelenő README már a „Start here" szakasszal nyit, és a legfrissebb demonstrációként a 2026-12-28-i valódi OCI futást mutatja.

A repóban nincs CI-workflow, ezért post-merge CI-t nem ellenőriztem. A `docs/readme-start-here` ág a távolin megmaradt, a törlése a tiéd.
~~~~~


### 2026-12-28 15:44 — Felhasználó

~~~~~
nincs a reponak megfelelő labeljei
~~~~~


### 2026-12-28 15:45 — Claude

~~~~~
Ismert `gh pr edit` hiba (Projects classic); a REST API-n át megy.
~~~~~


### 2026-12-28 15:45 — Claude

~~~~~
A repóhoz felvettem a hiányzó címkéket, és a már meglévő PR-okra is rátettem őket. Eddig csak a GitHub alapértelmezett kilenc címkéje volt meg (`bug`, `question`, `wontfix` stb.), amelyek erre a repóra nem illenek.

**Új címkék:**
- `baseline`: egy rögzített demonstráció (egy `baselines/…` könyvtár).
- `synthetic`: szolgáltató-szimulátorral mérve, nem valódi felhővel.
- `real-oci`: valódi Oracle Cloud Infrastructure fiókon mérve.
- `harness`: a reprodukciós futtató (`harness/`).
- `reproducibility`: hogy harmadik fél újra tudja-e futtatni, és hogyan.
- `limits`: kimondott korlátok, hiányok, ami nem reprodukálható.
- `needs-external-reproduction`: a fejlesztőkön kívül még senki nem reprodukálta.

**A PR-ok címkézése:**
- **#3, #7, #8, #9, #10** (Baseline 02, 04–07): `baseline`, `synthetic`, `needs-external-reproduction`.
- **#4** (Baseline 03, valódi OCI): `baseline`, `real-oci`, `limits`, `needs-external-reproduction`.
- **#6** (harness): `harness`, `reproducibility`.
- **#1, #2, #5, #11** (README és szervezés): `documentation`.

A `gh pr edit` a Projects classic hiba miatt elhasalt, ezért a REST API-n át tettem fel a címkéket. Az alapértelmezett kilenc címkét nem töröltem.

Két dolgot nem csináltam, mert nem kérted: a repó GitHub-témáit (topics) sincs beállítva (jelenleg üres), és a baseline-ágakra nincs külön jelölés. A témák hasznosak lennének a kereshetőséghez.

Beállítsam a repó témáit (például `reproducibility`, `proof-of-concept`, `oracle-cloud`, `wasm`, `infrastructure`)?
~~~~~


### 2026-12-28 15:53 — Felhasználó

~~~~~
hol tartunk?
~~~~~


### 2026-12-28 15:53 — Claude

~~~~~
Összefoglaló, csak a változás és a nyitott pontok.

**Lezárva:**
- **Valódi OCI futás (v0):** lefutott és takarítva van. Az író token vissza van vonva, a Vault és a tár zárva, az IAM visszaállítva.
- **Hostsign válaszkorlát:** a Relay PR #345 mergelve, a post-merge CI zöld, az ág törölve. A 65536 bájtos korlát **valódi futáson még nem mért**.
- **`cic-demonstrations` `main`:**
  - 7 demonstráció-könyvtár van rajta: 01, 02 (`f04o`), 03 (valódi OCI), 04–07 (`pinned4`, `relation4`, `relation5`, `f04`).
  - Rajta van a `harness/` és az új, „Start here" README (PR #11).
  - Fent vannak a repó címkéi is.
- **Reprodukálhatóság:** a 04–07 tiszta klónból egy paranccsal reprodukálható, kb. 15 perc. Mért, mind PASS.

**Nyitott, rám vár vagy rólad szól:**
- **cic-factory:** két helyi commit nincs pusholva (`22b7e8f` a pinek, `6e31b1f` a teljes futtatási terv). A tervfájl fejléce még nem jelzi, hogy v0 utáni és nem indított, mert erre még nem válaszoltál.
- **Repó-témák (topics):** a `cic-demonstrations` témái üresek. Az előző üzenetemben kérdeztem, beállítsam-e.
- **Munkanapló:** a theads-napló a 12-28 11:24 UTC-ig tart, a mai demonstrációs és harness-munka még nincs benne. A memóriát sem frissítettem.
- **Ágak:** a `cic-demonstrations`-on megmaradt a `docs/readme-start-here`, a `docs/main-collects-branches-develop` és a `harness/portable-runner` (törlésük a te döntésed), a registry release-ágak és a hat `baseline/…` ág (ez utóbbiak szándékosan).

**Nem megoldott:**
- A 2026-12-10-i izolált PoC nincs a demonstrációk között, mert a Relay-commitja (`ff37be1`) nincs a GitHubon.
- A 02 nincs egy-parancsos reprodukcióra csomagolva, a 03 nem reprodukálható a tulajdonos tenancyje nélkül.
- Senki nem reprodukálta a baseline-okat a fejlesztőkön kívül.

**Határidő:** a primitives v0.2.1 `Current` módú ellenőrzése és az időbizonyíték-lánc 2026-12-31 13:22 UTC-kor lejár, ma 12-28 van.

Mivel folytassam: a theads-napló és a memória frissítése, vagy a terv fejlécének átírása és a két cic-factory commit pusholása?
~~~~~


### 2026-12-28 15:53 — Felhasználó

~~~~~
munkanaplót csináld meg
~~~~~
