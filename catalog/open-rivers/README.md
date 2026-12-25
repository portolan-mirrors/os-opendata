# OS Open Rivers

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-rivers/collection.json) · [Source repository](https://github.com/portolan-mirrors/os-opendata) · [Report a problem](https://github.com/portolan-mirrors/os-opendata/issues) · [Hosting page](https://source.coop/portolan-mirrors/os-opendata)

License: [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Attribution, from OS's `licence.txt` in the download: **Contains OS data © Crown Copyright and database rights 2026.**

[Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data) OS Open Rivers, version 2026-10: the watercourse network of Great Britain as links and nodes. Mirrored from the [OS Downloads API](https://api.os.uk/downloads/v1/products/OpenRivers) as one GeoParquet item per GeoPackage layer, with PMTiles, values unchanged, under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Read the [agent guide](AGENTS.md) before you query.

## What the data describes

OS describes Open Rivers as "An open dataset of the high-level view of watercourse in Great Britain" (OS Downloads API product record). `watercourse_link` lines run between `hydro_node` points in the direction of flow; the nodes mark sources, junctions and outlets. "The nominal usage scale is 1:25 000, with a recommended viewing scale range of 1:15 000 to 1:30 000" ([overview](https://docs.os.uk/os-downloads/products/water-portfolio/os-open-rivers/os-open-rivers-overview)).

## Version

OS version **2026-10**, published on the OS download service on 2026-10-27 (`os:version` and `os:release_date` in [collection.json](collection.json)). OS: "This product is updated every six months in April and October." ([source](https://docs.os.uk/os-downloads/products/water-portfolio/os-open-rivers)). The mirror checks the OS Downloads API every day; see [How this mirror stays current](https://github.com/portolan-mirrors/os-opendata#how-this-mirror-stays-current).

## Contents

One item per GeoPackage table. Each item's `table:columns` describes its columns.

| Layer | Geometry | Rows | GeoParquet |
|---|---|---|---|
| [`hydro_node`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-rivers/hydro_node/hydro_node.json) | Point | 198,460 | `https://data.source.coop/portolan-mirrors/os-opendata/open-rivers/hydro_node/hydro_node.parquet` |
| [`watercourse_link`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-rivers/watercourse_link/watercourse_link.json) | LineString | 193,722 | `https://data.source.coop/portolan-mirrors/os-opendata/open-rivers/watercourse_link/watercourse_link.parquet` |

## Columns

### `hydro_node`

| Column | Type | Meaning |
|---|---|---|
| `id` | string | Unique identifier. For HydroNode this is a GUID, which is not persistent. ([OS definition](https://docs.os.uk/os-downloads/products/water-portfolio/os-open-rivers/os-open-rivers-technical-specification/feature-types/hydronode)) |
| `hydro_node_category` | string | Nature of the HydroNode. Values: `junction`: A split in the network to indicate where three or more watercourses meet at the same level, for example, confluences or bifurcations.; `outlet`: The end terminal of a set of one or more interconnected links that does not have any downstream flow, for example, sinks or the point where a river enters the sea.; `source`: The start terminal of a set of one or more interconnected links that has downstream flow, for example, springs or collects. ([OS definition](https://docs.os.uk/os-downloads/products/water-portfolio/os-open-rivers/os-open-rivers-technical-specification/feature-types/hydronode)) |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

### `watercourse_link`

| Column | Type | Meaning |
|---|---|---|
| `id` | string | Unique identifier. For WatercourseLink this is a GUID, which is not persistent. ([OS definition](https://docs.os.uk/os-downloads/products/water-portfolio/os-open-rivers/os-open-rivers-technical-specification/feature-types/watercourselink)) |
| `flow_direction` | string | Direction of water flow in the segment relative to digitisation of segment geometry. Values: `both directions` (no rows in this release): In both directions.; `in direction`: In the direction of the link.; `in opposite direction`: In the opposite direction of the link. ([OS definition](https://docs.os.uk/os-downloads/products/water-portfolio/os-open-rivers/os-open-rivers-technical-specification/feature-types/watercourselink)) |
| `length` | float64 | Length of network segment. ([OS definition](https://docs.os.uk/os-downloads/products/water-portfolio/os-open-rivers/os-open-rivers-technical-specification/feature-types/watercourselink)) |
| `fictitious` | string | Indicator that the centreline geometry of the link is a straight line with no intermediate control points – unless the straight line represents the geography in the resolution of the data set appropriately. ([OS definition](https://docs.os.uk/os-downloads/products/water-portfolio/os-open-rivers/os-open-rivers-technical-specification/feature-types/watercourselink)) |
| `form` | string | Classification of the type of watercourse that is formed by the WatercourseLink. Values: `canal`: A manmade watercourse originally created for inland navigation.; `inlandRiver`: A river or stream that is not influenced by normal tidal action.; `lake`: A large area of non-tidal water without an obvious flow that is enclosed by land.; `tidalRiver`: Tidal river or stream (that is, below Normal Tidal Limit). ([OS definition](https://docs.os.uk/os-downloads/products/water-portfolio/os-open-rivers/os-open-rivers-technical-specification/feature-types/watercourselink)) |
| `watercourse_name` | string | Recognised name assigned to the watercourse. ([OS definition](https://docs.os.uk/os-downloads/products/water-portfolio/os-open-rivers/os-open-rivers-technical-specification/feature-types/watercourselink)) |
| `watercourse_name_alternative` | string | An alternative name of the main watercourse the link is part of. Note 1: The language used to define the name shall also be provided as a three-digit ISO 639-2 code ('eng', 'cym' 'gla'). ([OS definition](https://docs.os.uk/os-downloads/products/water-portfolio/os-open-rivers/os-open-rivers-technical-specification/feature-types/watercourselink)) |
| `start_node` | string | The HydroNode coincident with the first vertex for this WatercourseLink. ([OS definition](https://docs.os.uk/os-downloads/products/water-portfolio/os-open-rivers/os-open-rivers-technical-specification/feature-types/watercourselink)) |
| `end_node` | string | The HydroNode coincident with the last vertex for this WatercourseLink. On very rare occasions, the end HydroNode may be the same instance as the start HydroNode. ([OS definition](https://docs.os.uk/os-downloads/products/water-portfolio/os-open-rivers/os-open-rivers-technical-specification/feature-types/watercourselink)) |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

## Quick start

```sql
INSTALL spatial; LOAD spatial;
SELECT "id", "hydro_node_category"
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-rivers/hydro_node/hydro_node.parquet')
LIMIT 5;
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md). Related collections: [OS Terrain 50](../terrain-50/README.md), [OS Open Zoomstack](../open-zoomstack/README.md).

## Map styles

| Style | Title | What it shows |
|---|---|---|
| `watercourse-form` (default) | Watercourses by form | Watercourse links coloured by form (inlandRiver, tidalRiver, lake, canal). Lines carry no legend in the data browser. |
| `hydro-nodes` | Hydro nodes by category | Hydro nodes (from zoom 10) coloured by hydro_node_category over light blue watercourse links. Nodes with no category are drawn grey. |

## Known limitations

- "detailed analysis is not supported in OS Open Rivers" ([OS](https://docs.os.uk/os-downloads/products/water-portfolio/os-open-rivers/os-open-rivers-overview))
- "OS Open Rivers does not show the width of a river." ([OS](https://docs.os.uk/os-downloads/products/water-portfolio/os-open-rivers))
- "Features that appear at higher resolutions are removed at lower resolutions, for example, small river channels." ([OS](https://docs.os.uk/os-downloads/products/water-portfolio/os-open-rivers/os-open-rivers-overview/os-open-rivers-data))

## Provenance

- Producer: [Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data). Source: the [OS Downloads API](https://api.os.uk/downloads/v1/products/OpenRivers) (GeoPackage, GB).
- Processing: Downloaded `oprvrs_gpkg_gb.zip` (version 2026-10) from the [OS Downloads API](https://api.os.uk/downloads/v1/products/OpenRivers) and checked it against the API's md5 `dd777b3f966fb814ae2352d9c2076cd4`. Read each GeoPackage table with DuckDB `ST_Read` and kept every column except the GeoPackage's internal `fid`. Wrote Hilbert-sorted GeoParquet 1.1 in the source CRS (EPSG:27700) with a `bbox` covering column with gpio 1.8.0. Each file's row count is checked against the source feature count. PMTiles built with tippecanoe 2.82.0 (`-Z0 -z13 -r1 --drop-densest-as-needed`) from the GeoParquet, reprojected to Web Mercator, with a subset of the columns (listed on the `pmtiles` asset).
- Host: Portolan Mirrors (nissim@radiant.earth), built from the [source repository](https://github.com/portolan-mirrors/os-opendata).
