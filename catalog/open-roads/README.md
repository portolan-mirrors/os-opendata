# OS Open Roads

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-roads/collection.json) · [Source repository](https://github.com/portolan-mirrors/os-opendata) · [Report a problem](https://github.com/portolan-mirrors/os-opendata/issues) · [Hosting page](https://source.coop/portolan-mirrors/os-opendata)

License: [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Attribution, from OS's `licence.txt` in the download: **Contains OS data © Crown Copyright and database rights 2026.**

[Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data) OS Open Roads, version 2026-10: the road network of Great Britain as connected links and nodes, from motorways to country lanes. Mirrored from the [OS Downloads API](https://api.os.uk/downloads/v1/products/OpenRoads) as one GeoParquet item per GeoPackage layer, with PMTiles, values unchanged, under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Read the [agent guide](AGENTS.md) before you query.

## What the data describes

OS Open Roads is "a high-level view of the road network, from motorways to country lanes" (OS Downloads API product record). It is a link-and-node network: each `road_link` runs between two `road_node`s (`start_node`, `end_node`), and `motorway_junction` points carry the junction numbers. OS describes it as "a generalised product which is automatically simplified from Ordnance Survey large-scale data" ([OS Open Roads](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads)).

## Version

OS version **2026-10**, published on the OS download service on 2026-10-26 (`os:version` and `os:release_date` in [collection.json](collection.json)). OS: "This product is updated every six months in April and October." ([source](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads)). The mirror checks the OS Downloads API every day; see [How this mirror stays current](https://github.com/portolan-mirrors/os-opendata#how-this-mirror-stays-current).

## Contents

One item per GeoPackage table. Each item's `table:columns` describes its columns.

| Layer | Geometry | Rows | GeoParquet |
|---|---|---|---|
| [`motorway_junction`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-roads/motorway_junction/motorway_junction.json) | Point | 668 | `https://data.source.coop/portolan-mirrors/os-opendata/open-roads/motorway_junction/motorway_junction.parquet` |
| [`road_link`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-roads/road_link/road_link.json) | LineString | 3,980,725 | `https://data.source.coop/portolan-mirrors/os-opendata/open-roads/road_link/road_link.parquet` |
| [`road_node`](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-roads/road_node/road_node.json) | Point | 3,364,565 | `https://data.source.coop/portolan-mirrors/os-opendata/open-roads/road_node/road_node.parquet` |

## Columns

### `motorway_junction`

| Column | Type | Meaning |
|---|---|---|
| `id` | string | Unique identifier. For MotorwayJunction, this is a GUID, which is not persistent. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/motorwayjunction)) |
| `junction_number` | string | The motorway junction number designated by the national authority (Department for Transport), for example, M3 J9. Note: Where two Motorway Junctions meet, there are two features, for example, M3 J2 and M25 J12. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/motorwayjunction)) |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

### `road_link`

