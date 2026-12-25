# Ordnance Survey OpenData (Great Britain)

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/catalog.json) · [Source repository](https://github.com/portolan-mirrors/os-opendata) · [Report a problem](https://github.com/portolan-mirrors/os-opendata/issues) · [Hosting page](https://source.coop/portolan-mirrors/os-opendata)

License: [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). OS: "The terms and conditions on which the OS OpenData Download products are made available are contained within the Open Government Licence" ([terms](https://docs.os.uk/os-downloads/resources/site-resources/terms-and-conditions)). Attribution: **Contains OS data © Crown copyright and database right**, with the year of the release. Code-Point Open and OS Open Names carry Royal Mail and National Statistics lines as well. Each collection's `attribution` is the statement from OS's `licence.txt` for that product; Open Zoomstack's download has none, so its attribution is OS's general statement with the release year.

Mirror of [Ordnance Survey OpenData](https://www.ordnancesurvey.co.uk/products/open-data), Great Britain's national open base map: OS Open Zoomstack, Open Roads, Boundary-Line, Open UPRN, Open USRN, Terrain 50, Open Rivers, Code-Point Open, Open Names, Open Built Up Areas and Open Greenspace, converted from the OS Downloads API to GeoParquet (in British National Grid), PMTiles and COG with OS's column names and values unchanged, under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Each collection records the OS version it holds and is refreshed when OS publishes a new one. Start with the [agent guide](AGENTS.md).

OS describes OS OpenData as "a portfolio of free digital geospatial datasets covering Great Britain, available for unrestricted, free commercial and personal reuse under the Open Government Licence (OGL)" ([OS OpenData](https://www.ordnancesurvey.co.uk/products/open-data)). The products here are the base layers most other British public data is mapped against: the road and river networks, administrative and electoral boundaries, postcodes, place names, built-up areas, greenspace and terrain, and the UPRN and USRN identifiers that address and street records use.

## Collections

| Collection | OS version | Size | OS update frequency | Docs |
|---|---|---|---|---|
| [OS Open Zoomstack](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-zoomstack/collection.json) | 2026-12 | 21 layers | This product is updated every six months in June and December. | [README](open-zoomstack/README.md) · [AGENTS.md](open-zoomstack/AGENTS.md) |
| [OS Open Roads](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-roads/collection.json) | 2026-10 | 3 layers | This product is updated every six months in April and October. | [README](open-roads/README.md) · [AGENTS.md](open-roads/AGENTS.md) |
| [Boundary-Line](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/boundary-line/collection.json) | 2026-10 | 18 layers | Boundary-Line is updated and released twice a year, in May and October. | [README](boundary-line/README.md) · [AGENTS.md](boundary-line/AGENTS.md) |
| [OS Open UPRN](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-uprn/collection.json) | 2026-12 | 41,756,118 rows | This product is updated every six weeks, in-line with the AddressBase Epoch dates | [README](open-uprn/README.md) · [AGENTS.md](open-uprn/AGENTS.md) |
| [OS Terrain 50](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/terrain-50/collection.json) | 2026-07 | 1 COG | This product is updated annually in July. | [README](terrain-50/README.md) · [AGENTS.md](terrain-50/AGENTS.md) |
| [OS Open Rivers](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-rivers/collection.json) | 2026-10 | 2 layers | This product is updated every six months in April and October. | [README](open-rivers/README.md) · [AGENTS.md](open-rivers/AGENTS.md) |
| [OS Open USRN](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-usrn/collection.json) | 2026-12 | 1,773,769 rows | This product is updated monthly. | [README](open-usrn/README.md) · [AGENTS.md](open-usrn/AGENTS.md) |
| [Code-Point Open](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/code-point-open/collection.json) | 2026-11 | 1,749,385 rows | This product is updated quarterly in February, May, August and November. | [README](code-point-open/README.md) · [AGENTS.md](code-point-open/AGENTS.md) |
| [OS Open Names](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-names/collection.json) | 2026-10 | 3,050,396 rows | This product is updated quarterly in January, April, July, October. | [README](open-names/README.md) · [AGENTS.md](open-names/AGENTS.md) |
| [OS Open Built Up Areas](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-built-up-areas/collection.json) | 2026-04 | 3 layers | This product is updated every two years. | [README](open-built-up-areas/README.md) · [AGENTS.md](open-built-up-areas/AGENTS.md) |
| [OS Open Greenspace](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/open-greenspace/collection.json) | 2026-10 | 2 layers | This product is updated every six months in April and October. | [README](open-greenspace/README.md) · [AGENTS.md](open-greenspace/AGENTS.md) |

Every vector file is GeoParquet in EPSG:27700 (British National Grid, metres), so layers join on geometry without reprojecting; see [AGENTS.md](AGENTS.md) for the joins.

## Not mirrored

OS also lists these open products on the Downloads API; they are outside this catalog's scope (raster maps, products OS publishes for other agencies, and the large detailed vector sets): 1:250 000 Scale Colour Raster, GB Overview Maps, MiniScale, OS OpenMap - Local, OS VectorMap District, OS Open Linked Identifiers, OS Open TOID, and the British Geological Survey products the API also lists. None needs a key or a login.

## Related catalogs

- [Scotland SDI catalog (Portolan registry)](https://browser.portolan-sdi.org/#/external/storage.googleapis.com/carto-open-catalogs/scotland-sdi/main/catalog.json)
- [DataMapWales catalog (Portolan registry)](https://browser.portolan-sdi.org/#/external/storage.googleapis.com/carto-open-catalogs/wales-datamapwales/main/catalog.json)

## Provenance

- Producer: [Ordnance Survey](https://www.ordnancesurvey.co.uk/products/open-data), through the [OS Downloads API](https://api.os.uk/downloads/v1/products).
- Host: Portolan Mirrors (nissim@radiant.earth), from the [source repository](https://github.com/portolan-mirrors/os-opendata).
- The mirror checks every product's version each day and rebuilds only the products that changed; see [How this mirror stays current](https://github.com/portolan-mirrors/os-opendata#how-this-mirror-stays-current).
