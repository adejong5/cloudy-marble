---
title: Run it yourself
description: Build the cloud map on your own computer, or fork the repository and let GitHub do it.
---

# Run it yourself

The pipeline is a few hundred lines of Python and needs no keys.

## On your computer

You need Python 3.12 or later.

```sh
git clone https://github.com/adejong5/cloudy-marble
cd cloudy-marble
pip install -r requirements.txt
bash run.sh cache out
```

The first run is the slowest, because it downloads 14 hours of polar passes. Later runs only fetch what is new. The maps appear in `out/`, one folder per size.

## On GitHub

Fork the repository and enable Actions. The **Refresh cloud map** workflow builds the map every three hours and attaches the files to a release named `latest`. The **Publish site** workflow then puts them on this website.

## The files

| File | Job |
| --- | --- |
| `fetch.py` | Downloads the newest inputs from NOAA and NASA |
| `build.py` | Finds the clouds, blends the sources, checks and saves the map |
| `layers.py` | Builds the ground and every extra layer. If a source is down, the rest still build. |
| `common.py` | Code the others share |
| `run.sh` | One full refresh. Replaces the old map only if the new one passes. |
| `site/` | This website |
