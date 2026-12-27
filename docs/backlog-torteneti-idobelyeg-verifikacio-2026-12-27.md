# Backlog: történeti, időbélyeg-alapú verifikáció a lejárt láncokra (2026-12-27)

**Állapot: concept, külön tétel; ebben a fejlesztésben nem implementáltam.** A két-bundle megoldás (`pki-trust-bundle-2027-implementacio-2026-12-27.md`) nem teszi lehetővé a lejárt 2026-os lánc ellenőrzését, és ez szándékos.

**Probléma (mérve):** a pre-push `openssl verify`-ja `-attime` nélkül az óra szerinti időt használja. A 2026-os lánc 2026-12-31 13:22:39 UTC után lejárt, ezért minden új ref push elbukik, amelynek története 2026-os aláírású commitot tartalmaz (a push az aktiválási baseline óta minden commitot ellenőriz). A régi és az új kód egyformán viselkedik.

**Irány (nem döntés):** az ellenőrzési idő a commithoz kötött, független időbizonyítékból (pl. a Stamper-bélyeg genTime-ja a manifesten keresztül) jöjjön, nem a commit saját, aláíró által állított idejéből és nem a gép órájából. Nyitott kérdések: melyik időbizonyíték elég; hogyan köt a commit a bélyeghez; mi történik a bélyegzetlen (pl. 498 lefedetlen helyi) commitokkal; hol él a szabály (verifier vagy policy); hogyan védjük meg a lejárat-ellenőrzést a megkerüléstől.

**Feltétel:** külön tervezés és tulajdonosi döntés; nem része a PoC-hatókörnek.
