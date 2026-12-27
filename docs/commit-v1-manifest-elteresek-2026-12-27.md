# A négy commit digest-eltérése (v1-manifest) — külön lelet (2026-12-27)

**Csak leírás. Az aláírt történetet nem módosítottam és nem is javaslom módosítani**
(nincs amend, rebase vagy újraaláírás; ezek a commitok az `origin/main`-en vannak).

## Mi a lelet

A core `verify-signatures.sh` (cic-factory-core `origin/main` @ `6edef71a8`) a 2026-os SGZ-tanúsítványt
hordozó 297 commitból (az `origin/main` @ `4c0f4763c` utolsó 400 commitjából; 2026-08-23 … 2026-12-10)
**293-at rendben talál, négyet nem**. A négynél a commit üzenetében rögzített `digest` **nem a commit saját
fájához illik**, sem `umask 022`, sem `umask 002` mellett ("a digest NEM a saját fájára illik (egyik umask mellett sem)").

| Commit | Committer-idő (állított) | Tárgy | Aláírás-blokkok az üzenetben |
|---|---|---|---|
| `655cf3112b918de35b10355f1094416e7b67ec53` | 2026-10-23 08:31:38 +02:00 | tools: land-chain stops on a stale head … (#43) | 2 |
| `abe9d46552bbcc5659ade06476dc779d2368b93b` | 2026-10-21 21:31:58 +02:00 | tools: ci-gate - CI-vezérelt, HEAD-hez kötött lezárás (#40) | 4 |
| `ccb599209b642b459f6af242f8dbf1407981906a` | 2026-10-22 12:34:18 +02:00 | tools: ci-gate land - follow a PR and its dependencies … (#41) | 3 |
| `d9be9aa4251b9ddf181b869d500874465bf36e5c` | 2026-10-22 17:12:01 +02:00 | theads: update the 2026-10-21 session transcript … | 1 |

Mind a négy egy `v1` manifestes időszakból való (a hook azóta v2, majd v3 manifestet ír).

## Amit mértem, és amit nem

- **Mért:** mind a négy aláírása **matematikailag érvényes** a *rögzített* digestre (`openssl pkeyutl -verify`,
  a commitba ágyazott tanúsítvány kulcsával). A tanúsítvány ugyanaz, mint a többi 293-é (`5ef739dc…`).
- **Mért:** a `verify-signatures.sh` mindegyiknél a digest és a saját fa közti eltérést jelzi.
- **Megfigyelés, nem ok:** három commit (`655cf31`, `abe9d46`, `ccb5992`) üzenetében több (2/4/3) aláírás-blokk van; a
  negyedikben (`d9be9aa`) csak egy. A többblokkos forma újraaláírásra / üzenet-módosításra utal, de a negyediknél ez
  nem magyarázat, és **az okot nem határoztam meg**.
- **Nem állítom,** hogy a négy aláírás hamis vagy a tartalom módosult: csak azt, hogy a *digest és a fa közti kötés*
  ezeknél a mai verifierrel nem bizonyítható.

## Hatás

- Az aláírás-matematika mind a 297-re érvényes; a *tartalomhoz kötés* 293-ra bizonyított, négyre **nem**.
- Az ilyen commit időbélyegzése (lásd a javaslatot) csak a rögzített bizonyíték létezését igazolná, **nem pótolja** a
  digest–fa kötést. A bélyeg-manifestben a négy külön jelölést kap (`DIGEST_MISMATCH_V1_MANIFEST`).
- A rotációtól független, korábbi állapot; a 2027-es kulcsokkal és a v3 hookkal nem érintett.

## Nyitott

- Az ok feltárása (olvasó munka: a v1 manifest-formátum és a négy commit hook-állapota) — nem történt meg.
- Bármilyen javítás (pl. kísérő jegyzet git-notes-ban, vagy a verifier kivétel-listája) **külön döntés**; az aláírt
  történet érintetlen marad.
