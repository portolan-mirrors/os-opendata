# AGENTS.md: open-zoomstack

Data: one GeoParquet per GeoPackage layer, `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/<layer>/<layer>.parquet` (EPSG:27700, `bbox` covering column), and OS's own vector tiles as `open-zoomstack.pmtiles`. The 21 layers are the collection's items, also listed in `items.parquet`. Read the [catalog guide](../AGENTS.md) first.

## What it is

OS describes Open Zoomstack as "A comprehensive basemap of Great Britain showing coverage from national level right down to street detail." It is made for drawing maps, and its geometry is simplified: OS: "Geometry within OS Open Zoomstack has been generalised from Ordnance Survey large-scale data." For analysis of roads, rivers, names or greenspace, use the dedicated collections ([open-roads](../open-roads/AGENTS.md), [open-rivers](../open-rivers/AGENTS.md), [open-names](../open-names/AGENTS.md), [open-greenspace](../open-greenspace/AGENTS.md)), which have OS's full attributes and network topology.

## Layers and columns

Rows per layer in version 2026-12 range from 29 (`boundaries`) and 39 (`national_parks`) to 15,267,189 (`local_buildings`). Every layer has `id`. `district_buildings`, `etl`, `foreshore`, `land` and `national_parks` have nothing else; `airports` has `name`; `boundaries`, `greenspace`, `rail`, `sites`, `surfacewater`, `urban_areas`, `waterlines` and `woodland` have `type`; `railway_stations` has `type` and `name`; `roads_*` have `type`, `name`, `number` and `level`; `names` has `type`, `name1`, `name1language`, `name2` and `name2language`; `contours` has `type` and `height` (10 m to 1,340 m); and `local_buildings` has `uuid`. OS publishes no code lists for `type`. The build report in the source repository (`tools/reports/open-zoomstack.json`) counts its values for `greenspace`, `surfacewater`, `woodland` and the three road layers; for any other layer, list them with `SELECT type, count(*) ... GROUP BY 1`. Roads by type in the local layer:

```sql
SELECT type, count(*) AS links
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/roads_local/roads_local.parquet')
GROUP BY 1 ORDER BY links DESC;
```

## Quirks that produce silently wrong answers

- **The tiles and the GeoPackage have different layers.** OS: "They contain a different number of layers (21 for GeoPackage, 18 for Vector Tiles)". The PMTiles has one `roads` layer and one `buildings` layer where the GeoPackage has `roads_local`, `roads_regional`, `roads_national`, `local_buildings` and `district_buildings`; it spells `greenspaces` and `railwaystations`; and it has `sea` (OS: "Vector Tiles only") where the GeoPackage has `land` ("GeoPackage only"). Use the tile layer names in a style and the GeoParquet names in SQL.
- **Building ids are not stable.** OS: "The identifier will not be persistent between product versions and therefore there will be no change history information for a feature." `uuid` is unique within a release (15,267,189 of 15,267,189 in 2026-12), not across releases.
- `id` is the row number of OS's GeoPackage table and is not documented.
- There is no `licence.txt` in the Zoomstack download; the attribution is OS's general statement.

## Recipes

Contour lines above 1,000 m, with their total length in km:

```sql
INSTALL spatial; LOAD spatial;
SET enable_progress_bar = false;
SELECT height, count(*) AS lines, round(sum(ST_Length(geometry)) / 1000, 1) AS km
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/contours/contours.parquet')
WHERE height >= 1000
GROUP BY 1 ORDER BY 1;
```

## Provenance

`tools/build_product.py` in the [source repository](https://github.com/portolan-mirrors/os-opendata): each table of `OS_Open_Zoomstack.gpkg` converted to GeoParquet with every column kept except the GeoPackage `fid`, and `OS_Open_Zoomstack.mbtiles` converted unchanged to PMTiles with `tile-join`.
