# AGENTS.md: open-greenspace

Data, one GeoParquet per layer (EPSG:27700, `bbox` covering column):

- `https://data.source.coop/portolan-mirrors/os-opendata/open-greenspace/greenspace_site/greenspace_site.parquet`: polygons, one per site.
- `https://data.source.coop/portolan-mirrors/os-opendata/open-greenspace/access_point/access_point.parquet`: points, one per entrance.

Column meanings, quoted from OS, are in each item's `table:columns` and the [README](README.md). Read the [catalog guide](../AGENTS.md) first.

## Join

`access_point.ref_to_greenspace_site` = `greenspace_site.id`. `greenspace_site.id` is unique (166,448 ids, 166,448 rows in 2026-10) and every access point has its site (this returns 0):

```sql
SELECT count(*)
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-greenspace/access_point/access_point.parquet') a
LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-greenspace/greenspace_site/greenspace_site.parquet') s
  ON a.ref_to_greenspace_site = s.id
WHERE s.id IS NULL;
```

OS: "The ID is generated for each release and will change between versions of the product." Do not keep ids across releases.

## Quirks that produce silently wrong answers

- **The data's spelling differs from OS's pages.** OS's specification writes `Public Park or Garden`, `Allotments or Community Growing Spaces` and `Motor Vehicle and Pedestrian`; the data has `Public Park Or Garden` (22,176 sites in 2026-10), `Allotments Or Community Growing Spaces` (13,799) and `Motor Vehicle And Pedestrian` (71,475 access points). String comparison is case-sensitive, so copy values from the column descriptions, which use the data's spelling.
- **Sites overlap.** OS: "Where sites overlap, or where a whole site is contained within a larger site, they are published as separate polygons that overlap one another". Summing `ST_Area` over sites double-counts the overlaps; union first when you want land area.
- **Few names.** OS: "only a limited number of records will contain Distinctive Name attribution". In 2026-10, 45,560 of 166,448 sites have `distinctive_name_1`.
- Area is in square metres because the CRS is British National Grid; no reprojection is needed for `ST_Area`.

## Recipes

Sites and area by function (km², overlaps counted twice):

```sql
INSTALL spatial; LOAD spatial;
SELECT function, count(*) AS sites, round(sum(ST_Area(geometry)) / 1e6, 1) AS km2
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-greenspace/greenspace_site/greenspace_site.parquet')
GROUP BY 1 ORDER BY km2 DESC;
```

Public parks with their number of pedestrian entrances:

```sql
SELECT s.id, s.distinctive_name_1, count(*) AS entrances
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-greenspace/greenspace_site/greenspace_site.parquet') s
JOIN read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-greenspace/access_point/access_point.parquet') a
  ON a.ref_to_greenspace_site = s.id
WHERE s.function = 'Public Park Or Garden' AND a.access_type = 'Pedestrian'
  AND s.distinctive_name_1 IS NOT NULL
GROUP BY s.id, s.distinctive_name_1 ORDER BY entrances DESC LIMIT 10;
```

## Provenance

`tools/build_product.py` in the [source repository](https://github.com/portolan-mirrors/os-opendata), from OS's GeoPackage, every column kept except the GeoPackage `fid`.
