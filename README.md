# Cloudy Marble

A near-live map of cloud cover over the whole Earth, with real satellite passes over both poles.

- **Most of the globe:** NOAA's hourly GMGSI longwave infrared mosaic (GOES-18/19, Meteosat-9/10, Himawari-9).
- **Poles:** cloud mask and cloud-top temperature from the last 14 hours of NOAA-20 and NOAA-21 VIIRS passes. These work in polar night and over ice.
- **Surface reference:** NOAA OISST sea surface temperature, and the previous 10 days of the mosaic over land.
- **Ground:** cloud-free MODIS colour from the last few weeks, current snow and sea ice, and NASA's monthly Blue Marble (as packaged by [matteason](https://github.com/matteason/live-cloud-maps), CC0) where there is no recent clear view.

## Getting the map

The website, with a live globe, downloads and documentation, is https://clouds.duotronic.dev. Its source is in [`site/`](site).

The [`latest` release](../../releases/tag/latest) is rebuilt every 3 hours by `.github/workflows/refresh.yml`.
Each size from 1024x512 to 8192x4096 (equirectangular) comes as `clouds.jpg`, `clouds-alpha.png` and `earth.jpg`.

Extra layers come as `{size}-{layer}-alpha.png` (transparent) and `{size}-{layer}-earth.jpg` (over the ground), up to 4096x2048, or 8192x4096 for clouds. `{size}-ground.jpg` is the ground alone.
`layers.json` lists every layer in the current build with its source, time and sizes. `kind` says whether it was `measured`, comes from a forecast `model`, or was `calculated`.

| Layer | What it shows | Source |
| --- | --- | --- |
| `clouds-full` | Infrared clouds plus daylight detail | NOAA GMGSI, VIIRS |
| `clouds-daylight` | Visible-light clouds, sunlit side only | NOAA GMGSI |
| `water-vapour` | High-level moisture and jet streams | NOAA GMGSI |
| `rain` | Rain and snowfall rate | NASA IMERG |
| `dust`, `smoke`, `haze`, `sea-salt` | Particles in the air, by type | NOAA GEFS-Aerosols (model) |
| `pollution` | Fine particles (PM2.5) at ground level | NOAA GEFS-Aerosols (model) |
| `no2` | Nitrogen dioxide from traffic and industry | ESA Sentinel-5P |
| `fires` | Heat spots, last two days | VIIRS |
| `snow`, `sea-ice`, `sea-temperature` | Surface conditions | VIIRS, GHRSST MUR |
| `city-lights` | Lights at night | NASA Black Marble |
| `night` | Shadow of the night side | Calculated |
| `day-night` | Clouds and night shadow together | As above |
| `day-night-lights` | Clouds, night shadow and city lights together | As above |

`status.json` records the image times and how much of the map had to be filled in.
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
