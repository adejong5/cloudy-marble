---
title: Satellites and data
description: The satellites and public datasets behind the cloud map and its ground, and what each is used for.
---

# Satellites and data

Everything comes from public archives that need no account or key.

## The satellites behind the clouds

| Satellite | Run by | Position | Covers |
| --- | --- | --- | --- |
| GOES-18 | NOAA | 137.2° W | Pacific and western Americas |
| GOES-19 | NOAA | 75° W | Americas and western Atlantic |
| Meteosat-10 | EUMETSAT | 0° | Europe and Africa |
| Meteosat-9 | EUMETSAT | 45.5° E | Indian Ocean |
| Himawari-9 | JMA | 140.7° E | Asia and Oceania |
| NOAA-20 | NOAA | Polar orbit | Both poles |
| NOAA-21 | NOAA | Polar orbit | Both poles |

## The global mosaic

NOAA's [Global Mosaic of Geostationary Satellite Imagery](https://registry.opendata.aws/noaa-gmgsi) (GMGSI) stitches the five geostationary satellites together every hour. We use its longwave infrared channel, which sees heat rather than light and so works the same by day and night. It has a resolution of about 8 km, and each hour appears roughly 35 minutes later.

## The polar passes

The VIIRS instrument on NOAA-20 and NOAA-21 scans a strip about 3,000 km wide. We use two of NOAA's products from it: the cloud mask, which gives the probability that each spot is cloudy, and the cloud-top temperature. Visible light would be useless over the Arctic in winter, when the sun doesn't rise.

## Telling cloud from surface

- **Over land,** the surface temperature is estimated from the same hour on the ten previous days.
- **Over open water,** it comes from NOAA's daily [OISST](https://www.ncei.noaa.gov/products/optimum-interpolation-sst) sea surface temperature. Without it, low cloud that sits in one place for days would be mistaken for the sea.

## The ground

The Earth beneath the clouds is as real as we can make it:

1. **Land** uses the newest cloud-free view from the last 33 days of NASA's MODIS daily colour maps.
2. **Snow and sea ice** come from current daily maps.
3. **Everything else,** including the sea and places with no recent clear view, uses NASA's Blue Marble picture for the current month.

So the ground changes with the seasons. It is also published alone, as `ground.jpg`.

## Everything else

The [other layers](/docs/layers) each name their own source. Most arrive through NASA's [Global Imagery Browse Services](https://www.earthdata.nasa.gov/gibs).
