# OS Open Built Up Areas

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/collection.json) · [Source repository](https://github.com/portolan-mirrors/os-opendata) · [Report a problem](https://github.com/portolan-mirrors/os-opendata/issues) · [Hosting page](https://source.coop/portolan-mirrors/os-opendata)

License: [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Attribution, from OS's `licence.txt` in the download: **Contains Ordnance Survey data © Crown copyright and database right 2026.**

[Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data) OS Open Built Up Areas, version 2026-04: built-up areas of Great Britain of 20 hectares or more, with names and GSS codes. Mirrored from the [OS Downloads API](https://api.os.uk/downloads/v1/products/BuiltUpAreas) as one GeoParquet item per GeoPackage layer, with PMTiles, values unchanged, under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Read the [agent guide](AGENTS.md) before you query.

## What the data describes

OS says "OS Open Built Up Areas represents the built-up areas of Great Britain equal to or greater than 200,000m² or 20 hectares and they include unique names, alternative language names and GSS codes" (OS Downloads API product record). The three layers are the built up areas, the built up extents inside them, and the non-built-up extents ("for example, wooded strips, waterbodies, and roadside land") within a built up area ([feature types](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-technical-specification/feature-types/built-up-extents)). The extents join to their area on `relatedtogsscode` = `gsscode`.

## Version

OS version **2026-04**, published on the OS download service on 2026-07-22 (`os:version` and `os:release_date` in [collection.json](collection.json)). OS: "This product is updated every two years." ([source](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas)). The mirror checks the OS Downloads API every day; see [How this mirror stays current](https://github.com/portolan-mirrors/os-opendata#how-this-mirror-stays-current).

## Contents

One item per GeoPackage table. Each item's `table:columns` describes its columns.

| Layer | Geometry | Rows | GeoParquet |
|---|---|---|---|
| [`os_open_built_up_areas`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/os_open_built_up_areas/os_open_built_up_areas.json) | MultiPolygon | 8,716 | `https://data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/os_open_built_up_areas/os_open_built_up_areas.parquet` |
| [`os_open_built_up_extents`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/os_open_built_up_extents/os_open_built_up_extents.json) | MultiPolygon | 8,716 | `https://data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/os_open_built_up_extents/os_open_built_up_extents.parquet` |
| [`os_open_non_built_up_extents`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/os_open_non_built_up_extents/os_open_non_built_up_extents.json) | MultiPolygon | 8,258 | `https://data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/os_open_non_built_up_extents/os_open_non_built_up_extents.parquet` |

## Columns

### `os_open_built_up_areas`

| Column | Type | Meaning |
|---|---|---|
| `gsscode` | string | A GSS identifier for Built Up Areas provided by ONS and Scottish Government. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-technical-specification/feature-types/built-up-areas)) |
| `name1_text` | string | Name assigned to identify the feature. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-technical-specification/structured-data-types/nametype)) |
| `name1_language` | string | The language type associated with the name. The valid values are defined in the LanguageValue code list. Values: `cym`: ISO 639-2 code for Welsh language.; `eng` (no rows in this release): ISO 639-2 code for English language.; `gla`: ISO 639-2 code for Gaelic; Scottish Gaelic language. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-technical-specification/structured-data-types/nametype)) |
| `name2_text` | string | Name assigned to identify the feature. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-technical-specification/structured-data-types/nametype)) |
| `name2_language` | string | The language type associated with the name. The valid values are defined in the LanguageValue code list. Values: `cym` (no rows in this release): ISO 639-2 code for Welsh language.; `eng`: ISO 639-2 code for English language.; `gla` (no rows in this release): ISO 639-2 code for Gaelic; Scottish Gaelic language. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-technical-specification/structured-data-types/nametype)) |
| `areahectares` | float64 | The area of each Built Up Area polygon in hectares. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-technical-specification/feature-types/built-up-areas)) |
| `geometry_area_m` | float64 | Definition: The measured area of the geometry in square metres. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-technical-specification/structured-data-types/multisurfacewithareatype)) |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

### `os_open_built_up_extents`, `os_open_non_built_up_extents`

