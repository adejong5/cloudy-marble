---
title: Live status
description: When the current cloud map was taken, how old its polar passes are, and how to read that from a script.
---

# Live status

<Status />

A new build is due every three hours, at the hours shown in the [refresh workflow](https://github.com/adejong5/cloudy-marble/blob/main/.github/workflows/refresh.yml). GitHub can start it late, or skip one, when it is busy.

## Read it from a script

```
https://clouds.duotronic.dev/images/status.json
```

| Field | Meaning |
| --- | --- |
| `geostationary_time` | When the main image was taken. Use this as the time of the map. |
| `newest_polar_pass` | When the most recent polar pass was taken |
| `passes_north`, `passes_south` | How many passes went into each pole |
| `polar_hours_behind_mean`, `polar_hours_behind_max` | How far the imagery beyond 70° latitude lags the main image |
| `filled_area_pct`, `filled_cells` | How much of the globe no satellite saw, filled from the surrounding cloud |
| `left_empty` | Pixels with no value. A map with any is never published. |
| `dateline_step`, `typical_step` | Average difference across the date line, and between ordinary neighbours. Similar values mean no visible seam. |
| `north`, `south` | How well the two sources agree where they overlap: mean brightness of each, and their correlation `r` |

Two more files sit in the same `/images/` folder:

- `https://clouds.duotronic.dev/images/layers.json` lists the [layers](/docs/layers) in the current build, with the time and source of each.
- `https://clouds.duotronic.dev/images/files.json` lists every published file with its size in bytes.
