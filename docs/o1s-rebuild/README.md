<!-- SPDX-License-Identifier: CC-BY-NC-SA-4.0 -->
# Aláírt O-1 baseline — újraépítési rekord (CIC_Relay)

Tulajdonosi GO: 2026-12-04. A terv: CIC_Relay `docs/hu/concept/o1-rebuild-plan.md`. **Main merge, force push, ruleset-módosítás és régi PR lezárása nem történt.**

Ez a könyvtár a megfeleltetés **hitelesített** példánya: a commitja `cic-tree-manifest/v4` aláírást hordoz, amely a fájlok tartalmát köti.

| Fájl | Tartalom |
|---|---|
| `rebuild-map.json` | minden régi–új commit teljes azonosítóval, fával, a szülők sorrendjével, merge-jelzéssel és a fajtájával; ágfejek és ellenőrzésük |
| `start-heads.json` | az indulás előtt rögzített ágfejek és a `main` |
| `o1s-runs.json` | az új fejek CI-futásai és artifactjaik |

## Mit állítanak az aláírások

- 4 commit új aláírást kapott. Az aláíró a tartalomért és annak elfogadásáért vállal felelősséget, nem az eredeti létrehozásáért. A `Your Name` szerző mező történeti adat, nem hitelesített személyazonosság.
- 71 commit üzenete, szerzője és committere bájtra változatlan; ahol aláírás-blokk volt, az érvényes. A `v4` a fát, a szerzőt, a committert, az üzenetet és az aláíró kulcsát köti. **A szülőkapcsolatokat és a merge-topológiát az eredeti aláíró nem hitelesítette**; azokat ennek a rekordnak az aláírása rögzíti.
- 75 commit, ebből 7 merge; a fák páronként azonosak, a szülők sorrendje a megfeleltetés szerinti.

| Régi (aláíratlan) | Új | Fa |
|---|---|---|
| `e8aa888623172009fe45706c248792bfacbef9bd` | `b929ddf3b8a1b3373b7c80596019bedb6a3bc5c0` | `5d1f4d44c1278ce1aff460f6d869ab7e5ce00b97` |
| `12cfa2ed96b20908f13a64581e86f1339c54b2c3` | `7a3db1f8ea78f54c677a3d1e32f3846f3636f0ce` | `749e45e1e9749311bc50231e6d19512dbcddaaa7` |
| `292125af83e31718bab29eb03f69937bc4896f22` | `6223f496f98af1eef701e97e91fc641120bfe633` | `7b5bb5c54fef11084e87a5717bc45c494b669979` |
| `84d842c9d22ff28a8cf467259843fd8c6173a123` | `7aebb58983b9b54891adb37f3e3f918856b0ca71` | `ab37636ef1498e7006b5a2a7d3d72b5145e425ea` |

## Aláírói lánc az aláíráskor (2026-12-04)

`Gabor Zoltan Sinko` → `CIC Developer CA` → `CIC Root CA`, a Relay beágyazott horgonyaival (`cmd/relay/embedded/pki`) ellenőrizve. A tényleges lejárat **2026-12-31 13:22:46 UTC** (Developer CA). A levél nem hordoz visszavonási (CRL, AIA) hivatkozást; visszavonás nem volt ellenőrizhető.

## Ágak és eredmények

Minden új ágon `verify-signatures --range main..fej` (`main` = `3fca71a243781a2a486a91d18c04ecfce6fab5a6`): **GO**.

