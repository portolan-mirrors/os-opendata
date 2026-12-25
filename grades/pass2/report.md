# Grade: A (pass 2)

No invented claims and all 39 documented queries return their stated results against the published files; two areas at B (one documented rashid warning, dated hand-written counts) are lifted by six areas at A.

| Area | Grade | Main reason |
|---|---|---|
| Machine contract | B | rashid: 0 errors, 1 documented warning (PTL-CAT-001) |
| Honesty | B | 0 invented claims of 71 checked; some dated counts lack a query (F1) |
| Documentation | A | READMEs and AGENTS.md at every level, product-specific |
| Access | A | 39 of 39 SQL blocks pass; cross-collection joins |
| Visuals | A | 11 thumbnails viewed and passing; data-driven styles |
| Organization | A | One collection per OS product |
| Maintenance | A | Generated docs, `updated`, `via`, contact, daily sync |
| Concision | A | No near-duplicate docs |

Computation: [report.json](report.json) `computation`.

## A+ requirements not met

- `rashid-clean`: PTL-CAT-001 (Zoomstack's 21 items).
- `candid`: no suggested uses grounded in named applications.

## Findings

1. F1 (minor, drift-prone): dated counts without a query in the Names and Boundary-Line guides. Fix: pair each with its query.
2. F2 (minor): PTL-CAT-001, accepted in docs/conformance.md.
3. F3 (minor): no named real-world uses. Fix: add documented applications.

Pass-1 findings F1 to F3 and F6 are fixed: the Terrain 50 low-cell claim now gives the measured minimum and a command, the Names guide marks absent codes and lists the undocumented value, and the long queries turn off DuckDB's progress bar.

## Not checked

The three Terrain 50 shell blocks are not run by the collector; I ran them by hand and they print the stated values (1345.09997558594 and -134.899993896484). Graded on the local tree with the data files symlinked in; facts in [facts.json](facts.json).
