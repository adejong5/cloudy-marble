# Cloudy Marble

A near-live map of cloud cover over the whole Earth, with real satellite passes over both poles.

- **Most of the globe:** NOAA's hourly GMGSI longwave infrared mosaic (GOES-18/19, Meteosat-9/10, Himawari-9).
- **Poles:** cloud mask and cloud-top temperature from the last 14 hours of NOAA-20 and NOAA-21 VIIRS passes. These work in polar night and over ice.
- **Surface reference:** NOAA OISST sea surface temperature, and the previous 10 days of the mosaic over land.
- **Base map:** NASA Blue Marble.

## Getting the map

The [`latest` release](../../releases/tag/latest) is rebuilt every 3 hours by `.github/workflows/refresh.yml`.
Each size from 1024x512 to 8192x4096 (equirectangular) comes as `clouds.jpg`, `clouds-alpha.png` and `earth.jpg`.
`status.json` records the image times and how much of the map had to be filled in.
A build that is missing more than 1% of the globe is not published, so the previous map stays up.

## Running it yourself

    pip install -r requirements.txt
    ./run.sh cache out

The first run downloads about 14 hours of polar passes. Later runs only fetch what is new.

## Known limits

- The polar passes average about 2 hours behind the mosaic, and the oldest part can be about 10 hours behind. Fast clouds can look doubled there.
- Very cold winter ground, such as Siberia, can show as faint cloud outside the polar passes.
