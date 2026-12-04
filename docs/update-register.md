# Sansad Data — update register

Living implementation and review register. Update this file whenever a finding is accepted, deferred, implemented or verified. A code commit is not proof of live collection or publication.

Status: OPEN = accepted, not implemented; PARTIAL = some implementation; COMMITTED = code exists, verification pending; VERIFIED = evidence recorded; DEFERRED = deliberately postponed. P0 critical, P1 important, P2 improvement, P3 optional.

## v0.5 reliability

Development branch: v0.5-reliability. Commit b0250efe010b1b6d48da34727f56289eb4d56a2e passed push validation ([run](https://github.com/aalsiyodha/sansad-data/actions/runs/47292574679)). Live collection/publication not established by that run. Main remains v0.4 until promotion.

| ID | Priority | Item | Status | Acceptance evidence needed |
|---|---|---|---|---|
| R01 | P0 | Bounded retries, shared HTTP utilities, pagination and coverage guards | COMMITTED | Live LS/RS response and regression tests |
| R02 | P0 | Separate RTI Wiki and official raw snapshots; canonical promotion | COMMITTED | Failed refresh leaves main unchanged |
| R03 | P0 | Preserve existing person IDs; deterministic new provisional IDs; explicit reconciliation paths | COMMITTED | Before/after ID comparison |
| R04 | P1 | Persistent deduplicated reconciliation queue and efficient lookups | COMMITTED | Repeated run and ambiguity fixtures |
| R05 | P1 | Membership schema, provenance types and evidence requirement | COMMITTED | Schema tests, no invented dates |
| R06 | P1 | Dynamic catalogue attribution and expanded exports | COMMITTED | Links, counts and checksums match files |
| R07 | P1 | CSV external IDs, party membership provenance, atomic exports | COMMITTED | Cross-format consistency |
| R08 | P0 | Immutable catalogue references | PARTIAL | Resolve every download at actual published revision; mutable discovery URLs clearly labelled |
| R09 | P1 | Freshness, failed attempt telemetry, rejected records, per-source status | PARTIAL | Failed run leaves prior success intact and records failure |
| R10 | P1 | Reduce person-level provenance churn; stable constituency matching without breaking IDs | OPEN | One-member change does not rewrite unrelated facts |
| R11 | P1 | Question bulk release verification and source pinning | PARTIAL | Full current import, counts, manifest and downloadable release verified |
| R12 | P1 | Source registry schema and pin drift checks | OPEN | Invalid registry and changed pins rejected |
| R13 | P2 | Geographic state normalization, boundary vintage and sliver flags | COMMITTED | Licensed real polygons and coverage tests; retain small intersections |
| R14 | P0 | Pagination and clean rebuild regression tests | COMMITTED | Successful CI; expand HTTP/retry and failure fixtures |
| R15 | P1 | Weekly workflow integration and safe Git publication | COMMITTED | Manual live refresh on main succeeds |
| R16 | P0 | v0.5 promotion | OPEN | Review diff, successful CI, explicit live validation and rollback plan |
| R17 | P1 | KMI official member crosswalk, seat universe, controlled state codes | OPEN | Verified joins and coverage; ambiguous records unresolved |
| R18 | P2 | Full standards conformance, SQLite and Datasette Lite | OPEN | Validate against upstream specifications and assess cost |
| R19 | P2 | Conditional HTTP requests and dependency lockfiles | OPEN | Test supported endpoints and reproducible installs |
| R20 | P2 | Browser impersonation transport | DEFERRED | Only consider if ordinary HTTP demonstrably fails and source access policies allow |
| R21 | P1 | Identity redirects, field-level source precedence and merge history | OPEN | Reviewed reversible merges; no automatic fuzzy merges |
| R22 | P1 | README v0.5 | COMMITTED | Public README updated on development branch; publish with release |

## User experience and accessibility (next cycle)

| ID | Priority | Item | Status | Acceptance target |
|---|---|---|---|---|
| U01 | P0 | Independent first-time user audit | VERIFIED | Initial external review received 2026-12-04; five personas evaluated, repeat after improvements |
| U02 | P0 | Clear public landing page and concise README | OPEN | Purpose, actual availability, freshness and trust understandable immediately |
| U03 | P0 | Dataset discovery and direct download links | OPEN | Nontechnical user downloads CSV in 30 seconds; no dead links |
| U04 | P1 | Developer quickstart and runnable Python/JavaScript examples | OPEN | First useful integration within five minutes |
| U05 | P1 | Free static GitHub Pages data catalogue | OPEN | Search/filter datasets, show formats, counts, sources, freshness, availability and links |
| U06 | P1 | Simple data preview and field definitions | OPEN | Find an MP's constituency/party and understand record limitations |
| U07 | P1 | Trust and methodology | OPEN | Explain provenance, dates, provisional identities, corrections, licensing and coverage |
| U08 | P1 | Clear distinction between available, pending and planned datasets | OPEN | No claims of unpublished bulk data or unverified live coverage |
| U09 | P1 | Repository navigation and documentation organisation | OPEN | Obvious paths for users vs contributors, minimal jargon |
| U10 | P1 | Mobile-first, keyboard accessible, lightweight interface | OPEN | No login, paid server, ads or unnecessary graphics |
| U11 | P1 | End-to-end user journeys and link checks | OPEN | Find MP, download data, locate questions, integrate data, check freshness; record failures |
| U12 | P2 | Compare international open-data portals and reference UX | OPEN | Specific reusable practices, not unnecessary infrastructure |

## First-user review — 2026-12-04

External review baseline (reviewer's scores, not independent usability trials): experienced developer 6/10; beginner 3/10; journalist/researcher 5/10; civic-tech builder 5/10; ordinary citizen 1/10. Reported obstacles: raw-file navigation, unexplained party abbreviations, overlapping representations, missing examples/dictionary, stale README, unclear freshness. The repository manifest was independently inspected: 393,513 question observations across LS13–18. Reviewer reports release questions-616e29b9bbff0fa0 with 13 assets; release download and checksums remain to be independently verified. A roster status timestamp is not proof of official verification.

The following refinements supplement U02–U12; implement as one user-experience cycle rather than duplicate work.

| ID | Priority | Item | Status | Acceptance target |
|---|---|---|---|---|
| U13 | P0 | Correct README availability and lead with direct downloads | OPEN | Verified manifest counts, source dates and tested release links; explain LS/RS and snapshot caveats |
| U14 | P0 | Data dictionary and party-code glossary | OPEN | Fields, types, examples, null semantics, source labels and unresolved identities documented |
| U15 | P0 | Human-readable DATASETS.md generated from catalogue | OPEN | Counts, formats, dates, sources, direct links and availability derived from verified publication |
| U16 | P1 | Simple runnable pandas/JS examples and research notebook | OPEN | Load pinned member and question files; no verified identity claim from name-only joins |
| U17 | P1 | Data-model and standards documentation | OPEN | Explain raw, canonical and export representations; retain backward compatibility |
| U18 | P1 | Semantic release/version policy, CHANGELOG, human-readable release titles | OPEN | Preserve existing immutable release tags and checksums; distinguish code version and dataset revision |
| U19 | P1 | Requirements file and one documented build command | OPEN | Clean checkout runs offline validation; remove redundant commands |
| U20 | P1 | Citation guide and upstream credit | OPEN | Cite dataset version, retrieval date, source and licence; link official contact directory |
| U21 | P1 | Bulk CSV and history storage migration | OPEN | Verified release assets before removing working-tree files; preserve links or redirects; no destructive git history rewrite |
| U22 | P1 | Static searchable roster and question sample preview | OPEN | Lightweight mobile/keyboard-friendly catalogue, no server; distinguish published data and planned PIN lookup |
| U23 | P0 | Visible freshness and verification caveats | OPEN | Separate source retrieval, last successful publication, data coverage and independent verification; no inferred vacancy counts |
| U24 | P2 | Maintenance and contributor continuity | OPEN | CONTRIBUTING, documented recovery/runbook and low-maintenance ownership |
| U25 | P1 | Verify reported question release and improve discovery | OPEN | Download manifest and assets, verify checksums and cross-format counts; then update README/catalogue |

## Future datasets

ParliamentWatch committee metadata (new RS endpoint, correct term attribution), debates, elections, affidavits, MPLADS, PIN/constituency mapping and state legislatures. Prioritize validated source coverage and rights, weekly updates, low infrastructure cost.

## Change history

- 2026-12-04: recorded consolidated reliability work and first-time user experience goals. Initial independent first-user review recorded in the section above. Statuses reflect code commits, not blanket acceptance or successful live operation.
