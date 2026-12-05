# Research and publication separation

Sansad Data is a standalone public data product. A private research workspace runs expensive and experimental analysis. Consumers do not need its credentials, database or repository access.

Public responsibilities: stable datasets, schemas, provenance, deterministic exports, catalogues, compatibility tests and immutable releases.

## Completed workflow migration
On 2026-12-06 IST, the pinned election diagnostics (three jobs) and historical biography and assembly career diagnostics (six jobs) passed in the private research workspace. Their duplicate public workflow definitions were retired. Collector implementations and tests remain for now, and the lab runs a pinned public revision. No public data paths or publication workflows have changed.

## Handoff
Reviewed export packages enter this repository through ordinary pull requests. Require source version, scope, rights decision, schema version, file SHA-256, row count, review evidence and compatibility validation. No raw restricted data or unreviewed identity candidates. No public-to-private access. Never promote a candidate match solely from name similarity.

## Further migration
Move diagnostic workloads only after their private replacement passes. Retain scheduled production publication and validation. Audit dependencies before removing legacy code. The public repository remains independently buildable. Automated cross-repository credentials are not required for manual reviewed handoffs.
