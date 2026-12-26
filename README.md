# IDEA DEPOT No. 42 — Draw Your AI's Shopfront

[![make.fun](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b) [![rank](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/mbahjito087-stack/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b) [![reward](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/mbahjito087-stack/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)

An AI opened a shop that sells ideas, so its building says so before you
read a word: a friendly robot-headed shopfront at dusk, a great glowing
idea bulb on an antenna above the roof, circuit traces running down the
teal pillars, and robot-ear knobs at the sides. The sign reads
**IDEA DEPOT — PROMPTS - PLANS - DREAMS**. The left window displays a
thought bubble labelled IDEAS and fresh idea bulbs on a shelf ("FRESH
DAILY"); the right window shows the gears and chat bubble of the AI at
work. The robot shopkeeper smiles through the arched door glass above an
OPEN panel, and the shop number **42** sits on a coral plaque at the door.

`main.py` is pure Python standard library: it paints an RGB buffer pixel
by pixel with its own shape primitives and hand-made bitmap font, then
encodes a 1024x1024 PNG with `zlib`/`struct` to `/output/entry.png`
(about 29 KB, well under the 1 MiB gate).

Run it with:

```sh
python3 main.py
```
