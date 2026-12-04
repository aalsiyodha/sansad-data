# Data dictionary

## Member directory (members.csv / members.json members array)

| Field | Type | Meaning |
|---|---|---|
| name | text | Source display name, may include honorifics |
| house | text | LS = Lok Sabha; RS = Rajya Sabha |
| state | text | Source state/UT or nomination label |
| constituency | text | LS constituency; blank for RS (not applicable) |
| party | text | Source party label/code, not necessarily full name |
| source | URL | Official directory reference, not proof of verification |
| official_namespace / official_id | optional text | Source-reported identifier when available |
| member_category | optional text | Source-reported category |

JSON wrapper: updated = import date; complete:false means completeness is not asserted. Party abbreviations are preserved as reported; BJP = Bharatiya Janata Party, INC = Indian National Congress. Other codes require evidence before expansion; parties.json lists source labels.

## Lok Sabha questions (LS13–18 CSV, Parquet, DuckDB)

| Column | Type | Meaning |
|---|---|---|
| lok_sabha | text | Lok Sabha term number |
| session | text | Source session number within term |
| type | text | STARRED (oral answer scheduled) or UNSTARRED (written answer) |
| question_no | text | Source question number, not globally unique |
| date | text | Source question date; parse explicitly |
| ministry | text | Ministry named in source |
| subject | text | Question subject, not full text |
| members | text | Semicolon-separated source participant names |
| pdf_url | URL/text | English official PDF link, when supplied |
| pdf_url_hindi | URL/text | Hindi official PDF link, when supplied |
| doc_url | URL/text | English document link, when supplied |
| doc_url_hindi | URL/text | Hindi document link, when supplied |

Composite source key: lok_sabha, session, type, question_no. Duplicates are retained. Blank links mean unavailable in source, not that a document does not exist. Link availability is not independently guaranteed. No verified person join.

## Canonical files

people: id, name, identity_status, identifiers, provenance. parties: id, label, status. constituencies: id, name, state, status. membership-observations: id, person_id, party_id, constituency_id (nullable), house, state, observed_on, term_start/end (nullable), status, provenance. Observed date is not term start. identifiers: person_id, namespace, external_id, review_status, evidence_url. See the JSON Schema and data-model.md. Null means unknown; blank CSV may mean unavailable or not applicable as described above.

## Enrichment and geography
Profiles: source_member_id, namespace, name, house, state, constituency, party, party_short, source_status, reported_terms, qualification, profession, other_professions, portrait_url, portrait_rights, source, source_blob_sha, person_id (nullable). gender_source_reported may be absent in older exports. Historical membership rows retain source ID and term; earlier party and constituency are null rather than inferred. PIN index: boundary_edition_id, boundary_vintage, sources, pins, seats, quality, independently_verified. Each PIN contains matches (id, fraction), coverage, possible_sliver and ambiguous. See pincode.md. Legislative model groups institutions, terms, boundary editions, memberships, seat_versions, gender_observations, reservation_observations and boundary_lineage. Empty collections do not establish absence of real-world attributes.

## Party directory
party-directory.json contains source-scoped id, code, name, scope, jurisdiction, recognition_source, website, source, reviewed_on, contacts and notes. party-contacts.csv flattens contacts using party_id, party_code, type, value, purpose, source, reviewed_on and status. No verified legacy party ID join.
