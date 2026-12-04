# Developer contract and update policy (v0.2)

## Consumer contract
Use the repository's data/catalog.json as the entry point. Dataset paths are repository-relative; use a Git commit SHA for reproducible downloads and main only for discovery. A catalog entry reports availability, format, record count where measured, byte size, SHA-256, source and schema version. Never assume that a registered source has been imported. No API key or database required for static files.

## Architecture
Source observations -> source-specific validation -> reviewed identity crosswalks -> canonical tables -> versioned exports. Preserve raw identifiers and provenance; retain distinct upstream licences and isolate share-alike collections. Public facts can be independently verified and represented in our own schema; do not assume public availability authorizes copying protected expression, code, or original compilations. Do not aggregate personal mobile numbers, residential addresses or unrelated private contact details. Explicitly designated public office correspondence may be collected with provenance and conservative identity matching.

## Planned canonical tables
people; identifiers (namespace, external_id, person_id, evidence, review_status); organizations; constituencies (boundary_vintage, official_code); memberships (person_id, organization_id, constituency_id, start/end if known); election_results; affidavit_observations; questions; question_participants; debates; debate_participants; committees; committee_memberships; reports; mplads_works; mplads_stage_observations; geographic_crosswalks. Use foreign keys, not display names. Never silently infer terms, current status, identity matches or court outcomes. Store unknown as null; preserve zero only if observed. Question key includes house, legislature/session, type and number; retain duplicate observations. MPLADS work IDs must be scoped to source/MP as appropriate. Separate recommendation, sanction, disbursement, expenditure and completion. Source dates and retrieval dates are distinct. PIN mappings may be one-to-many and are not proof of voter eligibility.

## Automatic updates
All routine discovery and refresh jobs run weekly. Manual corrections and explicit historical backfills may run on demand. Changed pinned blobs require review before publishing.

Each adapter should use bounded retries with backoff, conditional requests where supported, respectful rate limits, explicit timeouts and incremental checkpoints. Record last attempt, last success, last change, source version, row counts, rejected records and error summaries separately. Detect coverage regression, missing fields, invalid foreign keys and unexplained changes. Stage before publication; a failed refresh must not replace the previous good snapshot. Serialize publication jobs to avoid competing pushes. Publish deterministic shards and checksums; use releases or external storage for files too large for GitHub. Avoid artificial commits when content is unchanged. Record schema-breaking changes in a changelog and preserve old versions. Never mark a failed or absent import as zero records.

## Consumers
Python: requests or pandas can read CSV/JSON directly from raw.githubusercontent.com/aalsiyodha/sansad-data/<commit>/ plus the catalog path. JavaScript: fetch the catalog, then fetch a selected entry's relative path from the same commit. Do not fetch every large corpus into a mobile UI. Use term/year shards and local indexes. JSON/CSV/JSONL first; Parquet/GeoJSON when corresponding validated exports exist.

## Contribution checklist
Provide source URL, retrieval method, fields, expected coverage, update cadence, rights/attribution, sample fixtures, validation tests, and documented identity namespace. Do not merge based on name alone. Distinguish source-reported facts from verified facts. No political scores in canonical datasets.

## Standards profile
Popolo-oriented JSON for representative observations; DCAT 3 and PROV-O vocabulary JSON-LD; Frictionless Data Package for CSV. These are initial projections with local relationship checks, not certified conformance. Existing paths and IDs are retained. Akoma Ntoso 3.1, NIST election CDF, OC4IDS, GeoJSON RFC 7946 and JSON Schema are target standards; no claim of implementation until validated against upstream specifications. Affidavit and PIN crosswalk extensions require separate documented profiles.

## Legislative evolution
See legislative-versions.md. Configure term-specific limits and preserve old boundary editions; do not overwrite earlier geography with future delimitation. Source-reported gender is separate from reservation. Unknown is not unreserved. State legislature configuration is extensible but no MLA collection is enabled.
