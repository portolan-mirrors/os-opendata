# AGENTS.md: Ordnance Survey OpenData (Great Britain)

Guidance for AI agents and automated clients working with this catalog.

**One rule survives every edit to this file.** Every claim here is either quoted
from a source or measured from the data. If you cannot point at where a fact
came from, it does not belong in this file.

## What this catalog holds

Root: `https://data.source.coop/portolan-mirrors/os-opendata/catalog.json`. Eleven collections, one per Ordnance Survey OpenData product, each mirrored from the [OS Downloads API](https://api.os.uk/downloads/v1/products) with OS's column names and values unchanged:

| Collection | What a row is | Guide |
|---|---|---|
| `open-zoomstack` | basemap features in 21 layers | [AGENTS.md](open-zoomstack/AGENTS.md) |
| `open-roads` | road links, road nodes, motorway junctions | [AGENTS.md](open-roads/AGENTS.md) |
| `boundary-line` | administrative and electoral areas, 18 layers | [AGENTS.md](boundary-line/AGENTS.md) |
| `open-uprn` | one UPRN and its position | [AGENTS.md](open-uprn/AGENTS.md) |
| `open-usrn` | one USRN and its street line | [AGENTS.md](open-usrn/AGENTS.md) |
| `code-point-open` | one postcode unit and its area codes | [AGENTS.md](code-point-open/AGENTS.md) |
| `open-names` | one named place, road or postcode | [AGENTS.md](open-names/AGENTS.md) |
| `open-rivers` | watercourse links and hydro nodes | [AGENTS.md](open-rivers/AGENTS.md) |
| `open-built-up-areas` | built up areas and their extents | [AGENTS.md](open-built-up-areas/AGENTS.md) |
| `open-greenspace` | greenspace sites and access points | [AGENTS.md](open-greenspace/AGENTS.md) |
| `terrain-50` | a 50 m height grid (one COG) | [AGENTS.md](terrain-50/AGENTS.md) |

Each collection records the OS release it holds in `os:version` and `os:release_date`. The products update on different cadences (`os:update_frequency`), so two collections can hold releases months apart.

## Coordinates: British National Grid, not WGS84

Every GeoParquet and the COG are in **EPSG:27700** (OSGB36 / British National Grid), eastings and northings in metres, as OS supplies them. So:

- Lengths and areas from `ST_Length` and `ST_Area` are already metres and square metres.
- Collections join on geometry directly, with no reprojection.
- A longitude/latitude point must be transformed first. With DuckDB, `ST_Transform(ST_Point(lon, lat), 'EPSG:4326', 'EPSG:27700', always_xy := true)`; without `always_xy` the axis order is latitude first.
- The `bbox` struct column (`xmin`, `ymin`, `xmax`, `ymax`) is in the same metres; filter on it so DuckDB skips row groups. The collection `extent` in the STAC JSON is in WGS84.

## How to read it

DuckDB with the spatial extension reads every GeoParquet over HTTPS. Multi-layer collections have one file per layer, at `<collection>/<layer>/<layer>.parquet`; single-layer ones at `<collection>/<collection>.parquet`. The UPRNs inside one local authority, Cambridge (87,476 in Open UPRN 2026-12 and Boundary-Line 2026-10), using the district's bbox to prune:

```sql
INSTALL spatial; LOAD spatial;
SET enable_progress_bar = false;
WITH d AS (
  SELECT geometry AS g, bbox AS b
  FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/district_borough_unitary/district_borough_unitary.parquet')
  WHERE Census_Code = 'E07000008')
SELECT count(*) AS uprns
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-uprn/open-uprn.parquet') u, d
WHERE u.bbox.xmin BETWEEN d.b.xmin AND d.b.xmax
  AND u.bbox.ymin BETWEEN d.b.ymin AND d.b.ymax
  AND ST_Contains(d.g, u.geometry);
```

Terrain 50 is a COG: read a cell or a window with GDAL through `/vsicurl/` (see [terrain-50](terrain-50/AGENTS.md)). Each vector collection also has a PMTiles archive for maps, with a subset of the columns; query the GeoParquet for analysis.

## Join keys

| From | To | Key | Measured |
|---|---|---|---|
| `code-point-open.admin_district_code` | `boundary-line/district_borough_unitary.Census_Code` | GSS code | every non-NULL code matches (2026-11 / 2026-10) |
| `code-point-open.admin_ward_code` | `boundary-line/district_borough_unitary_ward.Census_Code` or `unitary_electoral_division.Census_Code` | GSS code | all 7,951 ward codes match one of the two |
| `code-point-open.postcode` | `open-names.name1` where `local_type = 'Postcode'` | postcode text, one space | 1,742,582 match; 1,352 Names postcodes are not in Code-Point |
| `open-built-up-areas` extents `.relatedtogsscode` | areas `.gsscode` | GSS code | every extent has its area |
| `open-greenspace/access_point.ref_to_greenspace_site` | `greenspace_site.id` | OS id | every access point has its site |
| `open-roads/road_link.start_node`, `end_node` | `road_node.id` | OS id | every node exists |
| `open-rivers/watercourse_link.start_node`, `end_node` | `hydro_node.id` | OS id | every node exists |
| `open-uprn`, any layer | `boundary-line` polygons | geometry (`ST_Contains`) | both EPSG:27700 |

`district_borough_unitary.Census_Code` is unique (350 local authorities in 2026-10). There is no key between Open Roads and Open USRN, or between UPRNs and postcodes: OS publishes those links in OS Open Linked Identifiers, which this catalog does not mirror.

## Quirks that produce silently wrong answers

- **The first name column is not always English.** In Open Roads and Built Up Areas, where a feature has two names the first is the Welsh or Gaelic one; in Open Names and Open Rivers either can come first (Swansea is `Abertawe` / `Swansea`, the Severn `Afon Hafren` / `River Severn`, but the Dee `River Dee` / `Afon Dyfrdwy`). Search both name columns.
- **Many OS ids are not persistent.** OS calls the Open Roads and Open Rivers `id` "a GUID, which is not persistent", and the `id` in Open UPRN and Open USRN "A non-persistent integer". Join across releases on UPRN, USRN, postcode or GSS code. Open Names ids are the exception: OS: "The identifier will be persistent for all LocalTypes, except Section of Named Road and Section of Numbered Road" (see [open-names](open-names/AGENTS.md)).
- **Releases differ by collection.** Joining Code-Point (2026-11) to Boundary-Line (2026-10) can miss areas created between the two; check `os:version` on both.
- Boundary-Line keeps OS's capitalised column names (`Name`, `Census_Code`); DuckDB matches them case-insensitively, so `census_code` also works.
- Code-Point Open has 888 postcodes with no position, kept with a NULL geometry; Terrain 50 sea cells inside OS tiles are heights, not nodata. The collection guides list the rest.

## Structure

Assets and structural links resolve relative to the object that carries them. Multi-layer collections list their layers as items and in an `items.parquet` (stac-geoparquet). Earlier OS releases, when the mirror replaces one, stay at `<collection>/versions/<OS version>/` as `archive` assets.
