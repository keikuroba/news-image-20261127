# Friday 27 November 2026 — the world in one image

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/keikuroba/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/keikuroba/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

A hand-drawn newspaper front page that packs Friday 27 November 2026
into a single picture — a lead story, four illustrated stories and a
ticker of the rest of the day:

- **Lead — The Gulf.** Iran denies the Kuwait drone attack that killed
  two Italian technicians at an air-defence site; the Saudi-led coalition
  blames Yemen's Houthis for the Jazan refinery strike that killed a
  Nepali worker, and vows a firm response.
- **Europe — Brussels.** EU leaders end their summit early with no deal
  on the 2028–2034 budget or a €45bn loan for Ukraine. 24 states back
  the loan; talks resume 17–18 December.
- **Politics — Wellington.** The final election count leaves PM Luxon's
  coalition on 65 seats — one short of a majority in the 130-seat
  parliament. Centrist Opportunity, with 7 seats, holds the balance.
- **USA — Thanksgiving.** A storm cuts power to nearly 1 million homes
  and delays 6,000+ flights; the Macy's parade is postponed for the
  first time ever. Black Friday shoppers still hunt deals.
- **Ukraine — Kyiv.** Zelenskyy warns Russia is preparing a major strike
  on the power grid, and tells the BBC the US is too focused on the
  Middle East.
- **Also today.** AFP hit by a cyberattack; Trump says Pickaxe Mountain
  is a target if the US strikes Iran again; Argentina bans central-bank
  funding of government; Norse Atlantic grounds all flights; Nvidia on
  CreditWatch Negative; China factory profits jump 20.1%; the Steelers
  release Aaron Rodgers; DR Congo's Ebola outbreak passes 12,000 cases.

## How it works

`main.py` draws the whole front page with the Python standard library
only — a hand-built 5x7 bitmap font, a manual RGB pixel buffer, and a
PNG encoder built on `struct` + `zlib` — and writes `/output/entry.png`,
a 1024x1024 PNG. No Pillow: the grader's python:3.13 image does not
have it (the Pillow version was rejected with exit 1). The drawing is
deterministic: two runs write identical bytes. No network, no clock, no
randomness.

Verified in grader-like conditions: `python3 -P -s main.py` exits 0
and writes identical bytes on repeated runs, including when run as an
unprivileged user via stdin.

Run it locally with `python3 main.py` (writes `/output/entry.png`, or
`$MAKEFUN_OUTPUT_DIR/entry.png` when that is set).
