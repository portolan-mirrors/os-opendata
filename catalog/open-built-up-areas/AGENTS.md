# AGENTS.md: open-built-up-areas

Data, one GeoParquet per layer (EPSG:27700 polygons, `bbox` covering column):

- `https://data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/os_open_built_up_areas/os_open_built_up_areas.parquet`: one row per built up area, keyed by `gsscode`.
- `https://data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/os_open_built_up_extents/os_open_built_up_extents.parquet`: the built-up part of each area.
- `https://data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/os_open_non_built_up_extents/os_open_non_built_up_extents.parquet`: the non-built-up land inside an area, "for example, wooded strips, waterbodies, and roadside land" (OS).

Column meanings, quoted from OS, are in each item's `table:columns` and the [README](README.md). Read the [catalog guide](../AGENTS.md) first.

## Join

Each extent's `relatedtogsscode` is its area's `gsscode`. `gsscode` is unique (8,716 areas in version 2026-04), every built up extent and every non-built-up extent has its area (this returns 0):

```sql
SELECT count(*)
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/os_open_built_up_extents/os_open_built_up_extents.parquet') e
LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/os_open_built_up_areas/os_open_built_up_areas.parquet') a
  ON e.relatedtogsscode = a.gsscode
WHERE a.gsscode IS NULL;
```

The `gsscode` prefix is the country: `E63` England (7,244), `S45` Scotland (832), `W45` Wales (630), and `K08` for 10 areas that cross the English border, such as Chester and Gretna.

## Quirks that produce silently wrong answers

- **`name1_text` is the Welsh or Gaelic name where there is one**, with English in `name2_text`: `Owrtyn` / `Overton (Wrexham)`. 219 areas have a second name. Search both.
- Names that repeat carry a qualifier in brackets (`Overton (Lancaster)`, `Overton (Basingstoke and Deane)`), so `name1_text` is unique, but a search for `'Overton'` with `=` finds none of them. Use `LIKE 'Overton%'`.
- OS, on this release: "There are known issues in the April 2026 release of the product where a small number of place names are incorrectly labelled as Welsh, for example, Overton (Wrexham) and Newborough (Newtown) are currently shown as Welsh when this is not correct." Do not count Welsh-language names from `name1_language` without that caveat.
- `areahectares` agrees with `ST_Area(geometry) / 1e4` to within 0.005 ha; the smallest area is 20 ha, as OS's 20 hectare threshold says.

## Recipes

The ten largest built up areas:

```sql
SELECT name1_text, name2_text, gsscode, areahectares
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/os_open_built_up_areas/os_open_built_up_areas.parquet')
ORDER BY areahectares DESC LIMIT 10;
```

Share of each of the ten largest areas that is not built up:

```sql
SELECT a.name1_text, a.areahectares,
       round(100 * coalesce(sum(n.areahectares), 0) / a.areahectares, 1) AS pct_not_built_up
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/os_open_built_up_areas/os_open_built_up_areas.parquet') a
LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/os_open_non_built_up_extents/os_open_non_built_up_extents.parquet') n
  ON n.relatedtogsscode = a.gsscode
GROUP BY a.gsscode, a.name1_text, a.areahectares
ORDER BY a.areahectares DESC LIMIT 10;
```

## Provenance

`tools/build_product.py` in the [source repository](https://github.com/portolan-mirrors/os-opendata), from OS's GeoPackage, every column kept except the GeoPackage `fid`.
