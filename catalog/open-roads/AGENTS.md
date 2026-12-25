# AGENTS.md: open-roads

Data, one GeoParquet per layer (EPSG:27700, `bbox` covering column):

- `https://data.source.coop/portolan-mirrors/os-opendata/open-roads/road_link/road_link.parquet`: lines, one per road segment between two nodes.
- `https://data.source.coop/portolan-mirrors/os-opendata/open-roads/road_node/road_node.parquet`: points, the segment ends.
- `https://data.source.coop/portolan-mirrors/os-opendata/open-roads/motorway_junction/motorway_junction.parquet`: points with `junction_number` (for example `M4 J47`).

Column meanings and code lists, quoted from OS, are in each item's `table:columns` and the [README](README.md). Read the [catalog guide](../AGENTS.md) first.

## The network

Each `road_link` runs from `start_node` to `end_node`, both `road_node.id`; every link's two nodes exist (this returns 0):

```sql
SELECT count(*)
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-roads/road_link/road_link.parquet') l
LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-roads/road_node/road_node.parquet') s ON l.start_node = s.id
LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-roads/road_node/road_node.parquet') e ON l.end_node = e.id
WHERE s.id IS NULL OR e.id IS NULL;
```

`road_link.id` is unique (3,980,725 links in 2026-10). OS: "The identifier is not persistent between product versions and there is therefore no change history information for features." There is no USRN on a road link; [open-usrn](../open-usrn/AGENTS.md) is a separate street geometry.

## Quirks that produce silently wrong answers

- **A road number is split across classes.** The A1 is `road_classification_number = 'A1'` (501.0 km of links in 2026-10) plus `'A1(M)'` (304.5 km). Match both when you mean the route.
- **Dual carriageways can be counted twice.** `form_of_way = 'Dual Carriageway'` has one link per carriageway (10,320 links), while `'Collapsed Dual Carriageway'` (57,383 links) is one centre line. Summing `length` over a road with both forms overstates its length.
- `road_classification_number` is NULL on every Unclassified, Not Classified, Classified Unnumbered and Unknown link; only Motorway, A and B roads carry one.
- In Wales `name_1` can be the Welsh name with the English in `name_2` (`Heol yr Ysgol` / `School Road`). Search both.
- `length` is in metres (`length_uom = 'm'` on every link) and matches `ST_Length(geometry)` to within 1 m.
- `primary_route` and `trunk_road` are booleans.
- OS: "Detailed turn-by-turn routing is not supported in OS Open Roads" and "OS Open Roads is not suitable for use for in-vehicle navigation systems." There are no turn restrictions or one-way flags.

## Recipes

Network length by road classification, in km:

```sql
SELECT road_classification, count(*) AS links, round(sum(length) / 1000) AS km
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-roads/road_link/road_link.parquet')
GROUP BY 1 ORDER BY km DESC;
```

Junctions of the M4, west to east:

```sql
INSTALL spatial; LOAD spatial;
SELECT junction_number, ST_X(geometry) AS easting, ST_Y(geometry) AS northing
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-roads/motorway_junction/motorway_junction.parquet')
WHERE junction_number LIKE 'M4 %'
ORDER BY easting;
```

## Provenance

`tools/build_product.py` in the [source repository](https://github.com/portolan-mirrors/os-opendata), from OS's GeoPackage, every column kept except the GeoPackage `fid`.
