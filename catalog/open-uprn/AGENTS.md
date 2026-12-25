# AGENTS.md: open-uprn

Data: `https://data.source.coop/portolan-mirrors/os-opendata/open-uprn/open-uprn.parquet` (GeoParquet 1.1, EPSG:27700 points, Hilbert-sorted, `bbox` covering column). Column meanings, quoted from OS, are in `table:columns` and the [README](README.md). Read the [catalog guide](../AGENTS.md) first.

## What a row is

One Unique Property Reference Number with its position: `UPRN` (BIGINT), `X_COORDINATE` and `Y_COORDINATE` (British National Grid metres, also the `geometry`), and `LATITUDE` and `LONGITUDE` (ETRS89 degrees, as OS gives them). Version 2026-12 has 41,756,118 rows and as many distinct UPRNs. There are no addresses, property types or lifecycle states: OS: "All UPRNs will be included, independent of their lifecycle state. Therefore, under construction, in use and demolished UPRNs will all be included." So a count of UPRNs is not a count of dwellings.

## Reading it

The file is about 1.2 GB. Filter on the `bbox` covering column (or on `X_COORDINATE` / `Y_COORDINATE`) so DuckDB reads only the row groups it needs; the Hilbert order keeps nearby points together. UPRNs in one 1 km grid square (SJ 83 98, central Manchester; 14,786 in 2026-12):

```sql
SELECT count(*)
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-uprn/open-uprn.parquet')
WHERE bbox.xmin BETWEEN 383000 AND 384000 AND bbox.ymin BETWEEN 398000 AND 399000;
```

Look one UPRN up (any UPRN from an address record, council dataset or EPC):

```sql
SELECT UPRN, X_COORDINATE, Y_COORDINATE, LATITUDE, LONGITUDE
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-uprn/open-uprn.parquet')
WHERE UPRN = 100023336956;
```

## Quirks that produce silently wrong answers

- **Use OS's latitude and longitude, not a reprojection.** `LATITUDE` and `LONGITUDE` are OS's ETRS89 values. A plain EPSG:27700 to EPSG:4326 transform of the geometry, as DuckDB's `ST_Transform` does without the OSTN15 grid, differs from them by up to about 4 m (measured on a 100,000-row sample: 0.000035° of latitude, 0.000065° of longitude).
- `UPRN` is a BIGINT. Other datasets often store it as text with leading zeros stripped or as a float in CSV; cast before you join, and never through a float (UPRNs reach 906,700,601,612).
- To find the UPRNs in an area, join with the polygons of [boundary-line](../boundary-line/AGENTS.md) by geometry: both are EPSG:27700, so no reprojection is needed. The catalog guide has the recipe.

## Provenance

`tools/build_product.py` in the [source repository](https://github.com/portolan-mirrors/os-opendata), from OS's CSV (`osopenuprn_*.csv`), with every column kept and the point built from `X_COORDINATE` and `Y_COORDINATE`.
