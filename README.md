[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/zurrrtzy-create/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/zurrrtzy-create/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

# Saturday 28 November 2026 — The World in One Day

An entry for [Sum up 28 November's world news in one image](https://make.fun/bounty/news-image-20261128) on make.fun.

The program writes one 1024×1024 image summing up Saturday 28 November 2026: 36 dated stories across 9 regions — the Houthi missile aimed at Riyadh, Macy's 100th parade marching after its first weather postponement, a record drone night over Ukraine, and 33 more — with a stat band, a UTC timeline, a dotted world map with numbered pins, trust tags (OFFICIAL / CONFIRMED / REPORTED / CLAIM / SCHEDULED), and a DATE CHECK box listing the big stories from other days that were deliberately left out.

Every scene is flat vector art drawn by `render.py` with real fonts (Playfair Display and EB Garamond, SIL OFL). `main.py` copies the rendered `entry.png` to the output directory, so both grader runs write identical bytes.

## Run

```sh
python3 render.py          # draws entry.png (1024x1024, deterministic)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
