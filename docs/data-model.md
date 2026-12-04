# Data model

Use members.csv for simple directory lookup; members.json is its source snapshot with metadata. people.json describes provisional people; membership-observations.json links people, parties and seats at an observed date. Parties and constituency IDs are source-label identifiers, not official codes. identifiers.csv records the namespace and review status of crosswalks. Source-specific snapshots are collected separately before canonical promotion. Standards projections under data/standards are alternative formats, not independent evidence.

Question files retain upstream observations and duplicate keys. The question participant view splits source names; person IDs remain null until evidence supports reconciliation. Do not join by name alone.

Popolo models people and memberships; DCAT describes datasets; PROV-O describes provenance; Frictionless packages tabular data. These exports are partial profiles, not certified conformance. Preserve existing paths and IDs. See developer-contract.md for full engineering policy.
