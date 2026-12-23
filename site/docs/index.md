---
title: How it works
description: How Cloudy Marble turns seven satellites into one cloud map of the whole Earth.
---

# How it works

Cloudy Marble is one picture of the clouds over the entire Earth, rebuilt every three hours. The middle of the map comes from five satellites parked over the equator. The top and bottom come from two more that fly over the poles.

## Why the poles are hard

A geostationary satellite sits 35,786 km above the equator and turns with the Earth, so it watches the same side all day. That is ideal for weather, but it sees high latitudes at a steep slant and the poles not at all. The global mosaic we start from stops at about 72.7° north and south.

Maps built only on those satellites have to invent the rest. A common way is to mirror the clouds from just below the edge, which leaves a starburst at each pole.

NOAA-20 and NOAA-21 solve it. They circle the Earth from pole to pole in about 101 minutes, so each one crosses both polar regions around 14 times a day. Together, their last 14 hours of passes cover everything the other five miss.

## Five steps, every three hours

1. **Collect.** Download the newest hourly infrared mosaic, the same hour from the ten days before it, and the last 14 hours of polar passes.
2. **Find the clouds.** Clouds are colder than the ground or sea beneath them. In the mosaic, each point is compared with its own recent clear-sky temperature. The polar passes already carry a cloud probability, which works in the dark and over ice.
3. **Blend.** Match the brightness of the two sources where they overlap, then fade from one to the other between 55° and 65° latitude. [More on the seams](/docs/blending).
4. **Add the ground and the other layers.** Lay the clouds over [recent real ground](/docs/sources#the-ground), then build dust, rain, sea ice and [the rest](/docs/layers).
5. **Check and publish.** If more than 1% of the cloud map had to be filled in, or any pixel is empty, the new map is thrown away and the previous one stays up.

## What it isn't

It is a picture for looking at, rendering and mapping. It isn't a forecast or a measurement of cloud cover, and it shouldn't be used for safety decisions such as flying or sailing. [Known limits](/docs/limits) lists where it goes wrong.
