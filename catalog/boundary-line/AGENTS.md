# AGENTS.md: boundary-line

Data: one GeoParquet per layer, `https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/<layer>/<layer>.parquet` (EPSG:27700 polygons, `bbox` covering column), and `boundary-line.pmtiles` for maps. The 18 layers are the collection's items, also listed in `items.parquet`. Column meanings, quoted from OS, are in each item's `table:columns`. Read the [catalog guide](../AGENTS.md) first.

## What a row is

Usually one administrative or electoral area: `district_borough_unitary` has 350 rows and 350 distinct `Census_Code` values in version 2026-10, `westminster_const` 632 and 632. The key for joins is `Census_Code`, the GSS code (`E07000008` is Cambridge). Columns keep OS's capitalisation; DuckDB matches them case-insensitively.

## Quirks that produce silently wrong answers

- **One area can be many rows.** OS: "There are two cases where multiple records have the same UNIT_ID: 1. When portions of local government or parliamentary constituency areas are separated from the main area [...] Detached parts have the same attributes as the main area, except the POLYGON_ID and the Name which has a ‘(DET)’ suffix. [...] 2. In Scotland, two examples where the boundary has thousands of parts, so the multi-polygon is broken into simple polygons" ([area features](https://docs.os.uk/os-downloads/products/areas-and-zones-portfolio/boundary-line/boundary-line-technical-specification/shapefile-tab-and-gkpg/features-shapefile-tab-and-gpkg/area-gb)). Measured in 2026-10: `country_region` has 2,699 rows for 3 countries (Scotland is 2,697 of them), `scotland_and_wales_region` 2,547 rows for 8 regions (Highlands and Islands PER is 2,540), `historic_european_region` 2,742 rows for 11 regions (Scotland Euro Region is 2,732), and `county_electoral_division` and `district_borough_unitary_ward` have 2 and 4 codes with a `(DET)` part. **Group by `Census_Code` before counting areas, and sum `Hectares` over the group**: `Hectares` is per row.

```sql
SELECT Name, count(*) AS rows, round(sum(Hectares)) AS hectares
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/country_region/country_region.parquet')
GROUP BY 1 ORDER BY hectares DESC;
```

- **Parish has rows with no code.** `parish` holds 14,259 rows: 11,356 "Civil Parish or Community" and 2,903 "Non-Civil Parish or Community", the unparished areas, whose `Census_Code` is NULL.
- `boundary_line_historic_counties` has 95 rows for 88 names (Carnarvonshire is 8 rows); `historic_european_region` and the two `boundary_line_*` county layers have only `Name` and `Area_Description`.
- `high_water` is a line layer (32,850 lines, 88,421 km in 2026-10), the Mean High Water line, not an area.
- **Coastal areas reach the sea.** `Hectares` includes the area between the Mean High Water line and the boundary's seaward limit. OS: `Non_Inland_Area` is the "Amount of area within the boundary which is not considered ‘inland’. [...] The value is in hectares and represents the area between the Mean High Water line and the seaward limit of the boundary denoting Mean Low Water." For a land area, subtract `Non_Inland_Area` from `Hectares`.

## Recipes

UPRNs in one Westminster constituency (Holborn and St. Pancras), a point-in-polygon join with [open-uprn](../open-uprn/AGENTS.md) (both EPSG:27700, so no reprojection):

```sql
INSTALL spatial; LOAD spatial;
SET enable_progress_bar = false;
WITH c AS (
  SELECT Name, geometry AS g, bbox AS b
  FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/westminster_const/westminster_const.parquet')
  WHERE Census_Code = 'E14001290')
SELECT c.Name, count(*) AS uprns
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-uprn/open-uprn.parquet') u, c
WHERE u.bbox.xmin BETWEEN c.b.xmin AND c.b.xmax
  AND u.bbox.ymin BETWEEN c.b.ymin AND c.b.ymax
  AND ST_Contains(c.g, u.geometry)
GROUP BY 1;
```

Local authorities by type:

```sql
SELECT Area_Description, count(*) AS authorities
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/district_borough_unitary/district_borough_unitary.parquet')
GROUP BY 1 ORDER BY authorities DESC;
```

## Provenance

`tools/build_product.py` in the [source repository](https://github.com/portolan-mirrors/os-opendata): each table of OS's GeoPackage converted to GeoParquet with every column kept except the GeoPackage `fid`.