| Column | Type | Meaning |
|---|---|---|
| `id` | string | Unique identifier. For RoadLink this is a GUID, which is not persistent. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `fictitious` | boolean | Indicator that the centreline geometry of the link is a straight line with no intermediate control points – unless the straight line represents the geography in the resolution of the data set appropriately. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `road_classification` | string | Road classification uses a common system of route numbering, which is centrally administered for England and Wales by the Department for Transport. In all other respects, roads classification is a devolved matter outside of England. Values: `A Road`: A major road intended to provide large-scale transport links within or between areas.; `B Road`: A road intended to connect different areas and to feed traffic between A roads and smaller roads on the network.; `Classified Unnumbered`: Smaller roads intended to connect unclassified roads with A and B roads; often linking a housing estate or a village to the rest of the network. Note 1: These were ‘minor roads’ in ITN (retired OS product) and are sometimes known unofficially as C roads. Note 2: A Street may be assigned a local classification number by the local highways authority.; `Motorway`: A multi-carriageway public road connecting important cities, classified by the Department for Transport. A Motorway does not form part of the official road classification scheme as it is a Special Road. However, it has been included to allow them to be classified.; `Not Classified`: Roads that have not been assigned a road classification at national or local level by a designation authority.; `Unclassified`: Roads intended for local traffic. Note 1: The vast majority (60%) of roads in the UK fall within this category. Note 2: These may be designed unofficial local road classifications, for example, D, E, F and G roads.; `Unknown`: The classification of the road is unknown because the RoadLink is not a Motorway, A or B road, and the RoadLink has not been matched to any other road classification at national or local level. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `road_function` | string | A alternative classification of the Road based on its usage. Values: `A Road`: A major road intended to provide large-scale transport links within or between areas.; `B Road`: A road intended to connect different areas and to feed traffic between A roads and smaller roads on the network.; `Local Access Road`: A road intended for the start or end of a journey; it is not intended for through traffic but will be openly accessible.; `Local Road`: A public road that provides access to land and/or houses, usually named with addresses. Generally, not intended for through traffic.; `Minor Road`: A public road that provides interconnectivity to higher-classified roads or leads to a point of interest.; `Motorway`: A multi-carriageway public road connecting important cities.; `Restricted Local Access Road`: A road intended for the start or end of a journey; it is not intended for through traffic and will have a restriction on who can use it.; `Secondary Access Road`: A road that provides alternate/secondary access to property or land; it is not intended for through traffic. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `form_of_way` | string | A description of the RoadLink based on its form or function. Values: `Collapsed Dual Carriageway`: The geometry of the dual carriageway has collapsed; this occurs where they run parallel and are less than a defined distance apart, resulting in a single line representing both carriageways of a dual carriageway.; `Dual Carriageway`: A road consisting of two separate carriageways with separate flow directions. The carriageways are partitioned by physical features, such as a barrier and/or verge.; `Guided Busway`: A specially-constructed or modified route for passenger road vehicles that have been built or adapted to be steered by external means. Typically, along guided busways there is a raised kerb with a track along which small wheels protruding from the sides of the modified vehicle run. This classification is only for specific cases where buses run along specifically-designed tracks or channels that remove the need for steering.; `Roundabout`: A method of controlling traffic flow by allowing vehicles from a particular direction priority.; `Shared Use Carriageway`: Roads that have been altered for use principally by pedestrians, but may also provide some access for certain types of vehicles.; `Single Carriageway`: A road consisting of one carriageway with traffic in one or both directions. There may be more than one lane in either direction.; `Slip Road`: A link that provides exit from or entry to another link. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `road_classification_number` | string | The official road number assigned by the appropriate authority. Note: This includes at least one letter. For example, ‘A329(M)’. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `name_1` | string | The name of the RoadLink. Note 1: Where a road has a name in more than one language, this attribute will be the Welsh or Gaelic version. Note 2: Where a feature has more than one name, the language of each name is provided as a three-digit ISO 639-2 code ('eng', 'cym', 'gla'). ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `name_1_lang` | string | Language of `name_1` as a three-digit ISO 639-2 code (`cym` or `gla`); NULL when the road has one name. OS's definition of `name_1` explains the language codes. |
| `name_2` | string | The alternative name of the RoadLink, if any. Note 1: Where a road has a name in more than one language, this attribute will be the English version. Note 2: Where a feature has more than one name, the language of each name is provided as a three-digit ISO 639-2 code ('eng', 'cym', 'gla'). ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `name_2_lang` | string | Language of `name_2` as a three-digit ISO 639-2 code (`eng`); NULL when the road has one name. |
| `road_structure` | string | Identifies if this section of road passes through or over a physical structure, such as a tunnel or bridge. Values: `Road In Tunnel`: A road that passes underground or under water.; `Road On Bridge` (no rows in this release): A road that passes over a river, railway, road, or ravine on a structure. Note: This value is currently not populated. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `length` | float64 | The calculated length of the RoadLink in metres. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `length_uom` | string | Unit of `length`: `m` (metres) on every link. OS: "The calculated length of the RoadLink in metres." |
| `loop` | boolean | Indicates if the RoadLink feature connects back on itself by having the same start and end roadNode. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `primary_route` | boolean | States if the RoadLink forms part of the primary route network. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `trunk_road` | boolean | States if the RoadLink forms part of the trunk road network. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `start_node` | string | The node coincident with the first vertex of the geometry attribute. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `end_node` | string | The node coincident with the last vertex of the geometry attribute. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `road_number_toid` | string | Identifier of the Road feature that holds the information about the road classification number the RoadLink forms part of in the OS MasterMap Highways Network product. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `road_name_toid` | string | Identifier of the Road feature that holds the information about the road name the RoadLink forms part of in the OS MasterMap Highways Network product. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadlink)) |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

