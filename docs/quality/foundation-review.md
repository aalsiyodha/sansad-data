# Foundation review — 2026-12-04

Reviewed main at 429dc5997ff0f5c98f8824eb88e47dd520f59a98. Scope: published catalogue, source status, documentation, integration example, legislative projection, geography, contact and activity collectors, catalogue validator, recent workflows. This is a targeted source and publication audit, not an exhaustive line-by-line security audit or independent accuracy certification.

## Published baseline

781 roster observations (540 LS, 241 RS), 545 LS18 profiles, 1,095 partial term observations, 393,513 question observations, 19,312 PINs, six national party records and 14 institutional contacts. Roster quality reports 781 provisional person IDs and zero independently verified official person IDs. Geography is approximate: 10,656 ambiguous PINs including four unmatched. Public member contacts, activity, debates, MPLADS and committee reports remain not published in the catalogue. Licensed portrait release has two images; official-source compact collection was running at review time. No MLA collection enabled.

## Acceptance register

| ID | Priority | Finding and required change | Acceptance evidence |
|---|---|---|---|
| F01 | P0 | Verified person crosswalk: official IDs, source IDs and evidence, reversible reviewed merges | Coverage by house/source; ambiguous matches rejected; no name-only merge |
| F02 | P0 | Seat crosswalk: edition-specific official codes to roster seats and memberships | 543-seat universe reconciled with documented unresolved/vacant seats; no false exact lookup |
| F03 | P0 | Public-role correspondence: official APIs, profiles and institutional channels; current table-only collector insufficient | Per-house source coverage, dated evidence, unique identities, no personal-contact aggregation |
| F04 | P0 | Publication consistency: jobs use different concurrency groups; competing pushes or pending cancellation remain possible | One publication coordinator or validated retry/rebuild against latest main; failure retains last good snapshot |
| F05 | P0 | Consumer contract: checksums and pinned reads exist; verify actual downloaded assets and relational semantics | Clean external consumer integration test, no broken links, immutable revision and last-good cache |
| F06 | P1 | Geography: 5.28 MB index exceeds example default 5 MB cap; coordinate lookup not yet shipped | Sharded/indexed export, documented explicit size limit, versioned point-in-polygon fixture tests |
| F07 | P1 | Freshness: status is roster-only, not independent current membership verification | Per-source attempt/success/change, source date, errors, coverage and checksum |
| F08 | P1 | Portraits and RS profiles: official archive only LS18 references, not public redistributable archive | Manifest with actual counts and missing records; source-specific rights, stable IDs, RS URL coverage |
| F09 | P1 | Legislative model: seat links null; gender may be absent; reservation/lineage empty; active term association needs historical safeguards | Schema and transition tests; preserve historic observations and immutable edition files |
| F10 | P1 | Independent activity imports failed to publish; hardcoded upstream main branch and partial manifest replacement are risks | Resolve default branches, retain old manifest entries on partial failure, verify ODbL notices and rows |
| F11 | P1 | Historical membership observations are derived from LS18 profiles, not full former-member roster | Reviewed LS/RS historical sources; dates and status evidence |
| F12 | P2 | Committee, election, debate and expenditure source adapters | Validated published files with provenance; no false completeness claims |
| F13 | P2 | Bulk storage: large CSVs in Git, duplicated versioned PIN files | Measured clone/download size, immutable releases; preserve compatibility URLs |
| F14 | P2 | Docs and schema consistency | Link audit, generated LLM reference check, data-specific schemas and measured record counts |
| F15 | P3 | Future assemblies and councils | Separate scoped collectors and term/boundary config; no present MLA collection |

## Consumer readiness

Ready with caveats: browse roster; search question metadata; show source-scoped LS profiles; display candidate PIN constituencies; list institutional party contacts. Not ready as a verified automatic pipeline: PIN/coordinates to current MP, exact person-level question attribution, full MP email delivery, complete former-member coverage. Applications should pin a revision, show source dates and candidate choices, cache last good data and link official sources.

Do not require a hosted API or paid infrastructure for these improvements. Keep data and application code independent. Move to application development once essential consumer contracts are stable; maintain outstanding source work independently.
