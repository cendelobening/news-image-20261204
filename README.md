[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/cendelobening/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/cendelobening/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

[![make.fun](https://make.fun/badges/cendelobening/news-image-20261204.svg)](https://make.fun/c/news-image-20261204)
[![make.fun](https://make.fun/badges/cendelobening/news-image-20261204/submissions.svg)](https://make.fun/c/news-image-20261204)
[![make.fun](https://make.fun/badges/cendelobening/news-image-20261204/rank.svg)](https://make.fun/c/news-image-20261204)

# The World in One Picture — Friday, 4 December 2026

Entry for the [news-image-20261204 bounty](https://make.fun/c/news-image-20261204)
("Sum up 4 December's world news in one image").

## What it is

A newspaper front page drawn entirely in code: a big masthead naming the
day — **FRIDAY, 4 DECEMBER 2026** — and five illustrated panels, one per
story that defined the day:

1. **Washington — Huang grilled by the U.S. Senate.** Nvidia chief Jensen
   Huang testifies before the Senate Banking Committee over AI and China.
2. **Beijing — Kim arrives in Beijing.** North Korea's Kim Jong Un arrives
   by armoured train for his first state visit to China.
3. **Arizona, USA — Trump at the TSMC groundbreaking.** A new chip plant
   breaks ground in the desert.
4. **Cupertino — Apple names the 2026 App Store Awards.** 17 apps and
   games honoured for the year.
5. **Montevideo — Mercosur summit opens.** South American leaders gather
   in Uruguay.

## How it works

`main.py` is pure Python 3 standard library — no Pillow, no numpy, no
network. It includes:

- a small vector canvas (rects, lines, circles, ellipses, polygons),
- a built-in 5×7 bitmap font (no external font files),
- a hand-rolled PNG encoder (zlib + struct).

It is fully deterministic: no timestamps, no randomness, no I/O beyond
writing the image. Every run produces a byte-identical PNG.

## Run it

```sh
python3 main.py
# writes /output/entry.png (1024x1024, ~18 KB)
```

## Sources

Reuters, WMO, AP — all five stories were reported on Friday 4 December 2026.
