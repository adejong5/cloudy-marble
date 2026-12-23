---
title: Layers
description: Every layer on Cloudy Marble, what it shows, where it comes from, and whether it was measured or forecast.
---

# Layers

Each layer comes twice: transparent, to lay over your own map, and over [real ground](/docs/sources#the-ground). Open any of them on the [map](/map) or get the files from [Download](/download).

::: warning Some layers are forecasts
Dust, smoke, sulphate haze, sea salt and fine particle pollution come from a NOAA computer model. They show what the model expected for that hour, not what a satellite saw. Don't use them for health decisions.
:::

## Clouds

| Layer | What it shows | Source |
| --- | --- | --- |
| [Clouds](/map) | Infrared cloud cover, day and night. The main map. | NOAA GMGSI and VIIRS |
| [Clouds with daylight detail](/map?layer=clouds-full) | The main map plus small, low clouds seen in visible light on the sunlit side | NOAA GMGSI and VIIRS |
| [Daylight clouds](/map?layer=clouds-daylight) | Visible light only, so the night side is empty | NOAA GMGSI |

## Weather

| Layer | What it shows | Source |
| --- | --- | --- |
| [Water vapour](/map?layer=water-vapour) | Moisture high in the atmosphere, which traces the jet streams. Stops near 70° latitude. | NOAA GMGSI |
| [Rain and snowfall](/map?layer=rain) | How hard it is raining or snowing | NASA GPM IMERG |

## In the air

| Layer | What it shows | Kind | Source |
| --- | --- | --- | --- |
| [Dust](/map?layer=dust) | Desert dust | Forecast | NOAA GEFS-Aerosols |
| [Smoke](/map?layer=smoke) | Smoke and soot from fires and fuel | Forecast | NOAA GEFS-Aerosols |
| [Sulphate haze](/map?layer=haze) | Haze from industry, shipping and volcanoes | Forecast | NOAA GEFS-Aerosols |
| [Sea salt](/map?layer=sea-salt) | Spray lifted by strong winds | Forecast | NOAA GEFS-Aerosols |
| [Fine particles](/map?layer=pollution) | PM2.5 at ground level, dust included | Forecast | NOAA GEFS-Aerosols |
| [Nitrogen dioxide](/map?layer=no2) | Pollution from traffic, power stations and industry. Needs daylight, so the polar night is empty. | Measured | ESA Sentinel-5P |

Stronger colour means more of it. Fine particles follow the US air quality bands:

| Colour | PM2.5, µg/m³ |
| --- | --- |
| <i class="swatch" style="background:rgb(255,225,60)"></i>Yellow | From 9 |
| <i class="swatch" style="background:rgb(255,150,30)"></i>Orange | From 35.5 |
| <i class="swatch" style="background:rgb(235,50,40)"></i>Red | From 55.5 |
| <i class="swatch" style="background:rgb(145,60,150)"></i>Purple | From 125.5 |
| <i class="swatch" style="background:rgb(110,0,35)"></i>Maroon | From 225.5 |

## Land and sea

| Layer | What it shows | Source |
| --- | --- | --- |
| [Snow cover](/map?layer=snow) | Newest clear daytime view from the last 8 days. Fades out towards the polar night. | NOAA-20/21 VIIRS |
| [Sea ice](/map?layer=sea-ice) | Share of the sea covered by ice | GHRSST MUR |
| [Sea temperature](/map?layer=sea-temperature) | Temperature of the sea surface | GHRSST MUR |
| [Fires](/map?layer=fires) | Heat spots from the last two days: wildfires, farm burning, gas flares and volcanoes | NOAA-20/21 VIIRS |

Sea temperature runs from purple at −2 °C through blue at 5 °C, green at 20 °C and yellow at 25 °C to dark red at 33 °C.

## Day and night

| Layer | What it shows | Source |
| --- | --- | --- |
| [City lights](/map?layer=city-lights) | Lights at night, over darkened ground | NASA Black Marble |
| [Day and night](/map?layer=day-night) | The clouds with the night side in shadow | The clouds, and the sun's position |
| [Day, night and city lights](/map?layer=day-night-lights) | The same, with lights showing on the night side | The clouds, the sun's position and NASA Black Marble |
| [Night shadow](/map?layer=night) | The night side at the time of the map | Calculated from the sun's position |

The globe on the [home page](/) puts the same things together itself. Its clouds float about 50 km above the ground, roughly 4 times the height of real storm tops, so that you can see them stand clear of it.

## Sizes and times

The three cloud layers and the two day and night layers go up to 8192 × 4096, and the others to 4096 × 2048. Many sources are coarser than that, so the largest files can look soft. The forecast fields, for example, have one value every 0.25°, or about 28 km at the equator.

Layers update at different rates, and some only once a day. The map shows each one's time. For scripts, `https://clouds.duotronic.dev/images/layers.json` lists each layer in the current build:

| Field | Meaning |
| --- | --- |
| `id`, `title`, `description` | What it is |
| `kind` | `measured`, `model` (a forecast) or `calculated` |
| `time` | When it applies, as a day or an exact time |
| `source` | Who made the data |
| `sizes` | Which sizes exist |
| `alpha`, `earth` | File names, to use as `/images/{size}/{file}` |

A layer whose source is down is missing from the list until the source is back.
