# CIC Relay — független `gitleaks` futtatás a teljes history-n

Dátum: 2026-11-08. Státusz: **mérés, nem döntés.** Nem módosított repót, nem commitolt, nem pusholt.
Ez pótolja az első auditválasz „teljes Git-history titokellenőrzés" hiányát; a saját regexes futásom eredményét (`relay-public-audit-response-2026-11-08.md`, 2. szakasz) **felülírja a hatókör tekintetében** (lásd 2.).

## 1. Módszer

- **Eszköz:** `gitleaks v8.30.0` (docker image `zricethezav/gitleaks:v8.30.0`), a gitleaks alapértelmezett szabálykészletével.
- **Parancs:** `gitleaks git /repo --log-opts="--all" --redact --no-banner --report-format json`; a repó csak olvasható mountként, `--redact`: a titkok értékét sem a jelentés, sem én nem láttam.
- **Hatókör:** `CentralInfraCore/CIC_Relay` teljes klón, `main@1619a48`, **minden ref**: ágak, tagek **és a 119 `refs/pull/*/head` ref**. Összesen 186 ref, **1450 commit** (1207 nem-merge, 243 merge).
- **Gitleaks naplója:** 1197 commit beolvasva, 51,24 MB, 15,8 s. A 1207 nem-merge commit és az 1197 közti 10 eltérés okát **nem vizsgáltam** (a merge commitoknak nincs saját diffje, ezért nem ez az oka).
- **Jelentés:** `relay-gitleaks-history-report-redacted-2026-11-08.json` (minden `Secret` mező `REDACTED`).

## 2. Korrekció az első körhöz

Az első history-keresésem **785 commitot** vizsgált (ágak és tagek), mert a `refs/pull/*` ágakat nem húztam le. A PR-ágak további **665 commitot** adnak. Az első körös következtetés (a 18 kulcs, nincs törölt kulcs, nincs token) a teljes hatókörön is igaz maradt, de az akkor megadott 785 nem a teljes history volt.

## 3. Eredmény: 102 találat, 20 egyedi (szabály, fájl) pár

| Szabály | Találat | Fájl | Besorolás |
|---|---|---|---|
| `private-key` | 36 | **18** `.key` fájl, mind **2 commitban**, egyetlen blobverzióval | **ismert**: a 18 teszt/dev kulcs, amelyet az első audit és az M1 már tárgyalt; új kulcsfájl **nincs** |
| `generic-api-key` | 2 | `core/modules/certselfsigned/certselfsigned.go:43` | **hamis pozitív**: `marshalECPrivateKey = x509.MarshalECPrivateKey`, egy függvényhivatkozás, a szabály a „PrivateKey" névre ugrott |
| `generic-api-key` | 64 | `.mcp_data/kb_data/.file_state.json` (4 commit, 2026-06-29) | **hamis pozitív titokként**: 520 db 64 karakteres SHA-256 hex digest, abszolút helyi útvonalak kulcsaival; a „secret" szó a fájlnevekben (pl. `secret_and_audit_model.md`) váltotta ki. Nem titok. A `.mcp_data/` ma `.gitignore`-ban van |

**Egyéb ellenőrzés (nevek, minden refen):** a history-ban kulcs-szerű fájlnévből (`*.key`, `*.p12`, `*.pfx`, `*.jks`, `id_rsa`, `.env`, `secrets.*`, `credentials*`) összesen 19 van: a 18 kulcs és az üres értékű `.env.example`. Törölt vagy cserélt kulcs, `.env` vagy titok-fájl nincs.

**Nincs találat:** Vault-tokenre (`hvs.`, batch, service), GitHub-, AWS-, Slack-, OpenAI-, Stripe-, GCP-mintákra. (Hogy a gitleaks alapszabályai ezeket mind lefedik, a szabálylista kiírása nélkül csak az ismeretemre támaszkodik; a futás egyetlen eredménye két szabály, a `private-key` és a `generic-api-key` volt.)

## 4. Amit a találatok jelentenek

- **Titok a history-ban: nincs bizonyíték rá.** A 102 találatból 36 az ismert, dokumentált teszt/dev kulcs (a valódi CA-knak nincs kulcsa a fán, lásd a trust-store vizsgálat), 66 hamis pozitív.
- **Hygiene lelet, nem titok:** a `.file_state.json` 4 commitban **520 db abszolút helyi útvonalat** (`/home/sinkog/sync/...`) tartalmaz: a szerző felhasználóneve és könyvtárszerkezete. Ugyanaz az osztály, mint a `.mcp.json`. Alacsony érzékenység; eltávolítani csak a history átírásával lehetne. A döntés a tulajdonosé: elfogadja, vagy a publikálás előtt átírja.
- **Az M1 hatása a mérésre:** a 18 kulcs a history-ban a törölt `EmbeddedTestRootCA.pem` kulcsát is tartalmazza (`embedded/pki/root_ca.key`). Az M1 után ez a kulcs semmilyen mellékelt trust store-nak nem horgonya.

## 5. Korlátok

- A gitleaks alapszabálya nem mindent fog meg: egyedi, saját formátumú titkokat, kódolt vagy tömörített blobokat, bináris fájlok belsejét nem. A `generic-api-key` szabály entrópia- és kulcsszó-alapú.
- Csak a **klónozható refek** (ágak, tagek, PR-fejek) vannak lefedve. A GitHubon a force-push és a törölt ágak után **SHA-n elérhető, de nem hivatkozott commitok** maradhatnak, amelyeket egy klón nem hoz le. Ezek tartalmát nem tudom vizsgálni; hogy a repó nyilvánossá tételekor ezek elérhetők-e, azt nem mértem.
- A `trufflehog` nem futott (verifikált-titok keresés a hálózaton is), ez egy másodlagos, független kereszt-ellenőrzés lehetne.
- Nem vizsgáltam a GitHub **issue-k, PR-leírások, kommentek és Actions-naplók** tartalmát titokra.

## 6. Következtetés a publikálási listához

A „független history-titokkeresés" tétel **teljesült** az alapszabálykészlettel és a klónozható refeken; titok nem került elő. A fennmaradó két pont: (1) az elérhető-de-nem-hivatkozott commitok kérdése (nem mérhető klónból), (2) a `.file_state.json` helyi útvonalai (hygiene, döntés).
