# Grade: D (pass 1)

Two invented claims cap an otherwise strong catalog at D: an unsourced explanation of Terrain 50's low values, and a Names guide that promised the column description lists every value.

| Area | Grade | Main reason |
|---|---|---|
| Machine contract | B | rashid: 0 errors, one documented warning (PTL-CAT-001, Zoomstack's 21 items) |
| Honesty | D | 2 invented claims (F1, F2); dated hand-written counts (F4) |
| Documentation | A | Generated READMEs and hand-written AGENTS.md at every level |
| Access | A | 37 of 39 blocks pass; the 2 failures are runner artefacts (F3) |
| Visuals | A | 11 thumbnails viewed and passing; several data-driven styles each |
| Organization | A | One collection per OS product, layers as items |
| Maintenance | A | `updated` from builds, `via` to OS pages, contact and navigation links |
| Concision | A | No near-duplicate docs |

Computation: [report.json](report.json) `computation`.

## A and A+ requirements not met

- A+ `rashid-clean`: one warning (PTL-CAT-001).
- A+ `candid`: no suggested uses grounded in named applications.

## Findings

1. F1 (invented, Terrain 50 AGENTS.md): "a few low values are real, below-datum land or local artefacts at tile edges" has no source. Fix: state the measured cells and that OS does not explain them.
2. F2 (invented, Open Names AGENTS.md): "Copy values from the column description, which uses the data's spelling" while a populated value was missing from it. Fix: mark absent codes, list undocumented values, and show part matching.
3. F3 (minor, access): two long UPRN joins fail in the collector because of DuckDB's progress bar. Fix: `SET enable_progress_bar = false`.
4. F4 (minor, drift-prone): hand-written counts in the guides. Fix: keep version qualifiers and queries.
5. F5 (minor): PTL-CAT-001 warning, accepted in docs/conformance.md.
6. F6 (minor): Open Rivers "centre lines" for lakes is unsupported. Fix: state the measured count.

## Not checked

- Shell blocks (Terrain 50 `gdallocationinfo`) are not run by the collector; I ran them by hand and they print the stated values.
- Graded on the local tree with the data files symlinked in; [facts.json](facts.json).
