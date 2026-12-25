# AGENTS.md: open-names

Data: `https://data.source.coop/portolan-mirrors/os-opendata/open-names/open-names.parquet` (GeoParquet 1.1, EPSG:27700 points, `bbox` covering column). Column meanings, quoted from OS, are in `table:columns` and the [README](README.md). Read the [catalog guide](../AGENTS.md) first for the CRS and the joins.

## What a row is

One named feature: a place, a road or road section, a postcode, a water feature, a landform or another named object. `id` is unique (3,050,396 rows, 3,050,396 distinct ids in version 2026-10). `type` is the broad class and `local_type` the detailed one. The point is the feature's representative point; `mbr_xmin` to `mbr_ymax` give its extent in the same metres.

Postcodes are rows too. More than half the rows are postcodes (`local_type = 'Postcode'`, 1,743,934 in 2026-10), so filter on `type` or `local_type` before counting places:

```sql
SELECT local_type, count(*) AS n
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-names/open-names.parquet')
WHERE type = 'populatedPlace'
GROUP BY 1 ORDER BY n DESC;
```

In 2026-10 that gives Village 15,155, Hamlet 12,900, Suburban Area 10,876, Other Settlement 2,917, Town 1,355 and City 71.

## Quirks that produce silently wrong answers

- **Combined `local_type` values have no space after the comma.** OS's code list writes `Further Education, Secondary Education`; the data has `Further Education,Secondary Education` (441 rows in 2026-10). The column description prints each code as the data spells it; a code shown with OS's spacing is marked "no rows in this release". One populated combination is not in OS's list at all, `Further Education,Primary Education,Secondary Education` (24 rows); the description lists it after OS's codes. To find every further-education site, match the parts rather than whole values: `list_contains(string_split(local_type, ','), 'Further Education')`.
- **`name1` is not always the English name.** In Wales and Scotland the first name can be Welsh or Gaelic, with the English one in `name2`, and the order is not fixed: of the 5,599 rows with two names in 2026-10, `name1_lang` is `cym` on 2,096 and `gla` on 470, and English comes first on 3,033. Swansea is `name1 = 'Abertawe'`, `name2 = 'Swansea'`; Newport (Wales) is `Casnewydd`. Search both columns:

```sql
SELECT name1, name2, local_type, county_unitary
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-names/open-names.parquet')
WHERE 'Swansea' IN (name1, name2);
```

- **Names are not unique.** OS: "Names are not unique, so additional location information is provided to enable users to refine their query". Eleven populated places have `name1 = 'Newport'` in 2026-10, and two more (Casnewydd, Trefdraeth) carry it in `name2`; qualify by `county_unitary`, `district_borough` or `region`.
- `district_borough` is NULL where the place is in a unitary authority, which carries its name in `county_unitary` instead (Edinburgh: `district_borough` NULL, `county_unitary` "City of Edinburgh").
- Postcode rows have `postcode_district` NULL (all 1,743,934 of them in 2026-10): the postcode itself is `name1`. For postcode attributes (GSS codes, positional quality), use [code-point-open](../code-point-open/AGENTS.md).
- OS: "The exceptions to this are Section of Named Road and Section of Numbered Road, which don’t have a persistent identifier." Do not store those ids across releases.

## Recipes

Every city with its name in both languages:

```sql
SELECT name1, name1_lang, name2, name2_lang, country
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-names/open-names.parquet')
WHERE local_type = 'City' AND name2 IS NOT NULL
ORDER BY name1;
```

Geocode a postcode to British National Grid metres and to WGS84 (`always_xy` keeps longitude first):

```sql
INSTALL spatial; LOAD spatial;
SELECT name1 AS postcode, ST_X(geometry) AS easting, ST_Y(geometry) AS northing,
       ST_AsText(ST_Transform(geometry, 'EPSG:27700', 'EPSG:4326', always_xy := true)) AS wgs84
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-names/open-names.parquet')
WHERE local_type = 'Postcode' AND name1 = 'SW1A 1AA';
```

## Provenance

`tools/build_product.py` in the [source repository](https://github.com/portolan-mirrors/os-opendata), from OS's GeoPackage (`named_place` table), with every column kept except the GeoPackage `fid`.
