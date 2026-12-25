# OS Open Zoomstack

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/collection.json) · [Source repository](https://github.com/portolan-mirrors/os-opendata) · [Report a problem](https://github.com/portolan-mirrors/os-opendata/issues) · [Hosting page](https://source.coop/portolan-mirrors/os-opendata)

License: [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Attribution, OS's general statement with the release year (the download has no `licence.txt`): **Contains OS data © Crown copyright and database right 2026.**

[Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data) OS Open Zoomstack, version 2026-12: OS's single basemap of Great Britain, from national level down to street detail, as GeoParquet layers and the vector tiles OS ships. Mirrored from the [OS Downloads API](https://api.os.uk/downloads/v1/products/OpenZoomstack) as one GeoParquet item per GeoPackage layer, with PMTiles, values unchanged, under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Read the [agent guide](AGENTS.md) before you query.

## What the data describes

OS describes Open Zoomstack as "A comprehensive basemap of Great Britain showing coverage from national level right down to street detail." The GeoPackage has 21 layers: roads at three levels (local, regional, national), buildings at two (local and district), rail and stations, water as areas and lines, woodland, greenspace, foreshore, urban areas, national parks, contours, electricity transmission lines, sites, names, airports, boundaries and the land outline ([list of layers](https://docs.os.uk/os-downloads/products/maps-and-imagery-portfolio/os-open-zoomstack/os-open-zoomstack-technical-specification/list-of-layers)). The vector tiles OS publishes beside it hold 18 layers with partly different names (one `roads` and one `buildings` layer, and `sea`, which OS marks "Vector Tiles only", where the GeoPackage has `land`); this mirror serves those tiles unchanged as PMTiles, so the styles here use the tile layer names.

## Version

OS version **2026-12**, published on the OS download service on 2026-12-01 (`os:version` and `os:release_date` in [collection.json](collection.json)). OS: "This product is updated every six months in June and December." ([source](https://docs.os.uk/os-downloads/products/maps-and-imagery-portfolio/os-open-zoomstack)). The mirror checks the OS Downloads API every day; see [How this mirror stays current](https://github.com/portolan-mirrors/os-opendata#how-this-mirror-stays-current).

## Contents

One item per GeoPackage table. Each item's `table:columns` describes its columns.

| Layer | Geometry | Rows | GeoParquet |
|---|---|---|---|
| [`airports`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/airports/airports.json) | Point | 44 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/airports/airports.parquet` |
| [`boundaries`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/boundaries/boundaries.json) | LineString | 29 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/boundaries/boundaries.parquet` |
| [`contours`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/contours/contours.json) | LineString | 984,647 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/contours/contours.parquet` |
| [`district_buildings`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/district_buildings/district_buildings.json) | Polygon | 2,792,573 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/district_buildings/district_buildings.parquet` |
| [`etl`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/etl/etl.json) | LineString | 3,416 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/etl/etl.parquet` |
| [`foreshore`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/foreshore/foreshore.json) | Polygon | 35,723 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/foreshore/foreshore.parquet` |
| [`greenspace`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/greenspace/greenspace.json) | Polygon | 182,023 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/greenspace/greenspace.parquet` |
| [`land`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/land/land.json) | Polygon | 47,699 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/land/land.parquet` |
| [`local_buildings`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/local_buildings/local_buildings.json) | Polygon | 15,267,189 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/local_buildings/local_buildings.parquet` |
| [`names`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/names/names.json) | Point | 681,950 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/names/names.parquet` |
| [`national_parks`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/national_parks/national_parks.json) | Polygon | 39 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/national_parks/national_parks.parquet` |
| [`rail`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/rail/rail.json) | LineString | 115,421 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/rail/rail.parquet` |
| [`railway_stations`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/railway_stations/railway_stations.json) | Point | 3,576 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/railway_stations/railway_stations.parquet` |
| [`roads_local`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/roads_local/roads_local.json) | LineString | 3,294,272 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/roads_local/roads_local.parquet` |
| [`roads_national`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/roads_national/roads_national.json) | LineString | 123,480 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/roads_national/roads_national.parquet` |
| [`roads_regional`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/roads_regional/roads_regional.json) | LineString | 349,899 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/roads_regional/roads_regional.parquet` |
| [`sites`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/sites/sites.json) | MultiPolygon | 37,926 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/sites/sites.parquet` |
| [`surfacewater`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/surfacewater/surfacewater.json) | Polygon | 532,580 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/surfacewater/surfacewater.parquet` |
| [`urban_areas`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/urban_areas/urban_areas.json) | Polygon | 5,600 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/urban_areas/urban_areas.parquet` |
| [`waterlines`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/waterlines/waterlines.json) | LineString | 2,551,158 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/waterlines/waterlines.parquet` |
| [`woodland`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/woodland/woodland.json) | Polygon | 1,324,414 | `https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/woodland/woodland.parquet` |

## Columns

### `airports`

| Column | Type | Meaning |
|---|---|---|
| `id` | int64 | Feature number in this layer of OS's GeoPackage. OS does not document it, so do not rely on it across releases. |
| `name` | string | Name of the feature. |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

### `boundaries`, `greenspace`, `rail`, `sites`, `surfacewater`, `urban_areas`, `waterlines`, `woodland`

| Column | Type | Meaning |
|---|---|---|
| `id` | int64 | Feature number in this layer of OS's GeoPackage. OS does not document it, so do not rely on it across releases. |
| `type` | string | Feature type as OS classifies it in this layer. OS publishes no code list for it; the layer is described on the [list of layers](https://docs.os.uk/os-downloads/products/maps-and-imagery-portfolio/os-open-zoomstack/os-open-zoomstack-technical-specification/list-of-layers) page. |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

### `contours`

| Column | Type | Meaning |
|---|---|---|
| `id` | int64 | Feature number in this layer of OS's GeoPackage. OS does not document it, so do not rely on it across releases. |
| `type` | string | Feature type as OS classifies it in this layer. OS publishes no code list for it; the layer is described on the [list of layers](https://docs.os.uk/os-downloads/products/maps-and-imagery-portfolio/os-open-zoomstack/os-open-zoomstack-technical-specification/list-of-layers) page. |
| `height` | float64 | Contour height in metres. |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

### `district_buildings`, `etl`, `foreshore`, `land`, `national_parks`

| Column | Type | Meaning |
|---|---|---|
| `id` | int64 | Feature number in this layer of OS's GeoPackage. OS does not document it, so do not rely on it across releases. |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

### `local_buildings`

| Column | Type | Meaning |
|---|---|---|
| `id` | int64 | Feature number in this layer of OS's GeoPackage. OS does not document it, so do not rely on it across releases. |
| `uuid` | string | Building identifier. OS: "The identifier will not be persistent between product versions". |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

### `names`

| Column | Type | Meaning |
|---|---|---|
| `id` | int64 | Feature number in this layer of OS's GeoPackage. OS does not document it, so do not rely on it across releases. |
| `type` | string | Feature type as OS classifies it in this layer. OS publishes no code list for it; the layer is described on the [list of layers](https://docs.os.uk/os-downloads/products/maps-and-imagery-portfolio/os-open-zoomstack/os-open-zoomstack-technical-specification/list-of-layers) page. |
| `name1` | string | Name of the feature. |
| `name1language` | string | Language of name1, where the name has more than one language. |
| `name2` | string | Second-language name of the feature, where there is one. |
| `name2language` | string | Language of name2. |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

### `railway_stations`

| Column | Type | Meaning |
|---|---|---|
| `id` | int64 | Feature number in this layer of OS's GeoPackage. OS does not document it, so do not rely on it across releases. |
| `type` | string | Feature type as OS classifies it in this layer. OS publishes no code list for it; the layer is described on the [list of layers](https://docs.os.uk/os-downloads/products/maps-and-imagery-portfolio/os-open-zoomstack/os-open-zoomstack-technical-specification/list-of-layers) page. |
| `name` | string | Name of the feature. |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

### `roads_local`, `roads_national`, `roads_regional`

| Column | Type | Meaning |
|---|---|---|
| `id` | int64 | Feature number in this layer of OS's GeoPackage. OS does not document it, so do not rely on it across releases. |
| `type` | string | Feature type as OS classifies it in this layer. OS publishes no code list for it; the layer is described on the [list of layers](https://docs.os.uk/os-downloads/products/maps-and-imagery-portfolio/os-open-zoomstack/os-open-zoomstack-technical-specification/list-of-layers) page. |
| `name` | string | Name of the feature. |
| `number` | string | Road number, for example A30. |
| `level` | int32 | Integer OS gives roads for drawing order; OS does not define its values. |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

## Quick start

```sql
INSTALL spatial; LOAD spatial;
SELECT "id", "name"
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/airports/airports.parquet')
LIMIT 5;
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md). Related collections: [OS Open Roads](../open-roads/README.md), [OS Open Names](../open-names/README.md), [OS Open Rivers](../open-rivers/README.md).

## Map styles

| Style | Title | What it shows |
|---|---|---|
| `basemap` (default) | OS Open Zoomstack basemap | A general basemap over the vector tiles OS ships: land, national parks, urban areas, greenspace filled by type (the legend), woodland, water, buildings, rail, roads, boundaries and settlement names. |
| `roads` | Road network emphasis | The same basemap with roads drawn wider from low zoom, coloured by the tiles' road type, for reading the network. |

## Known limitations

- "Geometry within OS Open Zoomstack has been generalised from Ordnance Survey large-scale data." ([OS](https://docs.os.uk/os-downloads/products/maps-and-imagery-portfolio/os-open-zoomstack/os-open-zoomstack-overview/product-details))
- "The local buildings have a unique identifier which can be used to style features distinctly. The identifier will not be persistent between product versions and therefore there will be no change history information for a feature." ([OS](https://docs.os.uk/os-downloads/products/maps-and-imagery-portfolio/os-open-zoomstack/os-open-zoomstack-technical-specification/list-of-layers))
- "They contain a different number of layers (21 for GeoPackage, 18 for Vector Tiles)" ([OS](https://docs.os.uk/os-downloads/products/maps-and-imagery-portfolio/os-open-zoomstack/os-open-zoomstack-technical-specification))
- OS publishes no definitions for the Zoomstack attributes, only names and types; the column descriptions here say what the values are, measured from the data.
- OS's Zoomstack zip holds only the GeoPackage, with no licence.txt; the attribution is OS's general statement, "Contains OS data © Crown copyright and database right (year)", with the release year.
- With 21 layers the collection lists 21 items, one over rashid's 20-child grouping threshold (PTL-CAT-001). The layers are OS's own; they are not regrouped.

## Provenance

- Producer: [Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data). Source: the [OS Downloads API](https://api.os.uk/downloads/v1/products/OpenZoomstack) (GeoPackage, GB).
- Processing: Downloaded `OS_Open_Zoomstack.zip` (version 2026-12) from the [OS Downloads API](https://api.os.uk/downloads/v1/products/OpenZoomstack) and checked it against the API's md5 `85728f7a0d1c59944ba68e36a91dd33a`. Read each GeoPackage table with DuckDB `ST_Read` and kept every column except the GeoPackage's internal `fid`. Wrote Hilbert-sorted GeoParquet 1.1 in the source CRS (EPSG:27700) with a `bbox` covering column with gpio 1.8.0. Each file's row count is checked against the source feature count. The PMTiles are OS's own vector tiles (`OS_Open_Zoomstack.mbtiles`), converted unchanged with `tile-join`.
- Host: Portolan Mirrors (nissim@radiant.earth), built from the [source repository](https://github.com/portolan-mirrors/os-opendata).
