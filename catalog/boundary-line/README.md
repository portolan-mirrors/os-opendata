# Boundary-Line

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/collection.json) · [Source repository](https://github.com/portolan-mirrors/os-opendata) · [Report a problem](https://github.com/portolan-mirrors/os-opendata/issues) · [Hosting page](https://source.coop/portolan-mirrors/os-opendata)

License: [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Attribution, from OS's `licence.txt` in the download: **Contains OS data © Crown Copyright and database rights 2026.**

[Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data) Boundary-Line, version 2026-10: administrative and electoral boundaries of Great Britain, from countries and counties down to parishes, wards and polling districts. Mirrored from the [OS Downloads API](https://api.os.uk/downloads/v1/products/BoundaryLine) as one GeoParquet item per GeoPackage layer, with PMTiles, values unchanged, under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Read the [agent guide](AGENTS.md) before you query.

## What the data describes

OS says "From parliamentary constituencies to council wards, Boundary-Line maps every administrative boundary in detail for you" (OS Downloads API product record). Each GeoPackage table is one layer of the hierarchy, plus the mean high water mark (`high_water`). "Boundary-Line is updated and released twice a year, in May and October. Each release will have all the new and amended boundaries that are operative (live) within a one year period" ([additional product details](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/additional-product-details)). `Census_Code` is "Set to the Census / GSS Code for the boundary, for example, E10000014" ([Area - GB schema](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)).

## Version

OS version **2026-10**, published on the OS download service on 2026-10-01 (`os:version` and `os:release_date` in [collection.json](collection.json)). OS: "Boundary-Line is updated and released twice a year, in May and October." ([source](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/additional-product-details)). The mirror checks the OS Downloads API every day; see [How this mirror stays current](https://github.com/portolan-mirrors/os-opendata#how-this-mirror-stays-current).

## Contents

One item per GeoPackage table. Each item's `table:columns` describes its columns.

| Layer | Geometry | Rows | GeoParquet |
|---|---|---|---|
| [`boundary_line_ceremonial_counties`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/boundary_line_ceremonial_counties/boundary_line_ceremonial_counties.json) | MultiPolygon | 91 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/boundary_line_ceremonial_counties/boundary_line_ceremonial_counties.parquet` |
| [`boundary_line_historic_counties`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/boundary_line_historic_counties/boundary_line_historic_counties.json) | MultiPolygon | 95 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/boundary_line_historic_counties/boundary_line_historic_counties.parquet` |
| [`community_ward`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/community_ward/community_ward.json) | MultiPolygon | 1,698 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/community_ward/community_ward.parquet` |
| [`country_region`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/country_region/country_region.json) | MultiPolygon | 2,699 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/country_region/country_region.parquet` |
| [`county`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/county/county.json) | MultiPolygon | 22 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/county/county.parquet` |
| [`county_electoral_division`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/county_electoral_division/county_electoral_division.json) | MultiPolygon | 1,398 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/county_electoral_division/county_electoral_division.parquet` |
| [`district_borough_unitary`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/district_borough_unitary/district_borough_unitary.json) | MultiPolygon | 350 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/district_borough_unitary/district_borough_unitary.parquet` |
| [`district_borough_unitary_ward`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/district_borough_unitary_ward/district_borough_unitary_ward.json) | MultiPolygon | 6,633 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/district_borough_unitary_ward/district_borough_unitary_ward.parquet` |
| [`english_region`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/english_region/english_region.json) | MultiPolygon | 9 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/english_region/english_region.parquet` |
| [`greater_london_const`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/greater_london_const/greater_london_const.json) | MultiPolygon | 14 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/greater_london_const/greater_london_const.parquet` |
| [`high_water`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/high_water/high_water.json) | MultiLineString | 32,850 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/high_water/high_water.parquet` |
| [`historic_european_region`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/historic_european_region/historic_european_region.json) | MultiPolygon | 2,742 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/historic_european_region/historic_european_region.parquet` |
| [`parish`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/parish/parish.json) | MultiPolygon | 14,259 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/parish/parish.parquet` |
| [`polling_districts_england`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/polling_districts_england/polling_districts_england.json) | MultiPolygon | 31,631 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/polling_districts_england/polling_districts_england.parquet` |
| [`scotland_and_wales_const`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/scotland_and_wales_const/scotland_and_wales_const.json) | MultiPolygon | 89 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/scotland_and_wales_const/scotland_and_wales_const.parquet` |
| [`scotland_and_wales_region`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/scotland_and_wales_region/scotland_and_wales_region.json) | MultiPolygon | 2,547 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/scotland_and_wales_region/scotland_and_wales_region.parquet` |
| [`unitary_electoral_division`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/unitary_electoral_division/unitary_electoral_division.json) | MultiPolygon | 1,322 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/unitary_electoral_division/unitary_electoral_division.parquet` |
| [`westminster_const`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/westminster_const/westminster_const.json) | MultiPolygon | 632 | `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/westminster_const/westminster_const.parquet` |

## Columns

### `boundary_line_ceremonial_counties`, `boundary_line_historic_counties`, `historic_european_region`

| Column | Type | Meaning |
|---|---|---|
| `Name` | string | Name of the Ceremonial County, Historic County or Historic European Region. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/historical-and-ceremonial-boundaries-features)) |
| `Area_Description` | string | Classification set to Ceremonial County or Historic County or Historic European Region. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/historical-and-ceremonial-boundaries-features)) |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

### `community_ward`

| Column | Type | Meaning |
|---|---|---|
| `Name` | string | The name of the community ward. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-wales-region)) |
| `Area_Description` | string | The classification of the community ward. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-wales-region)) |
| `Community` | string | The name of the `parish_region` that the ward is inside. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-wales-region)) |
| `File_Name` | string | The name of `district_borough_unitary_region` that the community ward is inside; written in UPPERCASE with underscores. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-wales-region)) |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

### `country_region`, `county`, `county_electoral_division`, `district_borough_unitary`, `district_borough_unitary_ward`, `english_region`, `greater_london_const`, `parish`, `scotland_and_wales_const`, `scotland_and_wales_region`, `unitary_electoral_division`, `westminster_const`

| Column | Type | Meaning |
|---|---|---|
| `Name` | string | Name of the administrative area. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)) |
| `Area_Code` | string | A code describing the level. Values: `CED` (no rows in this release): County Electoral Division; `CPC NCP` (no rows in this release): Parish; `CTY GLA` (no rows in this release): County; `DIS LBO MTD UTA` (no rows in this release): District Borough Unitary Region; `DIW LBW MTW UTW` (no rows in this release): District Borough Unitary Ward; `ER` (no rows in this release): English Region; `LAC` (no rows in this release): Greater London Authority Assembly Constituency; `SPC` (no rows in this release): Scottish Parliament Constituency; `SPE` (no rows in this release): Scottish Parliament Electoral Region; `UTE` (no rows in this release): Unitary Authority Electoral Division; `WMC` (no rows in this release): Westminster Constituency; `WPC` (no rows in this release): Welsh Parliament Constituency; `WPE` (no rows in this release): Welsh Parliament Electoral Region. Also in the data, not in OS's list: `CY` (2,699 rows) ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)) |
| `Area_Description` | string | Full name of the Area_Code. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)) |
| `File_Name` | string | Name of the Principal Area which the boundary sits within. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)) |
| `Feature_Serial_Number` | int32 | Serial Number applied to the Boundary Feature during the production of the product. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)) |
| `Collection_Serial_Number` | int32 | Collection Serial Number applied to the Boundary Feature during the production of the product. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)) |
| `Global_Polygon_ID` | int32 | A globally unique sequential integer-maintained identifier. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)) |
| `Admin_Unit_ID` | int32 | A globally unique sequential integer-maintained feature identifier. There are two cases where multiple records have the same UNIT_ID: 1. When portions of local government or parliamentary constituency areas are separated from the main area, being completely surrounded by other local government or parliamentary constituency areas and not connected by direct access on the ground. Not applied to islands or parts of islands in the sea. Detached parts have the same attributes as the main area, except the POLYGON_ID and the Name which has a ‘(DET)’ suffix. In all the existing examples, there is exactly one detached part. 2. In Scotland, two examples where the boundary has thousands of parts, so the multi-polygon is broken into simple polygons to make it easier to handle. The examples are the supplementary country_region layer where NAME=‘SCOTLAND_COUNTRY’ and scotland_and_wales_region where NAME='Highlands and Islands PER'. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)) |
| `Census_Code` | string | Set to the Census / GSS Code for the boundary, for example, E10000014. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)) |
| `Hectares` | float64 | Set to the Census / GSS Code for the boundary, for example, E10000014. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)) Mirror note: OS's page gives this column the definition of `Census_Code`. The column holds each row's area in hectares: in version 2026-10 it is within 0.15 ha of `ST_Area(geometry) / 10000` on every row of every layer. |
| `Non_Inland_Area` | float64 | Amount of area within the boundary which is not considered ‘inland’. Non-inland areas are calculated by comparing the Boundary-Line polygons with the Mean High Water lines. The value is in hectares and represents the area between the Mean High Water line and the seaward limit of the boundary denoting Mean Low Water. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)) |
| `Area_Type_Code` | string | Code depicting whether the boundary is part of a Civil Administration Area, a Civil Voting Area. Values: `AA`: Civil Administration Area; `SR` (no rows in this release): Statistical Reporting Area; `VA` (no rows in this release): Civil Voting Area ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)) |
| `Area_Type_Description` | string | Full description of TYPE_CODE. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)) |
| `Non_Area_Type_Code` | string | Shouldn’t be populated. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)) |
| `Non_Area_Type_Description` | string | Shouldn’t be populated. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)) |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

### `high_water`

| Column | Type | Meaning |
|---|---|---|
| `Feature_Code` | string | Code value assigned to the Mean High Water Line polyline. This value will always be set to `– 0071` as this is the feature code applicable to a Mean High Water Line feature. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/link-feature-type)) |
| `Feature_Description` | string | Description of the boundary feature. Set to ‘High Water Mark’ (HWM) ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/link-feature-type)) |
| `File_Name` | string | Name of the boundary polygon that the line is contained by; written in UPPERCASE with underscores. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/link-feature-type)) |
| `Feature_Serial_Number` | int32 | Serial number applied to the polyline feature during the production of the product. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/link-feature-type)) |
| `Global_Link_ID` | int32 | A maintained sequential integer identifier that is unique, except for records with duplicate geometry referencing multiple boundary polygons. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/link-feature-type)) |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

### `polling_districts_england`

| Column | Type | Meaning |
|---|---|---|
| `PD_ID` | string | Identifier comprising 1 to 10 characters. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-polling-districts-england)) |
| `County` | string | The name of the `county_region` that the feature is inside (includes Greater London Authority). ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-polling-districts-england)) |
| `Distric_Bo` | string | The name of the `district_borough_unitary_region` that the feature is inside. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-polling-districts-england)) |
| `Ward` | string | The name of the `district_borough_unitary_ward_region` that the feature is inside. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-polling-districts-england)) |
| `Parish` | string | The name of the `parish_region` where `Area_Description`=`'Civil Parish Or Community`' that the feature is inside. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-polling-districts-england)) |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

## Quick start

```sql
INSTALL spatial; LOAD spatial;
SELECT "Name", "Area_Description"
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/boundary_line_ceremonial_counties/boundary_line_ceremonial_counties.parquet')
LIMIT 5;
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md). Related collections: [OS Open UPRN](../open-uprn/README.md), [Code-Point Open](../code-point-open/README.md), [OS Open Built Up Areas](../open-built-up-areas/README.md).

## Map styles

| Style | Title | What it shows |
|---|---|---|
| `local-authorities` (default) | Local authorities by type | District, borough and unitary authority areas filled by Area_Description, with the high water mark. |
| `parishes` | Parishes and communities | Parish and community areas filled by whether they are civil (Area_Description). |
| `westminster` | Westminster constituencies | Westminster parliamentary constituency outlines (westminster_const) over English regions, filled by Area_Description, and the countries of Scotland and Wales, filled by Name. The fill gives a legend; the constituency outlines do not. |

## Known limitations

- "it is not possible to calculate meaningful accuracy limits for Boundary-Line data due to both the graphic nature and scale of the primary source 1:10 000 scale published mapping." ([OS](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg))
- "Administrative units, polygons and links are assigned unique identifiers for each release of Boundary-Line." ([OS](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg))
- "All features in Boundary-Line’s County Electoral Division layer have a census_code of '999999999'." ([OS](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-known-data-issues))
- Each layer keeps OS's column names and capitalisation (`Name`, `Area_Code`, ...). DuckDB matches column names case-insensitively, so `census_code` works too.
- OS's known-issues page lists the County Electoral Division census code as '999999999' on every feature. In version 2026-10 no feature has that value: all 1,398 carry an `E58` code. Check the value before relying on it in another release.

## Provenance

- Producer: [Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data). Source: the [OS Downloads API](https://api.os.uk/downloads/v1/products/BoundaryLine) (GeoPackage, GB).
- Processing: Downloaded `bdline_gpkg_gb.zip` (version 2026-10) from the [OS Downloads API](https://api.os.uk/downloads/v1/products/BoundaryLine) and checked it against the API's md5 `31a612581f5f0877dff4641405df7c9b`. Read each GeoPackage table with DuckDB `ST_Read` and kept every column except the GeoPackage's internal `fid`. Wrote Hilbert-sorted GeoParquet 1.1 in the source CRS (EPSG:27700) with a `bbox` covering column with gpio 1.8.0. Each file's row count is checked against the source feature count. PMTiles built with tippecanoe 2.82.0 (`-Z0 -z12 --detect-shared-borders --coalesce-smallest-as-needed`) from the GeoParquet, reprojected to Web Mercator, with a subset of the columns (listed on the `pmtiles` asset).
- Host: Portolan Mirrors (nissim@radiant.earth), built from the [source repository](https://github.com/portolan-mirrors/os-opendata).
