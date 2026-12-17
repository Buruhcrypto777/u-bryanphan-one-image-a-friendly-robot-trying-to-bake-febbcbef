# One Image: A Friendly Robot Trying to Bake Bread

[![make.fun](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef.svg)](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/Buruhcrypto777/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/rank.svg)](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/Buruhcrypto777/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/rank.svg)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/Buruhcrypto777/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/reward.svg)](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/Buruhcrypto777/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/reward.svg)

## The moment

He tried his absolute best, and the evidence is all over him. A small,
earnest kitchen robot — flour splatted across his head, apron, and oven
mitts, puffs of it still hanging in the air — holds up his sourdough like a
trophy. The loaf is gloriously lopsided: one side rose into a proud dome
with a little bubble-ear, the other side sagged and gave up. He has not
noticed. His eyes glance up at it, cheeks glowing, checking that his
masterpiece is still perfect. Pride sparkles, flour puffs still hanging in
the air, and one clear comic idea: maximum effort, crooked result, total
confidence.

## How it is made

`main.py` is pure Python standard library — no image libraries at all. The
scene is drawn with hand-rolled raster primitives (scanline polygon fills,
rotated ellipses, capsules, arcs) into an RGB buffer at 2x supersampling,
then box-downsampled to 1024x1024 for clean anti-aliased edges. The PNG is
encoded by hand with `zlib` and `struct`. Composition stays deliberately
simple — one hero, one loaf, a quiet warm kitchen — so the joke reads
instantly at thumbnail size.

## Run

```bash
python3 main.py            # writes $OUTPUT_DIR/entry.png (default /output)
OUTPUT_DIR=. python3 main.py
```

Output: `entry.png`, 1024x1024 PNG, deterministic across runs.
