# Sansad Data — agent instructions

## Start here
Read README.md, llm/llms.txt and docs/integration.md. For consuming data, read data/catalog.json and docs/data-dictionary.md before inspecting collectors. Use llm/llms-full.txt if navigation is unavailable. Repository: https://github.com/aalsiyodha/sansad-data.

## Consumer rules
- Discover on main, resolve its commit SHA once, then fetch all related files at that revision. Prefer raw file downloads or published release assets; do not clone the large historical question corpus just to read the directory.
- Select files marked published_snapshot in the catalogue; verify existence, format, checksums and schema. A registered source or planned feature is not a published dataset.
- For directory apps use data/members.csv or the members array in data/members.json. For stable person relationships use people.json, membership-observations.json, parties.json and constituencies.json at the same revision. Use identifiers.csv only if available; inspect namespace and review_status.
- Questions: use per-term CSVs or verify a release manifest before using Parquet or DuckDB. Source participant names are not canonical person IDs. Never join by name alone or claim verified MP-level attribution.
- Read status.json and quality.json. Distinguish retrieval, source coverage, publication and verification; import date does not establish current membership. Missing records are not zero or proof of vacancies.
- Preserve source labels, nulls, licence and attribution. No inferred personal information or rankings. PIN index is published as approximate geography; use all candidates, no verified seat-to-person join. Read docs/pincode.md and docs/legislative-versions.md.

## Contributor rules
Keep existing IDs and paths compatible. Separate raw source collection, reconciliation, canonical promotion and validation. Never overwrite last good published data on failure. No force push, automatic fuzzy identity merge, or new paid infrastructure. Routine updates weekly. Do not aggregate personal mobile numbers, residential addresses or unrelated private contact fields. Public correspondence data requires explicit source designation, identity evidence and date.
Run python -m pip install -r requirements.txt; python -m unittest discover -s tests; python collectors/build_all.py in a disposable checkout. Update docs/update-register.md with changes and evidence; distinguish committed, tested and live. Do not run live collectors merely to answer a consumer question.

## Enrichment
Use member-profiles.json and historical-memberships.json for source-scoped observations; person_id may be null. Use portraits.json if listed as published in the catalogue. Join subject.scheme + subject.identifier exactly or reviewed person_id; source-scoped Popolo portraits expose original URLs under maintainer-asserted authorization; canonical images require reviewed links. Licensed portrait releases are partial, and original portrait URLs do not grant reuse rights. Use legislative-model.json for versioned institutions/terms; future MLA collection is not enabled. Read docs/README.md for navigation.

## Repository map
data/ published snapshots, catalog and provenance; schemas/ validation contracts; examples/ runnable consumers; docs/ semantics and policies; collectors/ ingestion and exports; tests/ regression fixtures; .github/workflows/ automation. site/ is optional preview tooling, not an integration dependency.
