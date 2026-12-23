---
title: Blending the seams
description: How the geostationary mosaic and the polar passes are joined without visible edges or gaps.
---

# Blending the seams

Two kinds of satellite see the same cloud at different angles, times and temperatures. Put side by side, they show a hard line. This is how the line is removed.

## One brightness scale

Between 53° and 64° latitude, both sources see the same clouds. The build compares the full range of brightness in that band, for each hemisphere, and remaps the polar passes so that a faint cloud in one is equally faint in the other.

## A gradual handover

![Chart: the geostationary share falls smoothly from all at 55 degrees to none at 65 degrees while the polar share rises to replace it](/handover.svg)

Below 55° the map is all geostationary. Above 65° it is all polar. In between, one fades out as the other fades in.

The handover also depends on age. Where the newest polar pass is several hours old, the band slides up to 6° towards the pole, because a current view at a slant beats a sharp view of where the clouds used to be.

## Pass over pass

Each polar pass is a strip, and strips overlap. The newest always goes on top, and every strip fades out at its edges so that its outline doesn't show.

## Closing the gaps

Small holes are what the eye catches first, so each kind is handled:

- **Pinholes between scan lines** are filled from the pixels around them.
- **The date line**, where the map's left and right edges meet, is padded on both sides before anything is resized. Each build compares the step across it with the step between ordinary neighbouring pixels.
- **Dropouts**, where no satellite saw a spot, are filled from the surrounding cloud and counted. [Live status](/docs/status) shows how much of the current map that was.
- **Coastlines and ice edges** are where the 25 km sea temperature grid could show as blocks. It is smoothed and faded out before it reaches them.
