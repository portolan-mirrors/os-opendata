# Code-Point Open

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/code-point-open/collection.json) · [Source repository](https://github.com/portolan-mirrors/os-opendata) · [Report a problem](https://github.com/portolan-mirrors/os-opendata/issues) · [Hosting page](https://source.coop/portolan-mirrors/os-opendata)

License: [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Attribution, from OS's `licence.txt` in the download: **Contains Ordnance Survey data © Crown copyright and database right 2026. Contains Royal Mail data © Royal Mail copyright and database right 2026. Contains National Statistics data © Crown copyright and database right 2026.**

[Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data) Code-Point Open, version 2026-11: a point for every current postcode unit in Great Britain, with the administrative and NHS codes it falls in. Mirrored from the [OS Downloads API](https://api.os.uk/downloads/v1/products/CodePointOpen) as GeoParquet with PMTiles, values unchanged, under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Read the [agent guide](AGENTS.md) before you query.

## What the data describes

OS describes Code-Point Open as "An open dataset of all the current postcode units in Great Britain" (OS Downloads API product record). "Code-Point is created by taking the average of the coordinates of all the individual addresses in a postcode (provided we have any of sufficient quality), then snapping to the nearest of those addresses" ([Code-Point Open](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/code-point-open)). Each point carries the codes of the country, county, district and electoral ward and the NHS regions it falls in ([product structure](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/code-point-open/code-point-open-technical-specification/product-structure)). OS asks users of Code-Point Open to credit Royal Mail and National Statistics as well as OS; the attribution below carries all three.

## Version

OS version **2026-11**, published on the OS download service on 2026-11-06 (`os:version` and `os:release_date` in [collection.json](collection.json)). OS: "This product is updated quarterly in February, May, August and November." ([source](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/code-point-open)). The mirror checks the OS Downloads API every day; see [How this mirror stays current](https://github.com/portolan-mirrors/os-opendata#how-this-mirror-stays-current).

## Contents

One GeoParquet file of 1,749,385 rows (Point), with every column OS supplies.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `postcode` | string | Contains elements for postal area, district, sector, and unit. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/code-point-open/code-point-open-technical-specification/product-structure)) |
| `positional_quality_indicator` | int32 | A flag used to indicate the positional accuracy of the coordinates allocated to each postcode record. Values: `10`: Within the building of the matched address closest to the postcode mean determined automatically by Ordnance Survey.; `20`: As above but determined by visual inspection by National Records of Scotland (NRS).; `30`: Approximate to within 50m of the true position (postcodes relating to developing sites may be within 100m of true position).; `40` (no rows in this release): The mean of the positions of addresses previously matched in PALF but which have subsequently been deleted or recoded (very rarely used).; `50`: Estimated position based on surrounding postcode coordinates, usually to 100m resolution, but 10m in Scotland.; `60`: Postcode sector mean.; `90`: No coordinates available. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/code-point-open/code-point-open-technical-specification/product-structure)) |
| `country_code` | string | Code used by the Office for National Statistics (ONS) to identify the country in which the Code-Point Open georeferenced coordinates lies. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/code-point-open/code-point-open-technical-specification/product-structure)) |
| `nhs_regional_ha_code` | string | English Pan Strategic Health Authority in which Code-Point Location Coordinate (CPLC) falls. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/code-point-open/code-point-open-technical-specification/product-structure)) |
| `nhs_ha_code` | string | English Strategic Health Authority or Scottish Health Board in which CPLC falls. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/code-point-open/code-point-open-technical-specification/product-structure)) |
| `admin_county_code` | string | County in which CPLC falls. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/code-point-open/code-point-open-technical-specification/product-structure)) |
| `admin_district_code` | string | Unitary Authority, Metropolitan and Non-Metropolitan District, London Borough, or Scottish Council Area in which CPLC falls. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/code-point-open/code-point-open-technical-specification/product-structure)) |
| `admin_ward_code` | string | Electoral Ward or Division in which CPLC falls. ([OS definition](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/code-point-open/code-point-open-technical-specification/product-structure)) |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

## Quick start

```sql
INSTALL spatial; LOAD spatial;
SELECT "postcode", "positional_quality_indicator", "country_code", "nhs_regional_ha_code"
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/code-point-open/code-point-open.parquet')
LIMIT 5;
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md). Related collections: [Boundary-Line](../boundary-line/README.md), [OS Open UPRN](../open-uprn/README.md), [OS Open Names](../open-names/README.md).

## Map styles

| Style | Title | What it shows |
|---|---|---|
| `positional-quality` (default) | Postcodes by positional quality | Postcode unit points coloured by positional_quality_indicator: 10 green (within a building of a matched address) through 60 red. PQI 90 postcodes have no coordinates and are not drawn. Points carry no legend in the data browser. |
| `country` | Postcodes by country | Postcode unit points coloured by country_code (GSS codes for England, Scotland and Wales). |

## Known limitations

- "Northern Ireland postcodes aren’t included in Code-Point Open" ([OS](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/code-point-open))
- "The product is provided as a complete resupply. Any postcode that is deleted between supplies will not be included." ([OS](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/code-point-open/code-point-open-overview/product-supply))
- Postcodes with positional quality 90 ("No coordinates available") are at the point (0, 0) in OS's GeoPackage. The mirror keeps those rows with a NULL geometry, so the extent is not dragged to the false origin.

## Provenance

- Producer: [Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data). Source: the [OS Downloads API](https://api.os.uk/downloads/v1/products/CodePointOpen) (GeoPackage, GB).
- Processing: Downloaded `codepo_gpkg_gb.zip` (version 2026-11) from the [OS Downloads API](https://api.os.uk/downloads/v1/products/CodePointOpen) and checked it against the API's md5 `2981e0b8108e30f0e6aae49e9c72620f`. Read each GeoPackage table with DuckDB `ST_Read` and kept every column except the GeoPackage's internal `fid`. Set the geometry to NULL where OS gives the placeholder point (0, 0) (positional quality 90, no coordinates). Wrote Hilbert-sorted GeoParquet 1.1 in the source CRS (EPSG:27700) with a `bbox` covering column with gpio 1.8.0. Each file's row count is checked against the source feature count. PMTiles built with tippecanoe 2.82.0 (`-Z0 -z14 -B12 -r2 --drop-densest-as-needed`) from the GeoParquet, reprojected to Web Mercator, with a subset of the columns (listed on the `pmtiles` asset).
- Host: Portolan Mirrors (nissim@radiant.earth), built from the [source repository](https://github.com/portolan-mirrors/os-opendata).