| Column | Type | Meaning |
|---|---|---|
| `relatedtogsscode` | string | A reference to the GSS code for Built Up Areas provided by ONS and Scottish Government. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-technical-specification/feature-types/built-up-extents)) |
| `name1_text` | string | Name assigned to identify the feature. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-technical-specification/structured-data-types/nametype)) |
| `name1_language` | string | The language type associated with the name. The valid values are defined in the LanguageValue code list. Values: `cym`: ISO 639-2 code for Welsh language.; `eng` (no rows in this release): ISO 639-2 code for English language.; `gla`: ISO 639-2 code for Gaelic; Scottish Gaelic language. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-technical-specification/structured-data-types/nametype)) |
| `name2_text` | string | Name assigned to identify the feature. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-technical-specification/structured-data-types/nametype)) |
| `name2_language` | string | The language type associated with the name. The valid values are defined in the LanguageValue code list. Values: `cym` (no rows in this release): ISO 639-2 code for Welsh language.; `eng`: ISO 639-2 code for English language.; `gla` (no rows in this release): ISO 639-2 code for Gaelic; Scottish Gaelic language. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-technical-specification/structured-data-types/nametype)) |
| `areahectares` | float64 | The area of each Built Up Extent polygon in hectares. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-technical-specification/feature-types/built-up-extents)) |
| `geometry_area_m` | float64 | Definition: The measured area of the geometry in square metres. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-technical-specification/structured-data-types/multisurfacewithareatype)) |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

## Quick start

```sql
INSTALL spatial; LOAD spatial;
SELECT "gsscode", "name1_text", "name1_language", "name2_text"
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/os_open_built_up_areas/os_open_built_up_areas.parquet')
LIMIT 5;
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md). Related collections: [Boundary-Line](../boundary-line/README.md), [OS Open Greenspace](../open-greenspace/README.md).

## Map styles

| Style | Title | What it shows |
|---|---|---|
| `area-size` (default) | Built up areas by size | Built up areas filled by areahectares in five bands: under 100, 100-500, 500-2,000, 2,000-10,000 and 10,000 hectares or more. |
| `name-language` | Names in Welsh or Gaelic | Built up areas whose first name (name1_language) is Welsh (cym) or Scottish Gaelic (gla); areas with an English-only name, which have no language code, are grey. OS reports wrong Welsh labels on some names in this release (see the collection README). |
| `extents` | Built up and non-built-up extents | The extents layers, from zoom 8: built up extents in brown and the non-built-up extents inside them in green. |

## Known limitations

- "The dataset include only built-up areas of 200 000 m² (20 ha) or more" ([OS](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-overview))
- "There are known issues in the April 2026 release of the product where a small number of place names are incorrectly labelled as Welsh, for example, Overton (Wrexham) and Newborough (Newtown) are currently shown as Welsh when this is not correct." ([OS](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/os-open-built-up-areas/os-open-built-up-areas-known-data-issues))

## Provenance

- Producer: [Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data). Source: the [OS Downloads API](https://api.os.uk/downloads/v1/products/BuiltUpAreas) (GeoPackage, GB).
- Processing: Downloaded `OS_Open_Built_Up_Areas_GeoPackage.zip` (version 2026-04) from the [OS Downloads API](https://api.os.uk/downloads/v1/products/BuiltUpAreas) and checked it against the API's md5 `d3620702aa841625b3b557c676e295a5`. Read each GeoPackage table with DuckDB `ST_Read` and kept every column except the GeoPackage's internal `fid`. Wrote Hilbert-sorted GeoParquet 1.1 in the source CRS (EPSG:27700) with a `bbox` covering column with gpio 1.8.0. Each file's row count is checked against the source feature count. PMTiles built with tippecanoe 2.82.0 (`-Z0 -z12 --drop-densest-as-needed`) from the GeoParquet, reprojected to Web Mercator, with a subset of the columns (listed on the `pmtiles` asset).
- Host: Portolan Mirrors (nissim@radiant.earth), built from the [source repository](https://github.com/portolan-mirrors/os-opendata).
