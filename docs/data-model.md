# Data model

Use members.csv for simple directory lookup; members.json is its source snapshot with metadata. people.json describes provisional people; membership-observations.json links people, parties and seats at an observed date. Parties and constituency IDs are source-label identifiers, not official codes. identifiers.csv records the namespace and review status of crosswalks. Source-specific snapshots are collected separately before canonical promotion. Standards projections under data/standards are alternative formats, not independent evidence.

Question files retain upstream observations and duplicate keys. Question participant names remain source text; a verified participant-to-person join is not published. Do not join by name alone.

Popolo models people and memberships; DCAT describes datasets; PROV-O describes provenance; Frictionless packages tabular data. These exports are partial profiles, not certified conformance. Preserve existing paths and IDs. See developer-contract.md for full engineering policy.

## Versioned extension
See [legislative versions](legislative-versions.md) and data/legislative-model.json. Institutions and terms are configured separately; legacy IDs remain compatible. Profiles and historical term observations use source IDs, not verified crosswalks. Gender observations may be absent. Reservation and lineage arrays are initially empty. PIN indices are edition-specific and approximate; do not equate seat labels with verified identity joins.
