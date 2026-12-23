---
title: Known limits
description: Where the cloud map can be wrong, and why.
---

# Known limits

## The poles are older than the rest

Polar passes average about two hours behind the main image, and the oldest wedge can be about ten hours behind. A fast-moving cloud can look doubled or smeared there. [Live status](/docs/status) gives the figures for the current map.

## Very cold ground can look like cloud

Infrared finds cloud by its cold. In deep winter, places such as Siberia can be as cold as the cloud above them and show up as a faint haze. The polar passes don't have this problem, so it stops where they take over.

## Low cloud is faint

Fog and low cloud are nearly as warm as the ground beneath, so they appear dimmer than they would to your eye, or not at all.

## Brightness isn't thickness

White means cold and probably cloudy. High, thin cloud can look brighter than thick, low cloud.

## The largest size is finer than the data

At 8192 × 4096, one pixel is about 4.9 km at the equator, while the mosaic resolves about 8 km. The largest map is smoother, not sharper, than its source there.

## Not every layer is as fresh as the clouds

Some sources update once a day, and dust, smoke, haze, sea salt and fine particles are forecasts rather than observations. If a source is down, its layer disappears until it is back. [Layers](/docs/layers) says which is which.

## A refresh can be late

If a source is down or a build fails its checks, the previous map stays up. Always read the time from [`status.json`](/docs/status) rather than assuming the map is from the last three hours.
