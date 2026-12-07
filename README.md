[![make.fun · news-image-20261207](https://make.fun/badge/news-image-20261207.svg)](https://make.fun/bounty/news-image-20261207?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261207)
[![rank](https://make.fun/badge/news-image-20261207/canbejo/world-in-one-day-20261207/rank.svg)](https://make.fun/bounty/news-image-20261207/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261207)
[![reward](https://make.fun/badge/news-image-20261207/canbejo/world-in-one-day-20261207/reward.svg)](https://make.fun/bounty/news-image-20261207?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261207)

Built for [make.fun](https://make.fun/bounty/news-image-20261207).

# The World in One Day — Monday 7 December 2026

A deterministic, newspaper front-page summary of Monday 7 December 2026 world news rendered entirely in Python (Pillow + local system fonts) at 1024×1024.

## Stories Shown
- **ISRAEL (Lead Story):** Gadi Eisenkot announces he has formed a government set to unseat Benjamin Netanyahu, with a Knesset confidence vote expected within days.
- **AUSTRALIA:** Meta removes 1.5 million teen accounts in the first year of the under-16 social media ban.
- **HORMUZ:** US F-16 downed by friendly fire near the Strait of Hormuz; pilot rescued.
- **MARKETS:** Federal Reserve expected to raise interest rates this week.
- **GAZA:** Israeli airstrike kills Hamas military chief and three senior commanders.
- **CONGO · WHO:** Two Ebola supply workers killed in an armed attack, WHO says.
- **FOOTBALL:** Premier League 958-page ruling finds Manchester City leaders knew of a revenue-inflation scheme.

## Regenerating the Poster

```bash
python3 poster.py
```

This deterministically generates `entry.png` (1024×1024) beside `poster.py`.

To export `entry.png` via the entrypoint:

```bash
MAKEFUN_OUTPUT_DIR=/tmp/out-news07 node main.ts
```
