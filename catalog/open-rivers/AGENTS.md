# AGENTS.md: open-rivers

Data, one GeoParquet per layer (EPSG:27700, `bbox` covering column):

- `https://data.source.coop/portolan-mirrors/os-opendata/open-rivers/watercourse_link/watercourse_link.parquet`: lines, one per network segment.
- `https://data.source.coop/portolan-mirrors/os-opendata/open-rivers/hydro_node/hydro_node.parquet`: points, the ends of the segments.

Column meanings and code lists, quoted from OS, are in each item's `table:columns` and the [README](README.md). Read the [catalog guide](../AGENTS.md) first.

## The network

Each link runs from `start_node` to `end_node`, both `hydro_node.id`. Every link's two nodes exist (this returns 0):

```sql
SELECT count(*)
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-rivers/watercourse_link/watercourse_link.parquet') l
LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-rivers/hydro_node/hydro_node.parquet') s ON l.start_node = s.id
LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-rivers/hydro_node/hydro_node.parquet') e ON l.end_node = e.id
WHERE s.id IS NULL OR e.id IS NULL;
```

`flow_direction` is "in direction" for 193,667 of 193,722 links in 2026-10; 3 flow "in opposite direction" and 52 have no value. Reverse those 3 before you trace downstream. Ids are GUIDs and OS says they are not persistent.

## Quirks that produce silently wrong answers

- **The Welsh name is often first.** `watercourse_name` can be Welsh with the English in `watercourse_name_alternative`: the Severn is `watercourse_name = 'Afon Hafren'`, `watercourse_name_alternative = 'River Severn'` (and 3 short links named Afon Hafren carry no alternative). The order is not fixed: the Dee is `River Dee` / `Afon Dyfrdwy`. Match either column.
- **Names repeat.** "River Avon" is several different rivers; `sum(length)` grouped by name adds them together (565.9 km in 2026-10). Trace connectivity through the nodes to separate them.
- `hydro_node_category` is NULL for 54,632 nodes in 2026-10; 54,575 of them join exactly two links, so they are pass-through points between segments rather than sources, junctions or outlets.
- `fictitious` is the string `'0'` on every link in 2026-10, not a boolean.
- `length` is OS's segment length in metres; it agrees with `ST_Length(geometry)` to within 0.7 m.
- OS: "OS Open Rivers does not show the width of a river." Lakes are lines too: 24,265 links in 2026-10 have `form = 'lake'`.

## Recipes

The length of the Severn, matching the English name in either column:

```sql
SELECT round(sum(length) / 1000, 1) AS km
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-rivers/watercourse_link/watercourse_link.parquet')
WHERE 'River Severn' IN (watercourse_name, watercourse_name_alternative);
```

Network length by form, in km:

```sql
SELECT form, count(*) AS links, round(sum(length) / 1000) AS km
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-rivers/watercourse_link/watercourse_link.parquet')
GROUP BY 1 ORDER BY km DESC;
```

## Provenance

`tools/build_product.py` in the [source repository](https://github.com/portolan-mirrors/os-opendata), from OS's GeoPackage, every column kept except the GeoPackage `fid`.
