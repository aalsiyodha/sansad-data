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
| U01 | P0 | Independent first-time user audit | OPEN | Test five personas: developer, beginner, researcher/journalist, civic-tech builder, ordinary citizen |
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

## Future datasets

ParliamentWatch committee metadata (new RS endpoint, correct term attribution), debates, elections, affidavits, MPLADS, PIN/constituency mapping and state legislatures. Prioritize validated source coverage and rights, weekly updates, low infrastructure cost.

## Change history

- 2026-12-04: recorded consolidated reliability work and first-time user experience goals. No new user audit results yet. Statuses reflect code commits, not blanket acceptance or successful live operation.