| Új ág | Régi fej | Új fej | PR | CI |
|---|---|---|---|---|
| `o1s/chore/engine-pin-wp3-acceptance` | `389d2f71f86c607e8323ecd48ad0a549c5be9ddd` | `d7407613699fe4e5cc1250909fe4d287bd62cee4` | #241 → #265 | 26 sikeres, 0 kihagyott |
| `o1s/docs/wp4-evaluation-evidence-contract` | `83126df2dc8da2fb83883899e53ab337dd08e6dd` | `142cbe8314ff8e4b67a74af359cb1d88ea065804` | — | nincs PR, **nincs saját CI** |
| `o1s/feature/o1-wp00-vector-reproduction` | `e8aa888623172009fe45706c248792bfacbef9bd` | `b929ddf3b8a1b3373b7c80596019bedb6a3bc5c0` | #231 → #260 | 13 sikeres, 1 kihagyott |
| `o1s/feature/o1-wp02-relay-artifact-admission` | `87bb1e364b4dfc90d5f67ca4f986d361d138ce9e` | `7ae316d44fbdcb317fb1f89bbe6ac0b49ec2c388` | #233 → #262 | 16 sikeres, 1 kihagyott |
| `o1s/feature/o1-wp04-sign-send` | `2a645a9bd32a0c39cb6ff416ed2b1c9fc380b3a5` | `ff8aa80f52036ea192df8be2ab25de453b802ae0` | #232 → #261 | 15 sikeres, 1 kihagyott |
| `o1s/feature/poc-a2-release-admission-go` | `7a90e9221ff3041b6819299780c13ca6c3ee026a` | `5bb190367fe265577b41f8619d1669649bcf8618` | #243 → #266 | 15 sikeres, 1 kihagyott |
| `o1s/feature/wp3d-protocol2-cross-repo` | `285b31b9152d20b94375212064c9548877dae71d` | `cac3a0cfdd96826185f81e68ab9561311ce29573` | — | nincs PR, **nincs saját CI** |
| `o1s/feature/wp4-acceptance` | `b5a75c839d4eef09ac94227ae1d400592822244d` | `ea2efc1fdcd35da911544dbf71743629ca7a0e98` | #259 → #278 | 20 sikeres, 1 kihagyott |
| `o1s/feature/wp4-binding-module` | `6c388aebc94f2127755fa4fa6ab9c9fd913d5acc` | `e52160a2e734d607116b04c84834b9116331b34c` | #254 → #273 | 20 sikeres, 1 kihagyott |
| `o1s/feature/wp4-evaluate-boundary` | `aa8c0628d6ddbfdf469248b07b6aedeb4ad5040d` | `cf7a0d6f88c8a2cb03c55d35193596a2bdc39ad8` | #250 → #269 | 17 sikeres, 1 kihagyott |
| `o1s/feature/wp4-evaluate-host` | `b48dc680702a37dad7f50aec53df42652175ffa0` | `fc3afa8fe6a78d2d32452889713fad21d89eceb4` | #251 → #270 | 21 sikeres, 1 kihagyott |
| `o1s/feature/wp4-evaluate-wiring` | `756ba4ed11005cfff5489a863bf4b2a93cb1da06` | `043a194cf60aff4e6f75ba8ccc52af3db664c90a` | #252 → #271 | 17 sikeres, 1 kihagyott |
| `o1s/feature/wp4-evidence-store` | `b7788ee16cf83e6148ad5e4591be26cd5ae40639` | `6a99de2f80519e4bb657b0234b45f797d99bfb64` | #255 → #274 | 21 sikeres, 1 kihagyott |
| `o1s/feature/wp4-execution-identity` | `6e4ffc79e06417138dc97245f41072f137fc3fd7` | `ce62c086d856e9f5d0f7aa98945df49b615d404e` | #249 → #268 | 18 sikeres, 1 kihagyott |
| `o1s/feature/wp4-initialize-lifecycle` | `9d558021663b11116cf04a4130876d32c7a5b389` | `3363c00c72432985d92c1cb3fd66463559743551` | #253 → #272 | 17 sikeres, 1 kihagyott |
| `o1s/feature/wp4-memory-limit` | `7f41cae41b60a241d95c59d620cb6062163a2066` | `675d40b3bf0aecea3add0e8bc1de7182057e8e1d` | #257 → #276 | 16 sikeres, 1 kihagyott |
| `o1s/feature/wp4-rejected-after-allow` | `eca442c618382d462fb10f8ed73cd259e2bce023` | `2de5d6a06cfcd124698dbba6b5f92776ad872f20` | #258 → #277 | 17 sikeres, 1 kihagyott |
| `o1s/feature/wp4-request-map-bound-record` | `2462196f8ef554c3dab079c3378ba645852d5295` | `8eb0afb6cbed5f7a768b214a3719e3447c1c8047` | — → #279 | 23 sikeres, 0 kihagyott, **4 bukott** |
| `o1s/feature/wp4-verifier` | `671e8c253f50d4afe82398b0eca8f882849eecaa` | `25282cf477898da74c4afd3663582b9022928272` | #256 → #275 | 20 sikeres, 1 kihagyott |
| `o1s/feature/wp4-vertical-slice` | `e8fae5f39d31313ab8dbecfb20b68237f3c63432` | `267980417476d847cac191fec1cd3d5d62835215` | #248 → #267 | 21 sikeres, 1 kihagyott |
| `o1s/integration/o1` | `1a8f6f932b68ad9d61c7f3749bd94237ca3746bf` | `c9a7c99e1995df4cedd88a493ea010b965b37355` | #236 → #263 | 22 sikeres, 1 kihagyott |
| `o1s/wp3-protocol2-gate` | `9365c1c0dcde0f0312e6532b0dc88a7a0ea46371` | `de59045f2a473e0b20c7c34c1131d14bf31b5075` | #240 → #264 | 16 sikeres, 1 kihagyott |

