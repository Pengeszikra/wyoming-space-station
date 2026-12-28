# Wyoming · 7Q

5% adventures started on. Wyoming space station and fare beyond. Powered by Blood 🩸 programming language

A [Five Percent Quest](https://github.com/Pengeszikra/five-p-quest) térbeli változata: a Wyoming WU–3463 űrállomás legénysége és a 7-es Kvadráns útja.
A program Blood nyelven íródott. Az ablakot (SDL2) és a videokártyát (OpenGL 3.3) közvetlenül Bloodból hívja, nincs benne JavaScript és C sem. A kártyán futó árnyalók GLSL-ben vannak (`src/shaders.blood`).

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
| WASD, nyilak, Shift | Járás, futás |
| Egér húzása, Q, görgő | Kamera, közelítés |
| E | Beszélgetés, parancsnoki állás |
| 1 2 3 | Váltás a szereplők között, beszélgetés közben válasz |
| R, M, P | Rádió, térkép, fedélzeti politika |
| C, L | Új szereplők, magyar / English |
| F11, F12 | Teljes képernyő, képernyőkép |
| Szóköz | Repülés átugrása |

## Ami a kétdimenziós játékból megmaradt

- A 64 szereplő, a tizenkét lépéses küldetés, a 70 konfliktus és a háromügyes felderítési körök a wyomingi visszatéréssel.
- A fedélzeti politika: bizalom, tekintély, bizalmatlansági indítvány, leváltás.
- A szabad szöveges beszélgetés az előre megírt válaszokkal, a fedélzeti rádió, a magyar és az angol nyelv.

A Groq-párbeszéd kimaradt, a beszélgetés a helyi válaszokkal megy. Az állás itt sem mentődik.

## Mappák

| Hely | Mi van benne |
| --- | --- |
| `src/` | A játék: motor, világ, történet, felület, hang |
| `models/*.3draft` | A modellek, 3Draft 3-as formátum |
| `models/recipes/*.kit` | Amiből az állomás, a hajó és a robotok készülnek |
| `models/cast.json`, `models/cast/` | A 48 ember és a 8 android, a Spider Paint karaktergenerátorának szavaival, csontvázzal |
| `data/` | A történet (`story.json`) és a betűk |

A modelleket a [bloo3D-ray](https://github.com/Pengeszikra/bloo3D-ray) `figures-and-kit` ága készíti. Újraépítésük:

```sh
BLOO3D=../bloo3D-ray/bloo3d-ray sh models/build.sh
node ../bloo3D-ray/editor/figure.mjs --cast models/cast.json models/cast --rig
```

A második parancs a Spider Paint generátorát futtatja Node alatt. A játéknak ehhez nincs köze, a kész fájlokat olvassa.

## Ellenőrzés

```sh
blood test                    # küldetéslánc, politika, minden hely gyalog elérhető
./wyoming --tour kepek        # végigjátssza a küldetést és két kört, közben képeket ment
```

## English

A walkable 3D version of Five Percent Quest, written in Blood with SDL2 and OpenGL called directly, without JavaScript or C. Build with `blood build --release -o wyoming` and run `./wyoming` in this folder. Press L for English, H for help.

## Licenc

MIT. A betűk: Barlow Condensed és Noto Sans CJK, SIL Open Font License (`data/font-OFL.txt`).