### `road_node`

| Column | Type | Meaning |
|---|---|---|
| `id` | string | Unique identifier. For RoadNode, this is a GUID, which is not persistent. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadnode)) |
| `form_of_road_node` | string | Description of the function of a road node in the road transport network. Values: `junction`: Road node where three or more road links connect.; `pseudo node`: Exactly two road links connect to the road node.; `road end`: Only one road link connects to the road node. It signifies the end of a road.; `roundabout`: The road node represents or is a part of a roundabout. ([OS definition](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification/feature-types/roadnode)) |
| `geometry` | geometry | Geometry in EPSG:27700 (OSGB36 / British National Grid), metres, as OS supplies it. |

## Quick start

```sql
INSTALL spatial; LOAD spatial;
SELECT "id", "junction_number"
FROM read_parquet('https://data.source.coop/portolan-mirrors/os-opendata/open-roads/motorway_junction/motorway_junction.parquet')
LIMIT 5;
```

More recipes, joins and quirks are in [AGENTS.md](AGENTS.md). Related collections: [OS Open USRN](../open-usrn/README.md), [OS Open Names](../open-names/README.md), [OS Open Zoomstack](../open-zoomstack/README.md).

## Map styles

| Style | Title | What it shows |
|---|---|---|
| `road-classification` (default) | Roads by classification | Road links coloured by road_classification: motorways in blue, A roads green, B roads orange, then the unnumbered classes. Main roads draw from zoom 0, B roads from 8, the rest from 11. Lines carry no legend in the data browser. |
| `road-function` | Roads by function | Road links coloured by road_function, OS's description of the road's role in the network. |
| `form-of-way` | Roads by form of way | Road links coloured by form_of_way: carriageway type, slip roads and roundabouts. |

## Known limitations

- "Detailed turn-by-turn routing is not supported in OS Open Roads" ([OS](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads))
- "OS Open Roads is not suitable for use for in-vehicle navigation systems." ([OS](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads))
- "Some features that display at higher resolutions are removed at the lower resolutions. For example, cul-de-sacs of less than a specified length are not supplied." ([OS](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-overview/os-open-roads-data))
- "The identifier is not persistent between product versions and there is therefore no change history information for features." ([OS](https://docs.os.uk/os-downloads/products/transport-network-portfolio/os-open-roads/os-open-roads-technical-specification))

## Provenance

- Producer: [Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data). Source: the [OS Downloads API](https://api.os.uk/downloads/v1/products/OpenRoads) (GeoPackage, GB).
- Processing: Downloaded `oproad_gpkg_gb.zip` (version 2026-10) from the [OS Downloads API](https://api.os.uk/downloads/v1/products/OpenRoads) and checked it against the API's md5 `0c7a04d0698268aeda5a717444f646d8`. Read each GeoPackage table with DuckDB `ST_Read` and kept every column except the GeoPackage's internal `fid`. Wrote Hilbert-sorted GeoParquet 1.1 in the source CRS (EPSG:27700) with a `bbox` covering column with gpio 1.8.0. Each file's row count is checked against the source feature count. PMTiles built with tippecanoe 2.82.0 (`-Z0 -z14 -r1 --drop-densest-as-needed`) from the GeoParquet, reprojected to Web Mercator, with a subset of the columns (listed on the `pmtiles` asset).
- Host: Portolan Mirrors (nissim@radiant.earth), built from the [source repository](https://github.com/portolan-mirrors/os-opendata).
