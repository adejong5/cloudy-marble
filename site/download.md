---
title: Download
description: The latest global cloud map and every other layer, transparent or over real ground. Same address every time.
aside: false
sidebar: false
pageClass: wide-page
---

# Download

The newest map of every layer, in every size. The addresses never change, and the files behind them are replaced every three hours.

<Downloads all />

## Which file to pick

| File | What it is | Good for |
| --- | --- | --- |
| `clouds.jpg` | White clouds on black | Masks, bump maps, screen blending |
| `clouds-alpha.png` | White clouds with real transparency | Laying over your own Earth |
| `earth.jpg` | Clouds over real, recent ground | Wallpapers, a finished globe texture |

All of them are [equirectangular](https://en.wikipedia.org/wiki/Equirectangular_projection): 180° W is the left edge, 180° E the right, the North Pole is the top row and the South Pole the bottom. They wrap around a sphere without a gap.

The other [layers](/docs/layers) come as `{layer}-alpha.png` and `{layer}-earth.jpg`, such as `dust-alpha.png`. `ground.jpg` is the ground alone.

## Link straight to it

```
https://clouds.duotronic.dev/images/{size}/{file}
```

For example, the largest transparent map:

```
https://clouds.duotronic.dev/images/8192x4096/clouds-alpha.png
```

If you already use Matt Eason's [live cloud maps](https://github.com/matteason/live-cloud-maps), the three cloud files above have the same names and sizes. Change `clouds.matteason.co.uk` to `clouds.duotronic.dev` and keep the rest of the address.

Three small JSON files describe the maps. They are in `/images/` too, not at the top of the site:

| File | What it says |
| --- | --- |
| `https://clouds.duotronic.dev/images/status.json` | [When the current map was taken](/docs/status) |
| `https://clouds.duotronic.dev/images/layers.json` | [The time and source of each layer](/docs/layers#sizes-and-times) |
| `https://clouds.duotronic.dev/images/files.json` | Every published file and its size |

Fetch each image at most once every three hours. See [Recipes](/docs/use) for working examples, and [Credits and terms](/docs/credits) before you publish something made with it.
