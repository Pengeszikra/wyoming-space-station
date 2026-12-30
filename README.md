# Wyoming · 7Q

5% adventures started on. Wyoming space station and fare beyond. Powered by Blood 🩸 programming language

A [Five Percent Quest](https://github.com/Pengeszikra/five-p-quest) térbeli változata: a Wyoming WU–3463 űrállomás legénysége és a 7-es Kvadráns útja.
A program Blood nyelven íródott. Az ablakot (SDL2) és a videokártyát (OpenGL 3.3) közvetlenül Bloodból hívja, nincs benne JavaScript és C sem (a böngészős változat hídján kívül). A kártyán futó árnyalók GLSL-ben vannak (`src/shaders.blood`, `src/deepshaders.blood`).

![A 7Q leválik a Wyomingról](docs/launch.jpg)

## Indítás

Kell hozzá [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25), Clang 16+ és SDL2.

```sh
brew install sdl2                                  # macOS, Apple Silicon
sudo apt install libsdl2-dev libgl-dev             # Debian, Ubuntu

blood build --release -o wyoming
./wyoming
```

A programot a saját mappájából indítsd, mert onnan olvassa a `models` és a `data` mappát.

| Billentyű | Mit csinál |
| --- | --- |
| WASD, nyilak, Shift | Járás, futás; felülnézetben a falak irányában |
| Egér húzása, Q, görgő | Kamera, közelítés |
| V | Belső nézet és vissza, a parancsnoki állásban is; ott az egér a tekintet, a kattintás beszélgetést kezd |
| B | Papír és karton, vagy az eredeti felületek |
| I | Pótfény a termekben: be vagy ki |
| J | Zene: be vagy ki |
| E | Beszélgetés, parancsnoki állás |
| 1 2 3 | Beszélgetés közben válasz |
| R, M, P | Rádió, térkép, fedélzeti politika |
| C, L | Új kapitány, magyar / English |
| F11, F12 | Teljes képernyő, képernyőkép |

A parancsnoki állásnál (E) te vezeted a hajót:

| Billentyű | Mit csinál |
| --- | --- |
| W, S | Sebességfokozat előre, hátra (a pajzs az orron vagy a taton áll, bekapcsoláskor felvillan) |
| A, D, R, F | Oldalra, fel, le |
| Egér húzása, nyilak, [ ] | A hajó fordítása, bedöntése |
| Jobb gomb húzása, görgő | Körülnézés, távolság |
| T, Tab, Enter | Cél: ami a kurzornál van (kurzor nélkül, telefonon és belső nézetben az ablak közepén, a pontnál), a következő, vagy keresés név szerint |
| X | SNP-hajtás: a hajó magától a célhoz repül |
| E | Felállás menet közben, ha van cél; a hajó tart tovább, te közben járkálhatsz |
| G | Dokkolás a Wyomingnál 700 m-en belülről: a hajó onnan, ahol áll, megkerüli az állomást, a dokk mellé áll, és oldalazva becsúszik |
| 0 (nulla) | Keringés a cél körül |
| K, O | Csillagképek, bolygó- és holdpályák |
| V | Fülke, külső nézet, drónkamera, amely körbejárja a hajót (egér húzása: körülnézés, görgő: távolság) |
| Szóköz | Állj; leválás és dokkolás átugrása |
| Esc | A cél elengedése, aztán vissza a hídra |

A hajtómű csak gyorsításkor és lassításkor szól, egyenletes sebességnél elhallgat.

## Böngészőben

```sh
sh web/build.sh                       # a dist/ mappába: egy oldal, a wasm, a modellek és az adatok
python3 -m http.server -d dist        # aztán http://localhost:8000
```

A fordításhoz `wasm-ld` is kell (macOS: `brew install llvm lld`), a játékhoz WebGL2.
A játék itt is ugyanaz a Blood kód, WebAssemblyre fordítva. A wasm nem éri el a lapot, ezért a `web/index.html` egy kis JavaScript-híddal felel a `src/gl.blood` SDL- és OpenGL-hívásaira.
A modelleket egy loader worker olvassa be ugyanannak a wasm-nak egy második példányával (`src/web.blood`), és kész csúcspontokat ad át.
Telefonon két joy és egy gombsor jelenik meg, a bloo3D-ray szerkesztőjének mintájára: a bal kar jár (a szélén fut) vagy repül, a jobb körbenéz, repülés közben emel és dönt. Írni a játék saját betűivel lehet. Álló telefonon a kép elfordul. Gépen a `?pwa` kapcsolja be.
A hang alapból ki van kapcsolva: a ♪ gomb vagy az N kapcsolja. A felvett hangok (3,7 MB) a játék elindulása után töltődnek be.
A `dist/` telepíthető alkalmazás (PWA, `web/manifest.webmanifest`, `web/sw.js`), és hálózat nélkül is indul. Ehhez HTTPS-ről kell kiszolgálni. Az ikon a bloo3D-ray ikonja.
A `sh web/pages.sh` a kész `dist/` mappát a `gh-pages` ágra teszi, onnan megy ki ide: https://pengeszikra.github.io/wyoming-space-station/
A `?ship` a cím végén az űrhajót jelöli be előre. Az F12 letölti a képet.

## A Lark 4C

A Wyoming leszállóegysége a W-03 hangárban áll, a dokk mögött. A dokk hátsó falán át mehetsz be, a Larkba pedig az oldalajtón vagy a hátsó rámpán.
Az ajtók maguktól nyílnak, ha közel mész, és becsukódnak mögötted. Odakint az űrben az oldalajtó és a rámpa zárva marad.
Hárman szolgálnak rajta: a pilóta a kapitány mellett ül, a mentős a hálófülkében, a hegesztő a raktérben van.
A kormánynál az **E** gombbal szállsz fel: kinyílik a hangárkapu, a Lark megemelkedik, behúzza a lábait és kirepül. A repülés ugyanaz, mint a 7Q-val.
Visszafelé a Wyomingtól 700 méteren belül a **G** hozza be: a kapu elé áll, betolat és leszáll. A küldetés közben vár, a 7Q pedig a dokkban marad.
A kódja a `src/lark.blood`, a modelljei a `models/recipes/lark*.kit` és a `models/recipes/hangar.*.kit`.

## A repülő autó

A harmadik jármű a hangár tetején, a szabadban parkol. A W-03 hangár sarkában, a dokk felőli emelvényen áll a **LIFT P-1**: menj be, és nyomj **E**-t.
Odafent nincs levegő, ezért a kapitány a liftben szkafanderbe öltözik, és csak lefelé jövet veszi le. Mind a 48 embernek saját szkafandere van, a saját testalkatával, arcával és hajával, a sisak pedig átlátszó, lágyan csillanó üveggömb. A robotoknak és az androidoknak nem kell levegő, ők szkafander nélkül mennek ki.
Az autó bal első ajtajánál az **E** a beszállás és a felszállás. Csak a kapitány ül benne, az emberek végig szkafanderben, és odakint nem lehet kiszállni belőle.
A két nagy első kerék hajtja: kékes csóvájuk mindig a tolással ellentétes irányba csap ki, előre haladva hátra, tolatva és fékezve előre, emelkedve lefelé.
A Wyomingtól 700 méteren belül a **G** hozza haza: a tető fölé áll, és leereszkedik a helyére.
A modell a `models/car.3draft`, 1,4-szeres méretben, a saját felületeivel, se karton, se hajótest-textúra nincs rajta. A kódja a `src/car.blood`, a tető a `models/recipes/lot.kit`, a szkafanderek a `models/make-suits.mjs` (a `models/cast.json` alapján).
Képek róla: `./wyoming --car MAPPA`.

## Papír és karton

Melyik felület mikor milyen (a **B** gomb a papírt és a kartont kikapcsolja):

| Mit nézel | Honnan | Milyen |
| --- | --- | --- |
| a Wyoming és a 7Q belső terei | mindenhonnan | karton |
| a Lark belseje | mindenhonnan | karton |
| a Lark burkolata | mindenhonnan | kopott hajótest-textúra |
| a Wyoming és a 7Q burkolata | mindenhonnan | kopott hajótest-textúra |
| a tetőparkoló | mindenhonnan | kopott hajótest-textúra |
| a repülő autó, kívül és belül | mindenhonnan | a saját felületei a bloo3D-ray stúdiófényében: tükröződő króm, lekerekített lakk, vékony élvonalak |
| szereplők | belső terekben | papír |
| világűr, bolygók, sziklák | bárhonnan | se papír, se karton |

A Wyoming és a 7Q belső terei kartonból, a szereplők papírból készültnek látszanak. A papír rostjait a program maga rajzolja induláskor (`src/paper.blood`), képfájl nincs hozzá.
A színek maradnak, az elvágott falak tetején látszik a hullámkarton. A termek éleit tusvonal, a sarkokat árnyékolás (ambient occlusion) emeli ki, a szereplőkön nincs vonal.
Zene a kezdőképernyőn és repülés közben szól, a J gomb kapcsolja. A film narrátora egy játékban egyszer mondja el a mondatait, csak angolul. Hogy mi mikor szól, a `src/cues.blood` írja le.

A nyitott fedélzetek fölött pótfény világít. Az I gomb lekapcsolja, ekkor csak a lámpák égnek.
A világűr, a hajó és az állomás kívülről nem változik. A B gomb visszahozza az eredeti felületeket.

## Az égbolt

5149 égitest a Spider Paint `deepsky` modelljéből, a valódi helyén: 3239 csillag, 510 bolygó, hold és exobolygó, 1000 galaxis és 400 fekete lyuk, a Holdtól 33,8 milliárd fényévig.

**Holdak.** A Naprendszer mind a 460 ismert holdja a helyén van, a saját bolygója körül: ott, ahol 2026. november 14-én járt. Az **Enter** után a nevükkel keresheted őket, például `Europa`, `Titan` vagy `S/2020 S 44`.

- Helyzet és pálya: JPL Horizons. Kivétel a Daphnis: a pályája pontos, de a helye rajta csak 2018 januárjából ismert.
- Méret: 32 holdnak a mérete, 50-nek az alakja is mért. 377-nek csak a fényességéből becsülik a méretét, ezt a játék is kiírja, az S/2009 S 2 mérete pedig ismeretlen. Forrás: a JPL és a Wikipédia holdlistái.
- Felszín: a játék számolja. A nagyobbaké a képeiket követi (az Io vulkánjai, az Iapetus sötét oldala, a Mimas nagy krátere), a kráterek helye nem valódi. A becsült méretű holdak alakja és színe is kitalált.
A repülés a Spider Paint `vehicle: starship` módja: egy fokozat annál nagyobb sebesség, minél messzebb van a legközelebbi égitest, a cél előtt pedig a hajó magától fékez.
A Wyoming is ott van a helyén, valódi méretben, 2867 km-rel a Föld felett: bármikor visszarepülhetsz hozzá.
A távolságok pontosak. A fekete lyukak mérete jelképes, felnagyított.

Egyetlen szereplővel játszol: akit a 64 közül választasz, az a kinevezett kapitány.
Ilyenkor az eredeti kapitány veszi át a választott szereplő helyét, nevét és munkáját.
A játék angolul indul, a kezdőképernyő **HU** gombja magyarra váltja.
Ha a legénység leváltja, vége a játéknak, és új kapitánnyal kezdheted elölről.

## A hajótest textúrája

A hajó, az állomás és a drónok külső burkolatát a program maga gyártja induláskor (`src/hull.blood`), képfájl nincs hozzá.
Egyetlen kopott panellap készül, az illesztésnél is folytonosan ismétlődve: eltérő méretű lemezek, rácsok, zsilipfedelek, feliratjelek, korom, rozsda és lepattogzott festék.
Minden felület máshonnan vág ki belőle egy darabot, ahogy a [Texturing can be easy if you let it](https://www.youtube.com/watch?v=Oz2alwiACy0) című videóban.

```sh
./wyoming --hull 42                      # más lemezkiosztás, a szám tetszőleges
./wyoming --sheet lap.png --hull 42      # a lap mentése képként, 2048 × 2048
```

## Ami a kétdimenziós játékból megmaradt

- A 64 szereplő, mind saját névvel a világ minden tájáról (`called` a `data/story.json`-ban), a tizenkét lépéses küldetés, a 70 konfliktus és a háromügyes felderítési körök a wyomingi visszatéréssel.
- A fedélzeti politika: bizalom, tekintély, bizalmatlansági indítvány, leváltás.
- A szabad szöveges beszélgetés az előre megírt válaszokkal, a fedélzeti rádió, a magyar és az angol nyelv.

A Groq-párbeszéd kimaradt, a beszélgetés a helyi válaszokkal megy. Az állás itt sem mentődik.

## Mappák

| Hely | Mi van benne |
| --- | --- |
| `src/` | A játék: motor, világ, történet, felület, hang |
| `web/` | A böngészős változat hídja és építése |
| `models/*.3draft` | A modellek, 3Draft 3-as formátum |
| `models/recipes/*.kit` | Amiből az állomás, a hajó és a robotok készülnek |
| `models/cast.json`, `models/cast/` | A 48 ember és a 8 android, a bloo3D-ray karaktergenerátorának szavaival (`wear-pilot`, `wear-suit`, `wear-redneck` …), csontvázzal |
| `data/` | A felvett hangok (`sounds.bank`, a `make-sounds.py` készíti a `film/sound/` és a `data/sound/` fájljaiból), a történet (`story.json`), az égbolt (`deepsky.json`, a `make-deepsky.py` és utána a `make-moons.py` készíti), a holdak táblázata (`moons.csv`) és a betűk |

A modelleket a [bloo3D-ray](https://github.com/Pengeszikra/bloo3D-ray) `figures-and-kit` ága készíti. Újraépítésük:

```sh
BLOO3D=../bloo3D-ray/bloo3d-ray sh models/build.sh
node ../bloo3D-ray/editor/figure.mjs --cast models/cast.json models/cast --rig
```

A második parancs a bloo3D-ray karaktergenerátorát (`editor/figures`) futtatja Node alatt. A játéknak ehhez nincs köze, a kész fájlokat olvassa.

## Ellenőrzés

```sh
blood test                    # küldetéslánc, politika, minden hely gyalog elérhető
./wyoming --tour kepek        # végigjátssza a küldetést és két kört, közben képeket ment
```

## A film

`film/wyoming.film` egy angol nyelvű bemutatófilm forgatókönyve: 41 jelenet, kameraállásokkal, cselekvésekkel és feliratokkal. A játék maga játssza le, valódi mozgással és repüléssel, képkockánként.

```sh
sh film/record.sh             # felvétel és hangkeverés: film/out/wyoming-space-station.mp4
sh film/record.sh ki.mp4 mix  # csak a hangot keveri újra
```

A `sh film/short.sh` az álló, 40 másodperces „három nap Blood” Shortot készíti el (1080 × 1920): a jelenetei a `film/short.film`, a hangja a `film/short.sound`, a feliratai a `film/short.py` fájlban vannak.

A hang beosztása a `film/wyoming.sound`, a hangfájlok a `film/sound/` mappában vannak (narráció, zene és hanghatások: ElevenLabs). Kell hozzá ffmpeg, valamint Python a numpy csomaggal. Próbaképek egy-egy jelenetről: `./wyoming --film film/wyoming.film --stills 3 --into kepek --only bridge,windows`.

## English

A walkable 3D version of Five Percent Quest, written in Blood with SDL2 and OpenGL called directly, without JavaScript or C. Build with `blood build --release -o wyoming` and run `./wyoming` in this folder. You play one of the 64 characters, who is appointed captain; if the crew replaces them, the game is over and you pick a new one. Press L for English, V for the first person view, H for help.

## Licenc

MIT. A betűk: Barlow Condensed és Noto Sans CJK, SIL Open Font License (`data/font-OFL.txt`).
