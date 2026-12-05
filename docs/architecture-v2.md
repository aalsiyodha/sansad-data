# Foundation architecture v2 — migration contract

Preserve the existing main branch baseline d134c894ce4f39d48c8b2bd0fa9aa64568e6177d. No deletion or rewriting of published data or existing identity keys in this phase.

## Existing capabilities to preserve

- Versioned institution, legislative term, constituency and boundary edition configuration; no global 543-seat constant.
- Historical PIN edition paths, approximate mapping labels, unresolved seat joins, separate reservation and gender observations.
- Current roster and profile snapshots, historical source observations, question manifests and immutable source references.
- Legacy JSON, CSV, JSONL, Popolo, DCAT, PROV-O, Frictionless, catalogue, static portal and agent documentation paths.
- Existing provisional identity registry and identifiers; reviewed identity decisions are separate.
- Licensing, attribution, data minimisation and independent source provenance.

## Offline pipeline

Run make setup, make test, make build, make validate from repository root. Use a virtual environment. Build requires a new dist directory; choose an alternate destination with python -m collectors.build_isolated PATH. The isolated build copies tracked working-tree inputs (including local tracked edits), normalises, validates, exports standards tables, builds the measured catalogue, exports DCAT, checks hashes, builds docs/portal and creates experimental profile and review views. It does not collect upstream data, publish, or change tracked source files. Legacy build_all remains an in-place compatibility command. Experimental views are not canonical catalogue entries.

## Migration gates

1. Keep existing consumer paths and IDs; compare legacy baseline counts, schema and provenance before changing publication.
2. Large files: new bulk data should be compressed, checksummed release assets after rights review. Existing tracked datasets remain until a measured compatibility migration; no history rewrite.
3. Canonical relational layer: introduce additive typed Parquet/DuckDB views, then validate equivalence before switching source of truth. Not implemented yet.
4. Model partial dates with precision, seat slots, independent social/gender reservations, many-to-many territorial lineage, membership and party events, independent concurrent ministerial portfolios. Do not hardcode unverified future constitutional changes.
5. PR validation is read-only. Existing scheduled/publishing workflows require separate trigger/concurrency audit before consolidation. No new automated publishing.
6. Schema coverage, strict source allow-lists, corruption gates, size/PII checks, and pinned release verification remain outstanding.
7. Historical imports and reviewed identity evidence remain incomplete. No source-only record counts imply complete coverage.

See quality/v1-implementation-register.md for historical limitations.
