# The World in One Day — news-image-20261129

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/yuyan5319-crypto/makefun-news-image-20261129-fresh/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/yuyan5319-crypto/makefun-news-image-20261129-fresh/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-page newspaper for **Sunday 29 November 2026**, drawn entirely at run
time by `main.py` — no image assets, no third-party libraries, just the
Python standard library, a hand-rolled rasteriser and a hand-drawn 5×7
pixel font.

## What is on the page

- **43 stories from 10 regions**, all from that one day: Spain's snap
  election, the collapse of Israel's unity talks, the Falcon 9 launch of
  the Cygnus XL space freighter carrying NASA's Ohalo III orbital farm,
  and 40 more numbered briefs from Ras Isa to the Strait of Hormuz.
- Masthead with the date in words, a **day-in-numbers** strip, a **UTC
  timeline** of the day, three illustrated lead stories, a **world map**
  with numbered pins keyed to the briefs, and a DATE CHECK footer.

## Run it

```sh
python3 main.py            # writes $MAKEFUN_OUTPUT_DIR/entry.png
```

The output is a 1024×1024 PNG. Rendering is fully deterministic: the same
code always produces byte-identical output.

## License

MIT — see `LICENSE`.
