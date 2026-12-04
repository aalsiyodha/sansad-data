# Sansad Data — update register

Living implementation and review register. Update this file whenever a finding is accepted, deferred, implemented or verified. A code commit is not proof of live collection or publication.

Status: OPEN = accepted, not implemented; PARTIAL = some implementation; COMMITTED = code exists, verification pending; VERIFIED = evidence recorded; DEFERRED = deliberately postponed. P0 critical, P1 important, P2 improvement, P3 optional.

## v0.5 reliability

Development branch: v0.5-reliability. Commit b0250efe010b1b6d48da34727f56289eb4d56a2e passed push validation ([run](https://github.com/aalsiyodha/sansad-data/actions/runs/47292574679)). Live collection/publication not established by that run. Historical note: main was subsequently promoted to v0.5.1.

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
| R16 | P0 | v0.5 promotion | PARTIAL | Review diff, successful CI, explicit live validation and rollback plan |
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
| U02 | P0 | Clear public landing page and concise README | PARTIAL | Purpose, actual availability, freshness and trust understandable immediately |
| U03 | P0 | Dataset discovery and direct download links | PARTIAL | Nontechnical user downloads CSV in 30 seconds; no dead links |
| U04 | P1 | Developer quickstart and runnable Python/JavaScript examples | COMMITTED | First useful integration within five minutes |
| U05 | P1 | Free static GitHub Pages data catalogue | DEFERRED | Search/filter datasets, show formats, counts, sources, freshness, availability and links |
| U06 | P1 | Simple data preview and field definitions | COMMITTED | Find an MP's constituency/party and understand record limitations |
| U07 | P1 | Trust and methodology | COMMITTED | Explain provenance, dates, provisional identities, corrections, licensing and coverage |
| U08 | P1 | Clear distinction between available, pending and planned datasets | COMMITTED | No claims of unpublished bulk data or unverified live coverage |
| U09 | P1 | Repository navigation and documentation organisation | COMMITTED | Obvious paths for users vs contributors, minimal jargon |
| U10 | P1 | Mobile-first, keyboard accessible, lightweight interface | DEFERRED | No login, paid server, ads or unnecessary graphics |
| U11 | P1 | End-to-end user journeys and link checks | OPEN | Find MP, download data, locate questions, integrate data, check freshness; record failures |
| U12 | P2 | Compare international open-data portals and reference UX | OPEN | Specific reusable practices, not unnecessary infrastructure |

## First-user review — 2026-12-04

External review baseline (reviewer's scores, not independent usability trials): experienced developer 6/10; beginner 3/10; journalist/researcher 5/10; civic-tech builder 5/10; ordinary citizen 1/10. Reported obstacles: raw-file navigation, unexplained party abbreviations, overlapping representations, missing examples/dictionary, stale README, unclear freshness. The repository manifest was independently inspected: 393,513 question observations across LS13–18. Reviewer reports release questions-616e29b9bbff0fa0 with 13 assets; release download and checksums remain to be independently verified. A roster status timestamp is not proof of official verification.

The following refinements supplement U02–U12; implement as one user-experience cycle rather than duplicate work.

| ID | Priority | Item | Status | Acceptance target |
|---|---|---|---|---|
| U13 | P0 | Correct README availability and lead with direct downloads | PARTIAL | Verified manifest counts, source dates and tested release links; explain LS/RS and snapshot caveats |
| U14 | P0 | Data dictionary and party-code glossary | PARTIAL | Fields, types, examples, null semantics, source labels and unresolved identities documented |
| U15 | P0 | Human-readable DATASETS.md generated from catalogue | COMMITTED | Counts, formats, dates, sources, direct links and availability derived from verified publication |
| U16 | P1 | Simple runnable pandas/JS examples and research notebook | PARTIAL | Load pinned member and question files; no verified identity claim from name-only joins |
| U17 | P1 | Data-model and standards documentation | COMMITTED | Explain raw, canonical and export representations; retain backward compatibility |
| U18 | P1 | Semantic release/version policy, CHANGELOG, human-readable release titles | PARTIAL | Preserve existing immutable release tags and checksums; distinguish code version and dataset revision |
| U19 | P1 | Requirements file and one documented build command | COMMITTED | Clean checkout runs offline validation; remove redundant commands |
| U20 | P1 | Citation guide and upstream credit | COMMITTED | Cite dataset version, retrieval date, source and licence; link official contact directory |
| U21 | P1 | Bulk CSV and history storage migration | OPEN | Verified release assets before removing working-tree files; preserve links or redirects; no destructive git history rewrite |
| U22 | P1 | Static searchable roster and question sample preview | PARTIAL | Lightweight mobile/keyboard-friendly catalogue, no server; distinguish published data and planned PIN lookup |
| U23 | P0 | Visible freshness and verification caveats | COMMITTED | Separate source retrieval, last successful publication, data coverage and independent verification; no inferred vacancy counts |
| U24 | P2 | Maintenance and contributor continuity | PARTIAL | CONTRIBUTING, documented recovery/runbook and low-maintenance ownership |
| U25 | P1 | Verify reported question release and improve discovery | OPEN | Download manifest and assets, verify checksums and cross-format counts; then update README/catalogue |

## Second first-user evaluation — 2026-12-04

A second external evaluation (Sansad Data: A First-User Evaluation, PDF, chapters 1–9) reports scores 6/10 developer, 3/10 beginner, 5/10 researcher, 4/10 civic-tech entrepreneur, 2/10 citizen; mean 4/10. Reviewer reports cloning main, running 14 tests successfully and four scripts, downloading release Parquet and querying 393,513 question records. Reported corpus coverage 1999-11-29 through 2026-08-12; LS13–18 end dates respectively 2004-02-05, 2009-02-26, 2014-02-21, 2019-02-13, 2024-02-09, 2026-08-12. These are external test results, not independent release verification by the maintainer. Full v0.5 failure-path testing and record-level accuracy were outside the review's scope. Release asset counts differ between reviewers; verify actual manifest/assets rather than relying on either count.

Most recommendations reinforce U02–U25; do not duplicate implementation. Additional acceptance refinements:

| ID | Priority | Item | Status | Acceptance target |
|---|---|---|---|---|
| U26 | P0 | Dataset-specific coverage and freshness | COMMITTED | Measure min/max source dates and distinguish import, publication, source coverage and independent verification; explicitly flag stale pinned corpus |
| U27 | P0 | Explain data semantics and blocked joins | COMMITTED | Explain RS blank constituency, LS seat-count gap without assuming vacancies, complete:false, provisional IDs, starred/unstarred and session fields; state question-to-person attribution unresolved |
| U28 | P1 | Small browser-preview samples | COMMITTED | Deterministically generate 100 records per question term; mark as sample, include schema and source revision |
| U29 | P1 | Three runnable teaching examples | PARTIAL | Member counts, ministry trends, keyword questions with official PDF links; run against pinned assets in CI, avoid unsupported joins |
| U30 | P1 | Repository discovery and correction template | PARTIAL | Appropriate topics, clear About and actual homepage link only after deployment; structured correction issue template |
| U31 | P1 | Transparent workflow status and measured quality report | PARTIAL | Explain historical failures without hiding them; link current CI and per-source freshness; quarterly measured quality metrics, not invented verification |
| U32 | P1 | Machine-readable citation | COMMITTED | CITATION.cff with accurate project and version metadata, upstream credit and dataset citation instructions |
| U33 | P2 | Zenodo DOI for stable dataset versions | DEFERRED | Verify service requirements and rights, archive immutable assets with correct attribution; no DOI claim until minted |
| U34 | P2 | Hindi introduction and accessible bilingual labels | COMMITTED | Short README.hi.md and clear links to official Hindi documents; do not promise complete bilingual corpus |
| U35 | P2 | Browser-based query option | DEFERRED | Assess Datasette Lite/SQLite export, bandwidth and browser limits; optional, no hosted API dependency |
| U36 | P1 | Link upstream browsing | PARTIAL | Verify links to Know More India and official portals; focus Sansad Data on reusable infrastructure rather than duplicating full civic applications |
| U37 | P3 | Optional all-question archive | DEFERRED | Only add if users need it; avoid redundant release storage when existing Parquet/DuckDB/per-term CSV.gz suffice |

Decision notes: retain stable immutable tags, improve display titles; no name-only attribution; prioritize reliable person crosswalk as P0/P1 even though the review labels enrichment P2. Do not treat roster import date as verified current membership. Avoid claims that every document URL resolves or every party code is expanded without checking. Do not publish arbitrary deadlines, false freshness badges or rerun old failing commits simply to make historical CI look green. Static catalogue and modest roster preview preferred over a competing parliamentary monitoring product. Keep standards documentation separate from user quickstart. No paid infrastructure.

## Agent-first integration — v0.5.1

GitHub Pages is optional, not a dependency or priority. Existing static preview code is retained for manual use; standard publication focuses on repository data and documentation. No MCP/API server required.

| ID | Priority | Item | Status | Acceptance evidence |
|---|---|---|---|---|
| A01 | P0 | AGENTS.md task-oriented repository map and safe consumer rules | COMMITTED | Agent finds the right dataset without reading collectors |
| A02 | P0 | llms.txt and generated llms-full.txt | COMMITTED | Index links resolve after main promotion; generated content stays synchronized |
| A03 | P0 | Catalogue schema and asset checksum validation | COMMITTED | CI validates actual files, rejects duplicate IDs and unsafe paths |
| A04 | P1 | Pinned integration recipes and checksum-verifying download example | COMMITTED | Offline fixtures and actual pinned download tests |
| A05 | P1 | Agent onboarding regression check | OPEN | Fresh agent independently integrates directory and questions without unsupported joins |
| A06 | P2 | Optional MCP/OpenAPI | DEFERRED | Only introduce if a concrete requirement exceeds static files |

v0.5.1 commit 21fbc7f0ee69031e4a690e1ff96c7eb6023453b5 passed roster, question compile and catalogue preview workflows ([roster](https://github.com/aalsiyodha/sansad-data/actions/runs/47300565193), [questions](https://github.com/aalsiyodha/sansad-data/actions/runs/47300565164), [preview](https://github.com/aalsiyodha/sansad-data/actions/runs/47300565265)). This establishes offline checks only, not live collection or a full bulk release test. Agent documentation changes require new CI. Main subsequently promoted; live source verification remains distinct.

## v0.6 — reusable member and geography enrichment

| ID | Priority | Item | Status | Acceptance evidence |
|---|---|---|---|---|
| E01 | P0 | Publicly designated parliamentary and non-government correspondence addresses | COMMITTED | Successful official listing collection, unique identity matching, per-address provenance; no guessed or private addresses |
| E02 | P0 | Former MPs and historical memberships | PARTIAL | LS18 source status and terms exported; broader LS/RS historical sources validated; no inference of current email activity |
| E03 | P0 | Portrait URLs and rights | COMMITTED | Source-pinned LS18 export, counts, correct identity; no image copying without rights |
| E04 | P0 | PIN-to-constituency polygon intersection | COMMITTED | Candidate build with 543 seats, national postal coverage, current Assam/J&K geometry, source hashes, ambiguity metrics |
| E05 | P0 | Publish validated reusable PIN dataset and seat crosswalk | PARTIAL | Reviewed source rights, geographic sample validation, unresolved seat labels flagged; no claim of exact voter eligibility |
| E06 | P1 | Historical contact sources | OPEN | Public correspondence designation and date; distinguish former office, current office and stale listing |

Keep contact observations separate from roster membership; current and former status must be explicit and dated. Consumers must verify source revision. No bulk mobile numbers, residential addresses or unrelated private accounts. Portrait URL references do not convey copyright. Approximate geography has subsequently been published with explicit independent-verification caveats.

## Future datasets

ParliamentWatch committee metadata (new RS endpoint, correct term attribution), debates, elections, affidavits, MPLADS, PIN/constituency mapping and state legislatures. Prioritize validated source coverage and rights, weekly updates, low infrastructure cost.

## Change history

- 2026-12-04: recorded consolidated reliability work and first-time user experience goals. Initial independent first-user review recorded in the section above. Statuses reflect code commits, not blanket acceptance or successful live operation.

## Documentation review — 2026-12-04
Published baseline verified against catalogue: 545 profiles, 1,095 term observations, 19,312 PINs and versioned legislative model. Two licensed portraits published; complete archives, contact coverage and canonical joins remain unresolved. README, documentation index, benchmark location and generated agent reference updated; retain all public dataset paths.
