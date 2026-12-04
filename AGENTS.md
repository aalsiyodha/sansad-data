# Sansad Data — agent instructions

## Start here
Read README.md, llms.txt and docs/integration.md. For consuming data, read data/catalog.json and docs/data-dictionary.md before inspecting collectors. Use llms-full.txt if navigation is unavailable. Repository: https://github.com/aalsiyodha/sansad-data.

## Consumer rules
- Discover on main, resolve its commit SHA once, then fetch all related files at that revision. Prefer raw file downloads or published release assets; do not clone the large historical question corpus just to read the directory.
- Select files marked published_snapshot in the catalogue; verify existence, format, checksums and schema. A registered source or planned feature is not a published dataset.
- For directory apps use data/members.csv or the members array in data/members.json. For stable person relationships use people.json, membership-observations.json, parties.json and constituencies.json at the same revision. Use identifiers.csv only if available; inspect namespace and review_status.
- Questions: use per-term CSVs or verify a release manifest before using Parquet or DuckDB. Source participant names are not canonical person IDs. Never join by name alone or claim verified MP-level attribution.
- Read status.json and quality.json. Distinguish retrieval, source coverage, publication and verification; import date does not establish current membership. Missing records are not zero or proof of vacancies.
- Preserve source labels, nulls, licence and attribution. No inferred personal information, rankings or unsupported PIN-to-MP mapping.

## Contributor rules
Keep existing IDs and paths compatible. Separate raw source collection, reconciliation, canonical promotion and validation. Never overwrite last good published data on failure. No force push, automatic fuzzy identity merge, or new paid infrastructure. Routine updates weekly. Do not copy personal contact fields into published snapshots.
Run python -m pip install -r requirements.txt; python -m unittest discover -s tests; python collectors/build_all.py in a disposable checkout. Update docs/update-register.md with changes and evidence; distinguish committed, tested and live. Do not run live collectors merely to answer a consumer question.

## Repository map
data/ published snapshots, catalog and provenance; schemas/ validation contracts; examples/ runnable consumers; docs/ semantics and policies; collectors/ ingestion and exports; tests/ regression fixtures; .github/workflows/ automation. site/ is optional preview tooling, not an integration dependency.
