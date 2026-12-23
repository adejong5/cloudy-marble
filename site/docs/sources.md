---
title: Satellites and data
description: The seven satellites and four public datasets behind the map, and what each is used for.
---

# Satellites and data

Everything comes from public archives that need no account or key.

## The satellites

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

The Earth beneath the clouds in `earth.jpg` is NASA's Blue Marble: Next Generation, served by [GIBS](https://www.earthdata.nasa.gov/gibs).
