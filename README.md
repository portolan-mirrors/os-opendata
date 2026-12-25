# Ordnance Survey OpenData (Great Britain): Portolan mirror

A [Portolan](https://www.portolan-sdi.org/) catalog of eleven [OS OpenData](https://www.ordnancesurvey.co.uk/products/open-data)
products from Ordnance Survey, Great Britain's national mapping agency. Vector products are
GeoParquet in British National Grid (EPSG:27700) with PMTiles map tiles; OS Terrain 50 is one
cloud-optimised GeoTIFF. Every collection has data-driven styles, a thumbnail and documentation,
and records the OS version it holds.

- Catalog: <https://data.source.coop/portolan-mirrors/os-opendata/catalog.json>
- Hosting page: <https://source.coop/portolan-mirrors/os-opendata>
- Data browser: <https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/os-opendata/catalog.json>
- Request: [portolan-data#115](https://github.com/portolan-sdi/portolan-data/issues/115)
- Contact: nissim@radiant.earth

| Collection | OS product | Layout |
|---|---|---|
| `open-zoomstack` | OS Open Zoomstack | 21 GeoPackage layers as items, plus OS's own vector tiles as PMTiles |
| `open-roads` | OS Open Roads | road links, road nodes, motorway junctions |
| `boundary-line` | Boundary-Line | 18 administrative and electoral boundary layers |
| `open-uprn` | OS Open UPRN | one GeoParquet of every UPRN |
| `open-usrn` | OS Open USRN | one GeoParquet of every USRN |
| `code-point-open` | Code-Point Open | one GeoParquet of every postcode unit |
| `open-names` | OS Open Names | one GeoParquet of named places |
| `open-rivers` | OS Open Rivers | watercourse links and hydro nodes |
| `open-built-up-areas` | OS Open Built Up Areas | built up areas and their extents |
| `open-greenspace` | OS Open Greenspace | greenspace sites and access points |
| `terrain-50` | OS Terrain 50 | one 50 m float32 COG, plus relief and hillshade overviews |

## License

OS OpenData is released under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
OS: "The terms and conditions on which the OS OpenData Download products are made available are
contained within the Open Government Licence" ([OS Downloads terms](https://docs.os.uk/os-downloads/resources/site-resources/terms-and-conditions)),
and "The OS copyright attribution statement required under the Open Government Licence can be found
in the licence file downloaded with the data". Each collection's `attribution` field copies that
statement from the product's `licence.txt`. Most products carry one line, for example Open Rivers':

> Contains OS data © Crown Copyright and database rights 2026.

Code-Point Open and Open Names add two, because they include third-party data:

> Contains Royal Mail data © Royal Mail copyright and database right 2026.
> Contains National Statistics data © Crown copyright and database right 2026

Terrain 50's `licence.txt` has only "© Crown copyright and database right 2026."; its attribution
prefixes "Contains OS data", the wording of OS's general statement. Open Zoomstack's zip has no
`licence.txt`, so its attribution is that general statement with the release year. Open USRN's
`licence.txt` adds a condition, kept word for word: "Where you use data relating to Scotland you
must also include the following acknowledgement: This product contains data created and maintained
by Scottish Local Government." The styles carry the same
attribution as their collection.

## How this mirror stays current

OS publishes each product on its own cadence: Open USRN monthly, Open UPRN every six weeks with
AddressBase, Code-Point Open and Open Names quarterly, Roads, Rivers, Greenspace and Boundary-Line
twice a year, Zoomstack every six months, Terrain 50 yearly and Built Up Areas every two years.
The [Sync workflow](.github/workflows/sync.yml) runs every day with no person or agent involved:

1. **Probe** (3 requests per product, a few kB): read each product's record and downloads listing
   from the [OS Downloads API](https://api.os.uk/downloads/v1/products) (no key needed) and the
   release time of its file. Compare the version, file name, size and md5 with
   [`tools/upstream.json`](tools/upstream.json). Most days the run stops here.
2. **Rebuild**, only for the products that changed, one at a time: download the file and check
   its md5, convert it with [`tools/build_product.py`](tools/build_product.py) (which stops if a
   GeoPackage's layers changed), and copy the outgoing GeoParquet or COG, server-side, to
   `<collection>/versions/<old OS version>/`, where it is listed as an `archive` asset and never
   overwritten. Then regenerate the metadata, `items.parquet` and the thumbnail, upload the new data,
   and publish the metadata, all through the org-wide Source Cooperative OIDC role. No secret is
   stored.
3. **Commit**: a separate job with no cloud credentials commits the new metadata, the build
   reports and `tools/upstream.json`. A product that fails is restored and retried the next day,
   and the run opens an issue.

`workflow_dispatch` takes product ids to rebuild by hand and a dry-run switch that builds and
regenerates without writing anything. A [Docs check](.github/workflows/docs-check.yml) runs every
documented query against the bucket each week, runs rashid on the published catalog, and opens an
issue when either fails.

## Not mirrored

The OS Downloads API also offers raster maps (1:250 000 Scale Colour Raster, GB Overview Maps,
MiniScale), OS OpenMap - Local, OS VectorMap District, OS Open Linked Identifiers, OS Open TOID
and products published for the British Geological Survey under BGS's own terms. They are outside
this catalog's scope for now; none needs a key or a login.

## Working on it

See [AGENTS.md](AGENTS.md) for the generators, the rebuild commands and the publish path, and
[docs/conformance.md](docs/conformance.md) for the validator gate.
