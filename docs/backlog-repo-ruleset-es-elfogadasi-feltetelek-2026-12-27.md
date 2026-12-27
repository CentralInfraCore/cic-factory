# Backlog: a CentralInfraResearch repók ruleset-hiányosságai és a merge elfogadási feltételei (2026-12-27)

Feltárva a publikáció előtti review-ban; **nem javítva, ruleset-módosítás HOLD.**

1. A `cir-main-v1` ruleset (`research-core`, `.github`, `merkle-ci`) a `main`-re PR-t ír elő **0 jóváhagyással**.
2. Kötelező státusz csak az `integrity` (`research-core`, `merkle-ci`); a **`signature-integrity-v4` nem kötelező**; a `.github`-nak nincs kötelező ellenőrzése.
3. A GitHub tehát nem kényszeríti ki az aláírás-ellenőrzés sikerét és az emberi review-t.

**Addig, külön kötelező elfogadási feltétel minden érintett merge-nél (a tulajdonos kézzel ellenőrzi):** (a) a `signature-integrity-v4` check **tényleges** Actions-futásban zöld az exact head-re, (b) független emberi review megtörtént, (c) csak merge-commit, az ág megmarad, (d) a `main` nem mozdult (különben a pinek újraszámolandók).
