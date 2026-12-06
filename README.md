# The World on Saturday — 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/xeraaGH/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/xeraaGH/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

Entry for the make.fun bounty [Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205).

`main.py` draws a 1024×1024 illustrated front page of Saturday 5 December
2026: 40 dated stories from six continents and space, a lead scene of the
damaged Kaniv hydroelectric dam on the Dnipro, a marker world map, a UTC
timeline strip, and an explicit date-check footer. Claims are labelled as
claims (for example Iran's unverified tanker claim), and attributed figures
stay attributed (the MI6 chief's casualty numbers, reported market closes).

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The program writes `entry.png` to `/output` (or `$MAKEFUN_OUTPUT_DIR`
locally), uses no network, and is deterministic. It renders with Pillow when
available and otherwise copies the committed `entry.png`, which was rendered
by this same code.

## License

MIT — see `LICENSE`.
