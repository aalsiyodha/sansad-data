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
