# Javaslat: a 297 commit jelenlegi evidenciájának független időbélyegzése (2026-12-27)

**Javaslat, nem végrehajtás. Külső bélyegzés: HOLD.** Nem kértem bélyeget, nem használtam kulcsot, nem küldtem
semmit külső szolgáltatásnak. A mellékelt manifest helyi vázlat.

> **FRISSÍTÉS (2026-12-27, később):** a 297-es vázlat **elavult** (csak az `origin/main` utolsó 400 commitja). A végleges
> jelölt a teljes szervezeti korpuszra készült: lásd `commit-idobelyegzes-jelolt-es-preflight-2026-12-27.md`. A vázlat
> manifestet megtartom (commitolt), de nem azt kell bélyegezni.

## 1. Miért és mi a határ

- A 297 commit aláírása matematikailag érvényes, a lánc a commit idején érvényes — de a commit-idő a committer
  állítása, **független időbizonyíték nincs** (lásd `pki-rotacio-2027-utoellenorzes-2026-12-27.md` 3. pont).
- A 2026-os lánc határideje **2026-12-31 13:22:39 UTC** (Source CA). Egy bélyeg csak akkor köti a lánc érvényességét
  múltbeli időponthoz, ha a bélyeg ideje **a határidő előtt** van. Mai napon (12-27) négy nap van hátra.
- A bélyeg csak azt igazolja, hogy a manifest **legkésőbb a bélyeg idejére létezett**. Azt nem, hogy a tartalom helyes,
  hogy a signer jogosult volt, és nem pótolja a hiányzó digest–fa kötést.

## 2. Mit bélyegeznénk: egy manifest, nem 297 külön kérés

`docs/pki-time-evidence/commit-evidence-manifest-DRAFT-2026-12-27.jsonl` (helyi vázlat; 297 sor, 157 382 bájt,
SHA-256 `353323187ad6eb9d981c3819834a953c60776dac6d7b350d9b168e98259643d3`).

Sorok kanonikusak (rendezett kulcsok, ASCII, régebbitől újabbig), soronként: `commit`, `tree`,
`committer_time_claimed`, `signature_blocks`, `recorded_digest`, `signature_b64`, `cert_der_sha256`,
`signature_math_valid`, `tree_digest_binding`.

- Alap: `origin/main` @ `4c0f4763c92ec74353e8eaa75cf6883f7b2b6946`, az utolsó 400 commit, a 2026-os SGZ-tanúsítványt hordozók
  (297; mind ugyanaz a tanúsítvány, `5ef739dc91cf…`). A 400 commiton kívüli régebbi és a 2026-12-10 utáni, ugyanezt a
  tanúsítványt hordozó commitok **nincsenek benne** — a körhatár a döntés tárgya (4. pont).
- **A négy integritási eltérés egyértelműen jelölve:** `tree_digest_binding = DIGEST_MISMATCH_V1_MANIFEST` a
  `655cf31…`, `abe9d46…`, `ccb5992…`, `d9be9aa…` soroknál (a többi 293: `verified_by_core_verify_signatures`).
  Leírásuk: `commit-v1-manifest-elteresek-2026-12-27.md`. A manifestből **nem hagyjuk ki** őket (a kihagyás elrejtené),
  de a bélyeg rájuk csak "létezett így" állítást adna.
- A manifest nem tartalmaz titkot: csak commit-azonosítót, nyilvános aláírást és tanúsítvány-ujjlenyomatot.

## 3. Hogyan (a már meglévő T3-módszer szerint, új formátum nélkül)

1. **RFC 3161**, a manifest SHA-256 digestjére (nem a fájlra), mint a 2026-12-11 / 12-17 bélyegeknél; **két** független
   hatóságtól (a már pinelt Stamper és FreeTSA, ill. a DigiCert végpont — a választás tulajdonosi).
2. A manifest, a kérés, a nyers válasz, a token és a pinelt tanúsítványok az offline csomagba kerülnek (a primitives
   `docs/evidence/time-*` mintájára); offline ellenőrzés `openssl ts -verify`-val és a pinelt gyökérrel.
3. Új, külön **kapu (gate)** és külön tulajdonosi GO kell: a meglévő `t3-second-stamp` kapu a 92-rekordos manifestre
   van kötve, nem használható újra. **Nem implementálok új aláírásformátumot és automatikus ismétlést.**
4. A bélyeg ideje legyen **2026-12-31 13:22:39 UTC előtt**, lehetőleg 12-29-ig, hogy hiba esetén maradjon idő egy
   második kísérletre (a 2026-12-15-i és 12-17-i policy-pin frissítés mutatta, hogy a hatóság policy-oldala változhat és a küldés megakadhat).

## 4. Döntések a tulajdonosnak (mind HOLD)

| # | Döntés | Javaslat |
|---|---|---|
| D1 | Megy-e külső bélyegzés egyáltalán | igen, a határidő előtt — különben a 297 commitra a lánc múltbeli érvényessége végleg csak állítás |
| D2 | Körhatár: a 297, vagy az összes 2026-os SGZ-aláírású commit (a 400-on kívüliek és a 12-10 utániak is) | az összes; ehhez a tartomány mérése kell (nem történt meg) |
| D3 | A négy eltérő commit a manifestben marad-e, jelöléssel | igen, jelöléssel |
| D4 | Hatóságok (két, egymástól független) és a küldő gép | a már pinelt kettő |
| D5 | A bélyeg-csomag tárolási helye (nem a `~/sync`-be) | a T3 tárolási terv szerint |

## 5. Amit ez nem old meg

- Nem pótolja a digest–fa kötést a négy commitnál.
- Nem ad időbizonyítékot a négy template-kiadásra (három határideje már elmúlt) — az a T3-értékelés külön tétele.
- A bélyeg nem bizonyítja, hogy a commit tartalma helyes vagy a kulcs birtokosa jogosult volt.
- A 2027-es kulcsokkal aláírt jövőbeli commitokra nem vonatkozik.

## 6. Állapot

Vázlat és manifest helyben, **nincs bélyegkérés, nincs külső kapcsolat**. Végrehajtás kizárólag külön
tulajdonosi GO után (D1–D5).
