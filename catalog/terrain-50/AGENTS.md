# AGENTS.md: terrain-50

Data: `https://data.source.coop/portolan-mirrors/os-opendata/terrain-50/terrain-50.tif`, one float32 COG in British National Grid (EPSG:27700), 50 m cells, heights in metres above Ordnance Datum Newlyn (EPSG:5701). Read the [catalog guide](../AGENTS.md) first.

## Reading it

The COG is 13,200 by 24,600 cells with internal overviews, so a point or window read through HTTP range requests touches only the tiles it needs. The summit cell of Ben Nevis:

```bash
gdallocationinfo -valonly -geoloc /vsicurl/https://data.source.coop/portolan-mirrors/os-opendata/terrain-50/terrain-50.tif 216675 771275
# 1345.09997558594, that is 1345.1 m, the highest value in the grid
```

Coordinates are eastings and northings in metres. To query with longitude and latitude, transform first (`gdaltransform -s_srs EPSG:4326 -t_srs EPSG:27700`), or add `-wgs84` to `gdallocationinfo`.

## Quirks that produce silently wrong answers

- **Sea is not nodata.** -9999 marks only cells outside every OS tile. Sea cells inside a tile hold the heights OS gives them, mostly 0, so a mean over a coastal window includes sea. Mask with a coastline (for example [boundary-line](../boundary-line/AGENTS.md) `high_water` or `country_region`) when that matters.
- **Some inland cells are far below sea level.** 1,120 cells are below -10 m in version 2026-07; the lowest, -134.9 m, is inland at easting 451175, northing 296375, and -134.0 m occurs near 456125, 315275. OS does not explain these values, so check such cells against another source before you use them. The query prints -134.899993896484:

```bash
gdallocationinfo -valonly -geoloc /vsicurl/https://data.source.coop/portolan-mirrors/os-opendata/terrain-50/terrain-50.tif 451175 296375
```

- OS: "OS Terrain 50 grid data has been verified to be 4m RMSE." Do not read sub-metre differences as real.
- OS: "Most areas will record a height relative to Ordnance Survey Newlyn Datum. For a small number of offshore islands, a local datum has been used."
- The two `overview-*.tif` assets are pictures in Web Mercator for maps: `overview-relief.tif` is RGBA (four bands), `overview-hillshade.tif` one 8-bit greyscale band. Their pixels are display values, not heights.

## Provenance

`tools/build_product.py` in the [source repository](https://github.com/portolan-mirrors/os-opendata): every ASCII grid tile in `terr50_gagg_gb.zip`, mosaicked with `gdalbuildvrt` and written as one COG with values unchanged.
