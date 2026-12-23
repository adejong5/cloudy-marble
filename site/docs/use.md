---
title: Recipes
description: Working examples for using the live cloud map in Three.js, Leaflet, Blender, QGIS and scripts.
---

# Recipes

Pick the smallest size that looks right. The 2048 × 1024 map suits most web pages, and phones may refuse to load 8192 × 4096.

## Three.js

A cloud shell slightly larger than your Earth:

```js
import * as THREE from 'three'

const clouds = new THREE.TextureLoader().load(
  'https://clouds.duotronic.dev/images/4096x2048/clouds.jpg'
)

const shell = new THREE.Mesh(
  new THREE.SphereGeometry(1.01, 128, 64),
  new THREE.MeshStandardMaterial({ color: 'white', alphaMap: clouds, transparent: true, depthWrite: false })
)
scene.add(shell)
```

`alphaMap` reads the brightness of `clouds.jpg`, which is a much smaller download than the PNG.

## Leaflet

The files are in plain latitude and longitude, so the map needs `EPSG4326`. In the default web projection the clouds would be in the wrong place.

```js
const map = L.map('map', { crs: L.CRS.EPSG4326 }).setView([30, 0], 2)

L.imageOverlay(
  'https://clouds.duotronic.dev/images/4096x2048/clouds-alpha.png',
  [[-90, -180], [90, 180]]
).addTo(map)
```

## Blender

1. Add a UV sphere at 1.01 times the size of your Earth, and shade it smooth.
2. Give it a material with an **Image Texture** node set to `clouds.jpg`, with its colour space set to **Non-Color**.
3. Connect the texture's **Color** to **Alpha** on the Principled BSDF, and set the base colour to white.

## QGIS and GDAL

The images carry no location data. This adds it:

```sh
gdal_translate -a_srs EPSG:4326 -a_ullr -180 90 180 -90 clouds.jpg clouds.tif
```

Then drag `clouds.tif` into QGIS.

## A script that only downloads new maps

`status.json` is tiny and sits in the same `/images/` folder as the maps, so check it first:

```sh
#!/bin/sh
site=https://clouds.duotronic.dev/images
curl -fsS "$site/status.json" -o status.new || exit 1
cmp -s status.new status.json && exit 0        # nothing new
curl -fsS "$site/8192x4096/earth.jpg" -o earth.new || exit 1
mv earth.new earth.jpg && mv status.new status.json
```

Run it from cron once an hour for a desktop wallpaper that keeps up with the weather.

## Python

```python
from io import BytesIO
from urllib.request import urlopen
from PIL import Image

url = "https://clouds.duotronic.dev/images/2048x1024/clouds.jpg"
clouds = Image.open(BytesIO(urlopen(url).read()))

def brightness(lat, lon):
    """0 is clear, 255 is the brightest cloud."""
    x = int((lon + 180) / 360 * clouds.width) % clouds.width
    y = min(int((90 - lat) / 180 * clouds.height), clouds.height - 1)
    return clouds.getpixel((x, y))

print(brightness(51.5, -0.1))
```
