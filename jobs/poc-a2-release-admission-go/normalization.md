# Normalizált publikus változat — poc-a2-release-admission-go

2026-12-03, tulajdonosi döntés alapján. A job státusza (`done`) és a review tartalma nem változott.

**Mi változott:** az `output/` bizonyítékfájljaiban a helyi gépre jellemző útvonalak és a folyamatlista felhasználóneve helyettesítőkre cserélődtek. Más tartalom nem módosult.

| Eredeti | Normalizált |
|---|---|
| ideiglenes munkaterület teljes útvonala | `$WORKTREE` |
| a cic-factory helyi checkoutja | `<cic-factory>` |
| a CentralInfraCore checkoutok közös előtagja | elhagyva (repo-relatív útvonal) |
| egyéb home-könyvtár | `$HOME` |
| felhasználónév a folyamatlistában | `$USER` |

| Digest (az `output/` fájljai névsorrendben, majd `review.md`; sha256) | |
|---|---|
| eredeti, a `meta.yaml` `result_digest` mezője: ezt látta a lezárási kapu | `fb3b7232eb0ed45e8f95e743e4a5b1dbb124bcda384316d1043ca3d29c40a76e` |
| normalizált, publikus változat | `256d8a3deae4a9eca1602f7fc50bb22d299e56532aa6c2961d46faa013ae853d` |

A `result_digest` szándékosan az eredeti maradt, ezért a mai fából nem számítható újra. Az eredeti bájtok a `a788014` commitban és a job feature ágán változatlanul megvannak; a Git-történet nincs átírva, a korábbi adatok abban továbbra is olvashatók.
