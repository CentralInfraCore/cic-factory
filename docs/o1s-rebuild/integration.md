<!-- SPDX-License-Identifier: CC-BY-NC-SA-4.0 -->
# Az aláírt O-1 baseline és a WP4 integrációja a CIC_Relay `main` ágára — 2026-12-04

Tulajdonosi feltételes GO a teljes sorozatra; HOLD nem keletkezett. Küszöb- vagy kapumódosítás, force push, ágtörlés nem történt. Részletek lépésenként: `integration-steps.json`.

Minden lépés: a `main` aláírt merge-e a PR ágába (a fa a sima háromutas merge), `verify-signatures` GO, pinek ellenőrzése, helyi `cargo-deny`, CI a pontos fejen, GitHub merge a fejre kötve, a merge fája azonos a fejjel, aláírás-ellenőrzés és zöld futások a `main` ágon.

| PR | Jóváhagyott fej | Egyesített fej | Merge a `main` ágon | PR CI (siker / kihagyott) | `main` futás (siker) |
|---|---|---|---|---|---|
| #263 (← #236) | `c9a7c99e1995` | `ac80dda8a8c6` | `ca3518c0cadf5e78c145055db890887db1cc4612` | 22 / 1 | 9 |
| #264 (← #240) | `de59045f2a47` | `82de15484602` | `1165e1cde330011a004e9d7ea5d7854638a48bc0` | 16 / 1 | 10 |
| #265 (← #241) | `d7407613699f` | `df9d56c4b104` | `47e1ce33ce3551696849ce95831ee12233c6e2e2` | 16 / 1 | 10 |
| #266 (← #243) | `5bb190367fe2` | `e59ee178eb59` | `e5c2a985747c49992b82f6765203cb79083c29b3` | 16 / 1 | 10 |
| #267 (← #248) | `267980417476` | `b015b3a6c55e` | `5561a2e1427ecbe438adba163c72801400e9f0b1` | 21 / 1 | 11 |
| #268 (← #249) | `ce62c086d856` | `b7bfd751bbf2` | `6df18cce55755857b310931aa4bdbd7717df32d6` | 18 / 1 | 10 |
| #269 (← #250) | `cf7a0d6f88c8` | `c551a529b7a1` | `037be0d6b3decd202307b7f174d93264b342415e` | 17 / 1 | 10 |
| #270 (← #251) | `fc3afa8fe6a7` | `2505ab8bb7fe` | `954e07bb32b0e19af2d4b6d7aec48e952bdefd76` | 21 / 1 | 10 |
| #271 (← #252) | `043a194cf60a` | `128f34d09cda` | `5777990e7ce79022688f2096b84b9cb6a7eb4c87` | 17 / 1 | 10 |
| #272 (← #253) | `3363c00c7243` | `907dc03ce55f` | `a88e8cc4dd9890c83bfea5c89a0c2719d071b977` | 17 / 1 | 10 |
| #273 (← #254) | `e52160a2e734` | `bdc5ff407cfd` | `9ec443c6d9b164213db0f4a2b00b62316912ab91` | 20 / 1 | 10 |
| #274 (← #255) | `6a99de2f8051` | `87a59791d7eb` | `fae7d20db85faa455f0bb7b83be8e34e8129efc8` | 21 / 1 | 10 |
| #275 (← #256) | `25282cf47789` | `bbe11a961ed7` | `90fbbc2ae685178aca4a5fd0e1704793ea8549ce` | 20 / 1 | 10 |
| #276 (← #257) | `675d40b3bf0a` | `66545687dac3` | `4c8f33b1fc3d373e4d0b9bcf32f17eb0604d03d9` | 16 / 1 | 10 |
| #277 (← #258) | `2de5d6a06cfc` | `dd6ab6bf1bd6` | `99d40a556f94743c85b40eb5f6401c0f42976e35` | 17 / 1 | 10 |
| #278 (← #259) | `ea2efc1fdcd3` | `98fe34da1d6e` | `801a1b6ff15c7b96c6009f6ca9b5287825b8db76` | 20 / 1 | 11 |

A #279 (báziság) a #267-tel egy egységben került be; a #279 piros mutáns-lefedettség eredménye a PR-on megmaradt. A #260–#262 tartalma a #263-mal került be. Az eredeti PR-ek (#231–#233, #236, #240, #241, #243, #248–#259) lezárva a megfeleltetéssel; ágaik megmaradtak.

## Végállapot

- `main`: `801a1b6ff15c7b96c6009f6ca9b5287825b8db76`; a `wp4-acceptance` futás `47382998643` zöld.
- Próba-PR: CIC_Relay #281, 16 sikeres, 2 kihagyott, a `wp4-acceptance` zöld.
- Ruleset `26873807`: a kötelező ellenőrzések közé bekerült a `wp4-acceptance` (`integration_id` 15368); a korábbi hét változatlan, bypass nincs. A korábban nyitott PR-ok az ellenőrzést csak új eseményre kapják meg.

## Eszközhiba a folyamatban

A #264 utáni első ellenőrzés azért állt le, mert két saját folyamat egyszerre frissítette ugyanazt a git hivatkozást; a lekérés újrapróbálást kapott, az ellenőrzés megismételve zöld volt.
