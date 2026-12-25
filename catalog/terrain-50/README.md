# OS Terrain 50

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/terrain-50/collection.json) · [Source repository](https://github.com/portolan-mirrors/os-opendata) · [Report a problem](https://github.com/portolan-mirrors/os-opendata/issues) · [Hosting page](https://source.coop/portolan-mirrors/os-opendata)

License: [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Attribution, from OS's `licence.txt` in the download, with OS's "Contains OS data" prefix: **Contains OS data © Crown copyright and database right 2026.**

[Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data) OS Terrain 50, version 2026-07: a 50 m digital terrain model of Great Britain, as one cloud-optimised GeoTIFF. Mirrored from the [OS Downloads API](https://api.os.uk/downloads/v1/products/Terrain50) as one COG, values unchanged, under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Read the [agent guide](AGENTS.md) before you query.

## What the data describes

OS Terrain 50 is "a lower-resolution DTM product, designed for landscape visualisation and analysis over large areas" and its grid is "A grid of heighted points with regular 50m post spacing" ([overview](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-terrain-50/os-terrain-50-overview)). Heights are bare-earth heights in metres above Ordnance Datum Newlyn (EPSG:5701), "given to the nearest 0.1m". OS ships the grid as 10 km ASCII tiles, each in its own zip; this mirror mosaics every tile into one float32 COG in British National Grid, with the tiles' values unchanged.

## Version

OS version **2026-07**, published on the OS download service on 2026-07-01 (`os:version` and `os:release_date` in [collection.json](collection.json)). OS: "This product is updated annually in July." ([source](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-terrain-50)). The mirror checks the OS Downloads API every day; see [How this mirror stays current](https://github.com/portolan-mirrors/os-opendata#how-this-mirror-stays-current).

## Contents

One float32 COG of 13,200 by 24,600 cells at 50 m, from 2,858 OS tiles. Heights range from -134.9 m to 1345.1 m (statistics embedded in the COG).


## Quick start

```bash
# The height of the cell at the summit of Ben Nevis (British National Grid metres),
# read through HTTP range requests. Prints 1345.09997558594: 1345.1 m stored as float32.
gdallocationinfo -valonly -geoloc /vsicurl/https://data.source.coop/portolan-mirrors/os-opendata/terrain-50/terrain-50.tif 216675 771275
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md). Related collections: [OS Open Rivers](../open-rivers/README.md), [OS Open Zoomstack](../open-zoomstack/README.md).

## Map styles

| Style | Title | What it shows |
|---|---|---|
| `relief` (default) | Elevation colour relief | Colour relief of OS Terrain 50 from the RGBA overview COG (overview-relief.tif, about 76 m in Web Mercator): blue at or below 0 m, greens to browns up to 900 m, greys and white to 1,345 m. Needs maplibre-cog-protocol for cog:// sources. |
| `hillshade` | Hillshade | Multidirectional hillshade of OS Terrain 50 from the overview COG (overview-hillshade.tif). Needs maplibre-cog-protocol for cog:// sources. |

## Known limitations

- "OS Terrain 50 grid data has been verified to be 4m RMSE." ([OS](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-terrain-50/os-terrain-50-overview))
- "In places, there may be small edges present or a difference in feature modelling between new and older content. There will also be small tile edges in tidal areas due to local tidal differences." ([OS](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-terrain-50/os-terrain-50-overview/source-data))
- "Most areas will record a height relative to Ordnance Survey Newlyn Datum. For a small number of offshore islands, a local datum has been used." ([OS](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-terrain-50/os-terrain-50-overview/source-data))
- Cells outside every OS tile (open sea) are nodata, -9999. Sea cells inside a tile keep the value OS gives them; they are not nodata.
- The OS Terrain 50 contours, a separate GeoPackage download, are not part of this mirror; get them from the [OS Downloads API](https://api.os.uk/downloads/v1/products/Terrain50/downloads).
- The `licence.txt` in this product's zip reads only "© Crown copyright and database right 2026."; the attribution here prefixes "Contains OS data", the wording of OS's general statement.

## Provenance

- Producer: [Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data). Source: the [OS Downloads API](https://api.os.uk/downloads/v1/products/Terrain50) (ASCII Grid and GML (Grid), GB).
- Processing: Downloaded `terr50_gagg_gb.zip` (version 2026-07) from the [OS Downloads API](https://api.os.uk/downloads/v1/products/Terrain50) and checked it against the API's md5 `feba9008db55cdcb5c5e5b7896e3428b`. Mosaicked the 2,858 ASCII grid tiles with `gdalbuildvrt` (read as Float32, EPSG:27700, -9999 where no tile covers a cell) and wrote one COG with `gdal_translate` (DEFLATE, floating-point predictor, 512 px blocks, average overviews, embedded statistics). Values are unchanged. The two overview COGs are `gdalwarp` to EPSG:3857 at about 76 m (average resampling), then `gdaldem color-relief` and `gdaldem hillshade -multidirectional -z 2`.
- Host: Portolan Mirrors (nissim@radiant.earth), built from the [source repository](https://github.com/portolan-mirrors/os-opendata).
