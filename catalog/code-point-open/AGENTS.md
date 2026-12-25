# AGENTS.md: code-point-open

Data: `https://data.source.coop/portolan-mirrors/os-opendata/code-point-open/code-point-open.parquet` (GeoParquet 1.1, EPSG:27700 points, `bbox` covering column). Column meanings and the positional quality codes, quoted from OS, are in `table:columns` and the [README](README.md). Read the [catalog guide](../AGENTS.md) first.

Attribution here has three lines, not one: OS, Royal Mail and National Statistics (the collection's `attribution` field).

## What a row is

One current postcode unit in Great Britain: `postcode` (unique: 1,749,385 in version 2026-11) with the outward and inward codes separated by one space (`SW1A 1AA`, `TR5 0RZ`), its positional quality, and the GSS codes of the areas it falls in: `country_code`, `admin_county_code`, `admin_district_code`, `admin_ward_code`, and the NHS codes `nhs_regional_ha_code` and `nhs_ha_code`. OS: "Northern Ireland postcodes aren’t included in Code-Point Open".

## Quirks that produce silently wrong answers

- **888 postcodes have no position.** Their `positional_quality_indicator` is 90 ("No coordinates available"), and OS places them at (0, 0). The mirror keeps the rows with a NULL `geometry`, so filter `geometry IS NOT NULL` before spatial work (the count returns 888):

```sql
SELECT count(*)
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/code-point-open/code-point-open.parquet')
WHERE geometry IS NULL;
```

- `admin_county_code` is NULL for 1,190,603 postcodes in 2026-11: every postcode in Scotland and Wales, and in England those whose district code is a unitary authority (`E06`), metropolitan district (`E08`) or London borough (`E09`), plus 1,093 with no district code either. Use `admin_district_code` for the local authority.
- The point is a representative address, not a centroid. OS: "Code-Point is created by taking the average of the coordinates of all the individual addresses in a postcode (provided we have any of sufficient quality), then snapping to the nearest of those addresses".
- OS: "The product is provided as a complete resupply. Any postcode that is deleted between supplies will not be included." Older datasets can hold postcodes that no longer appear here.

## Recipes

Postcodes per local authority, joined to its name in [boundary-line](../boundary-line/AGENTS.md) on the GSS code:

```sql
SELECT d.Name, count(*) AS postcodes
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/code-point-open/code-point-open.parquet') p
JOIN read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/boundary-line/district_borough_unitary/district_borough_unitary.parquet') d
  ON d.Census_Code = p.admin_district_code
GROUP BY 1 ORDER BY postcodes DESC LIMIT 10;
```

Positional quality across the file:

```sql
SELECT positional_quality_indicator, count(*) AS postcodes
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/code-point-open/code-point-open.parquet')
GROUP BY 1 ORDER BY 1;
```

## Provenance

`tools/build_product.py` in the [source repository](https://github.com/portolan-mirrors/os-opendata), from OS's GeoPackage (`codepoint` table), every column kept except the GeoPackage `fid`, with the (0, 0) placeholder geometry set to NULL.