Az eredeti ágak és PR-ek változatlanok. A `cic-module-oracle-cloud` pinelt commitjára a `keep/o1-module-pin-6f59c5e` ág mutat.

## Nyitott leletek

### 1. #279 (`o1s/feature/wp4-request-map-bound-record`) piros

A `mutation-pr` a mutáns-lefedettség küszöbén bukik: `pkg/boundrecord` 82,93% és `pkg/objreqmap` 75,00% (küszöb 90). A fa azonos az eredetivel; az ágnak korábban nem volt PR-ja, ezért PR-kapu nem mérte. Helyi méréssel egy szinttel feljebb (`o1s/feature/wp4-vertical-slice`) mindkét csomag 100%. Javaslat, **tulajdonosi döntésre**: a merge-terv 4. lépése és a #248 megfelelője egy PR-ban menjen a `main` ágra. Küszöb és kapu nem változik.

### 2. HELYESBÍTÉS: a `rust` kapu nem hibázott

Ennek a lapnak az első változata azt állította, hogy a `pin-project-lite 0.2.17`-es fejeken a `rust` zöldje nem bizonyíték. **Ez téves volt.** A `pull_request` futás nem az ág fejét, hanem a PR merge-eredményét ellenőrzi (a #266-nál `706bc64`: `5bb1903` merge `c9a7c99`-be), és abban a `Cargo.lock` a base-ből a javított `0.2.19`-et veszi át; a futás logja is a `0.2.19` letöltését mutatja. A régi #243 base-e (`44ec7c6`) még `0.2.17`-et hordozott, ezért bukott. A helyi „ellenpróba” a fej fáját futtatta, nem azt, amit a CI. A `cargo-deny` és a kapu viselkedése a mérések szerint helyes.

Ami igaz marad: az `o1s/feature/o1-wp00…`, `…wp02…`, `…wp04…`, `o1s/wp3-protocol2-gate`, `o1s/feature/poc-a2-release-admission-go` és `o1s/feature/wp3d-protocol2-cross-repo` **fejének saját fája** még a visszavont `0.2.17`-et tartalmazza; `main`-re csak a javított baseline-nal egyesítve kerülhet.

## Megőrzés

A CI-artifactok, a logok, a szkriptek és az eredeti ágak bundle-je a tulajdonos gépén, a repón kívül (`evidence/`). A régi bizonyíték a régi forrásállapotot igazolja, nem íródott át.
