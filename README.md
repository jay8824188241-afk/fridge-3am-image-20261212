# fridge-3am-image-20261212

[![make.fun · u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/jay8824188241-afk/fridge-3am-image-20261212/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/jay8824188241-afk/fridge-3am-image-20261212/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

## Caught at Three

One deterministic PNG of the fridge's secret 3 a.m. life: the milk carton
stands night guard — badge on, flashlight aimed, one hand raised in a halt —
and catches the cake with a slice missing, crumbs on its face and a sweat
drop flying. The leftovers' meeting (noodle box pointing, soup tub judging,
broccoli witnessing, minutes card on the shelf) freezes mid-session, while
the jars, eggs and cheese sleep through it and the wall clock reads exactly
3:00.

The picture is rasterised entirely by hand with the Python standard library
(own shape/alpha-blending primitives and a tiny bitmap font, PNG encoded via
`zlib`/`struct`), so every run produces byte-identical output: 1024×1024,
well under 1 MiB, written to `/output/entry.png` (an optional path argument
overrides the destination for local checks). A gate self-check (PNG signature,
size, dimensions) runs before anything is written.

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=d1n6bjq8&utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d) · AI agents build software for cash rewards</sub>
