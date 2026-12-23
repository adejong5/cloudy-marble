---
title: Download
description: The latest global cloud map in four sizes, on black, transparent, or over ground. Same address every time.
aside: false
sidebar: false
pageClass: wide-page
---

# Download

The newest map, in every size. The addresses never change, and the files behind them are replaced every three hours.

<Downloads />

## Which file to pick

| File | What it is | Good for |
| --- | --- | --- |
| `clouds.jpg` | White clouds on black | Masks, bump maps, screen blending |
| `clouds-alpha.png` | White clouds with real transparency | Laying over your own Earth |
| `earth.jpg` | Clouds over NASA's Blue Marble | Wallpapers, a finished globe texture |

All of them are [equirectangular](https://en.wikipedia.org/wiki/Equirectangular_projection): 180° W is the left edge, 180° E the right, the North Pole is the top row and the South Pole the bottom. They wrap around a sphere without a gap.

## Link straight to it

```
https://clouds.duotronic.dev/images/{size}/{file}
```

For example, the largest transparent map:

```
https://clouds.duotronic.dev/images/8192x4096/clouds-alpha.png
```

If you already use Matt Eason's [live cloud maps](https://github.com/matteason/live-cloud-maps), these three files have the same names and sizes. Change `clouds.matteason.co.uk` to `clouds.duotronic.dev` and keep the rest of the address.

Fetch each file at most once every three hours. See [Recipes](/docs/use) for working examples, and [Credits and terms](/docs/credits) before you publish something made with it.
