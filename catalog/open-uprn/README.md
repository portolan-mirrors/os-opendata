# OS Open UPRN

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-uprn/collection.json) · [Source repository](https://github.com/portolan-mirrors/os-opendata) · [Report a problem](https://github.com/portolan-mirrors/os-opendata/issues) · [Hosting page](https://source.coop/portolan-mirrors/os-opendata)

License: [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Attribution, from OS's `licence.txt` in the download: **Contains Ordnance Survey data © Crown copyright and database right 2026.**

[Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data) OS Open UPRN, version 2026-12: every Unique Property Reference Number (UPRN) in Great Britain with its coordinates. Mirrored from the [OS Downloads API](https://api.os.uk/downloads/v1/products/OpenUPRN) as GeoParquet with PMTiles, values unchanged, under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Read the [agent guide](AGENTS.md) before you query.

## What the data describes

OS describes Open UPRN as "An open dataset containing all the Unique Property Reference Numbers (UPRNs) found in AddressBase Premium, with their respective geometries in British National Grid and Latitude, Longitude" (OS Downloads API product record). Each `UPRN` is a "Unique Property Reference Number (UPRN) assigned by the LLPG Custodian or Ordnance Survey" ([feature type](https://docs.os.uk/os-downloads/products/addresses-and-names-portfolio/os-open-uprn/os-open-uprn-technical-specification/feature-type/os-open-uprn)). The file carries no addresses, only the identifier and its position. OS adds: "All UPRNs will be included, independent of their lifecycle state. Therefore, under construction, in use and demolished UPRNs will all be included" ([overview](https://docs.os.uk/os-downloads/products/addresses-and-names-portfolio/os-open-uprn/os-open-uprn-overview)).

## Version

OS version **2026-12**, published on the OS download service on 2026-12-10 (`os:version` and `os:release_date` in [collection.json](collection.json)). OS: "This product is updated every six weeks, in-line with the AddressBase Epoch dates" ([source](https://docs.os.uk/os-downloads/products/addresses-and-names-portfolio/os-open-uprn)). The mirror checks the OS Downloads API every day; see [How this mirror stays current](https://github.com/portolan-mirrors/os-opendata#how-this-mirror-stays-current).

## Contents

One GeoParquet file of 41,756,118 rows (Point), with every column OS supplies.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `UPRN` | int64 | Unique Property Reference Number (UPRN) assigned by the LLPG Custodian or Ordnance Survey. ([OS definition](https://docs.os.uk/os-downloads/products/addresses-and-names-portfolio/os-open-uprn/os-open-uprn-technical-specification/feature-type/os-open-uprn)) |
| `X_COORDINATE` | float64 | A value in metres defining the x location in accordance with the British National Grid. ([OS definition](https://docs.os.uk/os-downloads/products/addresses-and-names-portfolio/os-open-uprn/os-open-uprn-technical-specification/feature-type/os-open-uprn)) |
| `Y_COORDINATE` | float64 | A value in metres defining the y location in accordance with the British National Grid. ([OS definition](https://docs.os.uk/os-downloads/products/addresses-and-names-portfolio/os-open-uprn/os-open-uprn-technical-specification/feature-type/os-open-uprn)) |
| `LATITUDE` | float64 | A value defining the Latitude location in accordance with the ETRS89 coordinate reference system. ([OS definition](https://docs.os.uk/os-downloads/products/addresses-and-names-portfolio/os-open-uprn/os-open-uprn-technical-specification/feature-type/os-open-uprn)) |
| `LONGITUDE` | float64 | A value defining the Longitude location in accordance with the ETRS89 coordinate reference system. ([OS definition](https://docs.os.uk/os-downloads/products/addresses-and-names-portfolio/os-open-uprn/os-open-uprn-technical-specification/feature-type/os-open-uprn)) |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

## Quick start

```sql
INSTALL spatial; LOAD spatial;
SELECT "UPRN", "X_COORDINATE", "Y_COORDINATE", "LATITUDE"
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-uprn/open-uprn.parquet')
LIMIT 5;
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md). Related collections: [OS Open USRN](../open-usrn/README.md), [Boundary-Line](../boundary-line/README.md), [Code-Point Open](../code-point-open/README.md).

## Map styles

| Style | Title | What it shows |
|---|---|---|
| `uprn-points` (default) | UPRN locations | Every UPRN point as a small dot. The data has no attribute beyond the identifier and its coordinates, so the dots are one colour. |
| `uprn-density` | UPRN density | A heatmap of UPRN points: where addressable objects cluster. Density, not a count: the tiles thin points at low zoom. |

## Known limitations

- "All UPRNs will be included, independent of their lifecycle state. Therefore, under construction, in use and demolished UPRNs will all be included." ([OS](https://docs.os.uk/os-downloads/products/addresses-and-names-portfolio/os-open-uprn/os-open-uprn-overview))
- Converted from OS's CSV, not the GeoPackage: the geometry is built from `X_COORDINATE` and `Y_COORDINATE` in EPSG:27700. `LATITUDE` and `LONGITUDE` are kept because they are OS's own ETRS89 values; a plain EPSG:27700 to 4326 transform without the OSTN15 grid can differ from them by a few metres.

## Provenance

- Producer: [Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data). Source: the [OS Downloads API](https://api.os.uk/downloads/v1/products/OpenUPRN) (CSV, GB).
- Processing: Downloaded `osopenuprn_202612_csv.zip` (version 2026-12) from the [OS Downloads API](https://api.os.uk/downloads/v1/products/OpenUPRN) and checked it against the API's md5 `3289e7fdc073c99eaf8681d63e17e8c7`. Read the CSV with DuckDB, built points from `X_COORDINATE` and `Y_COORDINATE` in EPSG:27700, and kept every column. Wrote Hilbert-sorted GeoParquet 1.1 in the source CRS (EPSG:27700) with a `bbox` covering column with gpio 1.8.0. Each file's row count is checked against the source feature count. PMTiles built with tippecanoe 2.82.0 (`-Z0 -z14 -B12 -r2 --drop-densest-as-needed`) from the GeoParquet, reprojected to Web Mercator, with a subset of the columns (listed on the `pmtiles` asset).
- Host: Portolan Mirrors (nissim@radiant.earth), built from the [source repository](https://github.com/portolan-mirrors/os-opendata).
