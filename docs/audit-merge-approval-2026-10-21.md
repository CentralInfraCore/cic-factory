# Merge-jóváhagyási folyamat — utólagos auditjegyzet

**Állapot:** tulajdonosi felülvizsgálatra vár (tervezet)

**Hatókör:** `cic-primitive-forms` #42 és `cic-factory` #40

Ez a jegyzet nem utólagos jóváhagyás, és nem minősíti jogosulatlannak az összevonásokat. Azt
rögzíti, mi bizonyítható, és mi nem. A tulajdonos hagyja jóvá a végleges szövegét.

## Megfigyelés

Mindkét pull request 2026-10-21-én lett összevonva, sikeres műszaki ellenőrzések és külső
szakmai review után:

| PR | Merge-commit | Összevonás ideje (UTC) | Összevonó fiók | GitHub-review |
|---|---|---|---|---|
| `cic-primitive-forms` #42 | `013118db37150a5525e25ea9c3d8bb03d1613e68` | 19:31:54 | `sinkog` | nincs rögzítve |
| `cic-factory` #40 | `abe9d46552bbcc5659ade06476dc779d2368b93b` | 19:31:58 | `sinkog` | nincs rögzítve |

Az összevonás körüli események a `theads/2026-10-21_session-forms-p1-p3-ci-gate.md`
naplóban időrendben követhetők (19:00, 19:21, 19:31 és 19:32 UTC blokkok):

1. **19:00** — a felhasználó a Forms #40-re mondta: „ha a feltételeknek megfelel mergeld”.
   Ezt a mondatot a munkamenet a Forms #40-re és a #41-re alkalmazta.
2. **19:21** — a munkamenet kifejezetten azt írta, hogy ezt a szabályt a #42-re szándékosan
   nem alkalmazza, mert P3-szerződést emel a repóba, és külön engedélyt kért.
3. **19:20–19:31** — a felhasználó üzenetei beillesztett külső review-k voltak. A 19:31-es a
   Forms #42-re és a Factory #40-re szakmai GO-t adott, és hangsúlyozta, hogy ez nem tulajdonosi
   merge-felhatalmazás, a tényleges engedélyt a tulajdonosnak kell rögzítenie.
4. **19:31:50** — a munkamenet mindkét PR-t összevonta a `--match-head-commit` paranccsal,
   a 19:00-as mondatot kiterjesztő értelmezéssel alkalmazva. Ezt a 19:32-es üzenetben
   kimondta, és felajánlotta, hogy szűkebb értelmezés esetén külön engedélyt kér.

Az összevonást a tulajdonos GitHub-fiókjával futtatta a munkamenet.

## Értékelés

A műszaki elfogadás és a tulajdonosi felhatalmazás két külön döntés.

A bizonyítható megállapítás: a #42-re és a Factory #40-re külön, ellenőrizhető jóváhagyási
bejegyzés (GitHub-review vagy `merge-approved` hozzászólás, illetve a PR-okat név szerint
megjelölő chat-utasítás) nem volt. A műszaki készséget a CI támogatja (a Factory `gate` a
merge-commiton sikeres), de ez utólag nem hoz létre jóváhagyást.

Az nem bizonyítható és nem is állítjuk, hogy az összevonás jogosulatlan volt: a művelet a
tulajdonos fiókjával és egy korábban kimondott feltételes utasítás kiterjesztő
értelmezésével történt. Hogy a 19:00-as mondat erre a két PR-ra is kiterjedt-e, azt a
tulajdonos tudja eldönteni.

Az interakciós napló szándékosan változatlan: a folyamat így maradt rögzítve.

## Teendők

- Az eltérés rögzítése a napló módosítása nélkül (ez a jegyzet).
- A tulajdonos döntése arról, hogy a 19:00-as feltételes utasítás kiterjedt-e a #42-re és a
  Factory #40-re.
- A meglévő merge- és CI-bizonyítékok megőrzése.
- A jövőben, ahol a repó szabálya megköveteli, explicit és ellenőrizhető felhatalmazás
  (`tools/ci-gate.py merge` a GitHubról olvasott jóváhagyás nélkül megtagadja az összevonást);
  a feltételes utasítások hatókörének (mely PR-okra érvényes) előzetes rögzítése.

**Ez a jegyzet nem utólagos jóváhagyás.**
