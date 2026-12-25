# OS Open Greenspace

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-greenspace/collection.json) · [Source repository](https://github.com/portolan-mirrors/os-opendata) · [Report a problem](https://github.com/portolan-mirrors/os-opendata/issues) · [Hosting page](https://source.coop/portolan-mirrors/os-opendata)

License: [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Attribution, from OS's `licence.txt` in the download: **Contains OS data © Crown Copyright and database rights 2026.**

[Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data) OS Open Greenspace, version 2026-10: public parks, playing fields, sports facilities, play areas, allotments and other greenspace, with their access points. Mirrored from the [OS Downloads API](https://api.os.uk/downloads/v1/products/OpenGreenspace) as one GeoParquet item per GeoPackage layer, with PMTiles, values unchanged, under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Read the [agent guide](AGENTS.md) before you query.

## What the data describes

OS describes Open Greenspace as "Covering a range of greenspaces in urban and rural areas including playing fields, sports’ facilities, play areas and allotments" (OS Downloads API product record). `greenspace_site` polygons carry a `function`; `access_point` points are entrances, linked to their site by `ref_to_greenspace_site` = `id`. "Where sites overlap, or where a whole site is contained within a larger site, they are published as separate polygons that overlap one another" ([product details](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-open-greenspace/os-open-greenspace-overview/product-details)).

## Version

OS version **2026-10**, published on the OS download service on 2026-11-04 (`os:version` and `os:release_date` in [collection.json](collection.json)). OS: "This product is updated every six months in April and October." ([source](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-open-greenspace)). The mirror checks the OS Downloads API every day; see [How this mirror stays current](https://github.com/portolan-mirrors/os-opendata#how-this-mirror-stays-current).

## Contents

One item per GeoPackage table. Each item's `table:columns` describes its columns.

| Layer | Geometry | Rows | GeoParquet |
|---|---|---|---|
| [`access_point`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-greenspace/access_point/access_point.json) | Point | 356,527 | `https://data.source.coop/portolan-mirrors/os-opendata/open-greenspace/access_point/access_point.parquet` |
| [`greenspace_site`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-greenspace/greenspace_site/greenspace_site.json) | MultiPolygon | 166,448 | `https://data.source.coop/portolan-mirrors/os-opendata/open-greenspace/greenspace_site/greenspace_site.parquet` |

## Columns

### `access_point`

| Column | Type | Meaning |
|---|---|---|
| `id` | string | The unique identifier of the Access Point. ([OS definition](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-open-greenspace/os-open-greenspace-technical-specification/feature-types/accesspoint)) |
| `access_type` | string | Describes the nature of the access permitted at the Access Point. Values: `Motor Vehicle`: Access Point permits access to motor vehicles.; `Motor Vehicle And Pedestrian` (OS writes `Motor Vehicle and Pedestrian`): Access Point permits access to motor vehicles and pedestrians.; `Pedestrian`: Access Point permits access to pedestrians. ([OS definition](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-open-greenspace/os-open-greenspace-technical-specification/feature-types/accesspoint)) |
| `ref_to_greenspace_site` | string | The unique identifier of the Greenspace Site to which the Access Point relates. ([OS definition](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-open-greenspace/os-open-greenspace-technical-specification/feature-types/accesspoint)) |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

### `greenspace_site`

| Column | Type | Meaning |
|---|---|---|
| `id` | string | Unique identifier of the site. ([OS definition](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-open-greenspace/os-open-greenspace-technical-specification/feature-types/greenspacesite)) |
| `function` | string | Description of the function of the site. Values: `Allotments Or Community Growing Spaces` (OS writes `Allotments or Community Growing Spaces`): Areas of land for growing fruit, vegetables and other plants, either in individual allotments or as a community activity. Produce is for the grower's own consumption and not primarily for commercial activity.; `Bowling Green`: A specially prepared area intended for playing bowls.; `Cemetery`: Areas of land associated with burial areas.; `Golf Course`: A specially prepared area intended for playing golf.; `Other Sports Facility`: Land used for sports not specifically described by other categories. Includes those facilities where participation in sport is the primary use of the area.; `Play Space`: A specially prepared area intended for children’s play, usually linked to housing areas or parks, and containing purpose-built equipment. Not captured if within schools or paid-for tourist attractions.; `Playing Field`: Large, flat areas of grass or specially designed surfaces, generally with marked pitches, used primarily for outdoor sports, i.e. football, rugby, or cricket.; `Public Park Or Garden` (OS writes `Public Park or Garden`): Areas of land designed, constructed, managed, and maintained as a public park or garden. These normally have a defined perimeter and free public access, and generally sit within or close to urban areas. Access is granted for a wide range of uses and not usually restricted to paths or tracks within the area. May include areas with managed facilities, such as benches and flowerbeds, and more natural areas.; `Religious Grounds`: Areas of land associated with churches and other places of worship. Only included where there are significant areas of greenspace (over 500m2 of natural space – identified as surfaces that are not manmade, such as grass, woodland and bare earth).; `Tennis Court`: A specially prepared area intended for playing tennis. ([OS definition](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-open-greenspace/os-open-greenspace-technical-specification/feature-types/greenspacesite)) |
| `distinctive_name_1` | string | The name of the site. ([OS definition](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-open-greenspace/os-open-greenspace-technical-specification/feature-types/greenspacesite)) |
| `distinctive_name_2` | string | The name of the site. ([OS definition](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-open-greenspace/os-open-greenspace-technical-specification/feature-types/greenspacesite)) |
| `distinctive_name_3` | string | The name of the site. ([OS definition](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-open-greenspace/os-open-greenspace-technical-specification/feature-types/greenspacesite)) |
| `distinctive_name_4` | string | The name of the site. ([OS definition](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-open-greenspace/os-open-greenspace-technical-specification/feature-types/greenspacesite)) |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

## Quick start

```sql
INSTALL spatial; LOAD spatial;
SELECT "id", "access_type", "ref_to_greenspace_site"
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-greenspace/access_point/access_point.parquet')
LIMIT 5;
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md). Related collections: [OS Open Built Up Areas](../open-built-up-areas/README.md), [OS Open Zoomstack](../open-zoomstack/README.md).

## Map styles

| Style | Title | What it shows |
|---|---|---|
| `function` (default) | Greenspace by function | Greenspace sites filled by function. |
| `access-points` | Access points by type | Access points (from zoom 12) coloured by access_type over pale greenspace sites. Points carry no legend. |

## Known limitations

- "The ID is generated for each release and will change between versions of the product." ([OS](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-open-greenspace/os-open-greenspace-overview/product-details))
- "Sports stadiums and grounds which are used primarily for spectating rather than participating in sports are not included in OS Open Greenspace." ([OS](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-open-greenspace/os-open-greenspace-overview/product-details))
- "only a limited number of records will contain Distinctive Name attribution" ([OS](https://docs.os.uk/os-downloads/products/land-and-terrain-portfolio/os-open-greenspace/os-open-greenspace-overview/product-details))

## Provenance

- Producer: [Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data). Source: the [OS Downloads API](https://api.os.uk/downloads/v1/products/OpenGreenspace) (GeoPackage, GB).
- Processing: Downloaded `opgrsp_gpkg_gb.zip` (version 2026-10) from the [OS Downloads API](https://api.os.uk/downloads/v1/products/OpenGreenspace) and checked it against the API's md5 `3d0c0c5e92c5dbf1d23d71b18530c962`. Read each GeoPackage table with DuckDB `ST_Read` and kept every column except the GeoPackage's internal `fid`. Wrote Hilbert-sorted GeoParquet 1.1 in the source CRS (EPSG:27700) with a `bbox` covering column with gpio 1.8.0. Each file's row count is checked against the source feature count. PMTiles built with tippecanoe 2.82.0 (`-Z0 -z14 -r1 --coalesce-smallest-as-needed`) from the GeoParquet, reprojected to Web Mercator, with a subset of the columns (listed on the `pmtiles` asset).
- Host: Portolan Mirrors (nissim@radiant.earth), built from the [source repository](https://github.com/portolan-mirrors/os-opendata).
