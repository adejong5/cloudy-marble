[![Cloudy Marble: Earth from space, with day and cloud over the Americas and city lights over Europe and Africa](docs/images/header.jpg)](https://clouds.duotronic.dev)

# Cloudy Marble

A near-live map of cloud cover over the whole Earth, with real satellite passes over both poles.

- **Most of the globe:** NOAA's hourly GMGSI longwave infrared mosaic (GOES-18/19, Meteosat-9/10, Himawari-9).
- **Poles:** cloud mask and cloud-top temperature from the last 14 hours of NOAA-20 and NOAA-21 VIIRS passes. These work in polar night and over ice.
- **Surface reference:** NOAA OISST sea surface temperature, and the previous 10 days of the mosaic over land.
- **Ground:** cloud-free MODIS colour from the last few weeks, current snow and sea ice, and NASA's monthly Blue Marble (as packaged by [matteason](https://github.com/matteason/live-cloud-maps), CC0) where there is no recent clear view.

## Getting the map

The website, with a live globe, downloads and documentation, is https://clouds.duotronic.dev. Its source is in [`site/`](site).

The [`latest` release](../../releases/tag/latest) is rebuilt every 3 hours by `.github/workflows/refresh.yml`. GitHub's own schedule can run hours late or not at all, so [`timer/`](timer/) has a small Cloudflare Worker that can start the rebuilds on time. It needs a GitHub token.
Each size from 1024x512 to 8192x4096 (equirectangular) comes as `clouds.jpg`, `clouds-alpha.png` and `earth.jpg`.

Extra layers come as `{size}-{layer}-alpha.png` (transparent) and `{size}-{layer}-earth.jpg` (over the ground), up to 4096x2048, or 8192x4096 for clouds. `{size}-ground.jpg` is the ground alone.
[`layers.json`](https://clouds.duotronic.dev/images/layers.json) lists every layer in the current build with its source, time and sizes. `kind` says whether it was `measured`, comes from a forecast `model`, or was `calculated`.

Click a picture for the newest version at 2048x1024. The thumbnails are from 23 December 2026, and snow and sea ice are shown on a dimmed ground so they stand out.

| | Layer | What it shows | Source |
| --- | --- | --- | --- |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-earth.jpg"><img src="docs/images/layers/clouds.jpg" width="240" alt="Map of clouds"></a> | `clouds` | Infrared cloud cover, day and night, with real passes over the poles. Files keep the short names above | NOAA GMGSI, VIIRS |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-clouds-full-earth.jpg"><img src="docs/images/layers/clouds-full.jpg" width="240" alt="Map of clouds full"></a> | `clouds-full` | Infrared clouds plus daylight detail | NOAA GMGSI, VIIRS |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-clouds-daylight-earth.jpg"><img src="docs/images/layers/clouds-daylight.jpg" width="240" alt="Map of clouds daylight"></a> | `clouds-daylight` | Visible-light clouds, sunlit side only | NOAA GMGSI |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-day-night-earth.jpg"><img src="docs/images/layers/day-night.jpg" width="240" alt="Map of day night"></a> | `day-night` | Clouds and night shadow together | NOAA GMGSI, VIIRS, calculated |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-day-night-lights-earth.jpg"><img src="docs/images/layers/day-night-lights.jpg" width="240" alt="Map of day night lights"></a> | `day-night-lights` | Clouds, night shadow and city lights together | NOAA GMGSI, VIIRS, NASA Black Marble, calculated |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-water-vapour-earth.jpg"><img src="docs/images/layers/water-vapour.jpg" width="240" alt="Map of water vapour"></a> | `water-vapour` | High-level moisture and jet streams | NOAA GMGSI |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-rain-earth.jpg"><img src="docs/images/layers/rain.jpg" width="240" alt="Map of rain"></a> | `rain` | Rain and snowfall rate | NASA IMERG |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-dust-earth.jpg"><img src="docs/images/layers/dust.jpg" width="240" alt="Map of dust"></a> | `dust` | Desert dust in the air | NOAA GEFS-Aerosols (model) |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-smoke-earth.jpg"><img src="docs/images/layers/smoke.jpg" width="240" alt="Map of smoke"></a> | `smoke` | Smoke and soot in the air | NOAA GEFS-Aerosols (model) |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-haze-earth.jpg"><img src="docs/images/layers/haze.jpg" width="240" alt="Map of haze"></a> | `haze` | Sulphate haze from industry, shipping and volcanoes | NOAA GEFS-Aerosols (model) |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-sea-salt-earth.jpg"><img src="docs/images/layers/sea-salt.jpg" width="240" alt="Map of sea salt"></a> | `sea-salt` | Salt spray lifted by wind | NOAA GEFS-Aerosols (model) |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-pollution-earth.jpg"><img src="docs/images/layers/pollution.jpg" width="240" alt="Map of pollution"></a> | `pollution` | Fine particles (PM2.5) at ground level | NOAA GEFS-Aerosols (model) |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-no2-earth.jpg"><img src="docs/images/layers/no2.jpg" width="240" alt="Map of no2"></a> | `no2` | Nitrogen dioxide from traffic and industry | ESA Sentinel-5P |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-fires-earth.jpg"><img src="docs/images/layers/fires.jpg" width="240" alt="Map of fires"></a> | `fires` | Heat spots, last two days | VIIRS |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-snow-earth.jpg"><img src="docs/images/layers/snow.jpg" width="240" alt="Map of snow"></a> | `snow` | Snow on the ground | VIIRS |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-sea-ice-earth.jpg"><img src="docs/images/layers/sea-ice.jpg" width="240" alt="Map of sea ice"></a> | `sea-ice` | Share of the sea covered by ice | GHRSST MUR |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-sea-temperature-earth.jpg"><img src="docs/images/layers/sea-temperature.jpg" width="240" alt="Map of sea temperature"></a> | `sea-temperature` | Sea surface temperature | GHRSST MUR |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-city-lights-earth.jpg"><img src="docs/images/layers/city-lights.jpg" width="240" alt="Map of city lights"></a> | `city-lights` | Lights at night, up to 70 degrees north | NASA Black Marble |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-night-earth.jpg"><img src="docs/images/layers/night.jpg" width="240" alt="Map of night"></a> | `night` | Shadow of the night side | Calculated |
| <a href="https://github.com/adejong5/cloudy-marble/releases/download/latest/2048x1024-ground.jpg"><img src="docs/images/layers/ground.jpg" width="240" alt="Map of ground"></a> | `ground` | The ground alone, without any layer | MODIS, VIIRS, GHRSST MUR, Blue Marble |

[`status.json`](https://clouds.duotronic.dev/images/status.json) records the image times and how much of the map had to be filled in.
A build that is missing more than 1% of the globe is not published, so the previous map stays up.

## Running it yourself

    pip install -r requirements.txt
    ./run.sh cache out

The first run downloads about 14 hours of polar passes. Later runs only fetch what is new.

## Known limits

- The polar passes average about 2 hours behind the mosaic, and the oldest part can be about 10 hours behind. Fast clouds can look doubled there.
- Very cold winter ground, such as Siberia, can show as faint cloud outside the polar passes.

## License

MIT, see [LICENSE](LICENSE). The satellite data and base map have their own terms, listed in the [credits](https://clouds.duotronic.dev/docs/credits).
