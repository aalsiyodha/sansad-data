# Research and publication separation

Sansad Data is a standalone public data product. A private research workspace runs expensive and experimental analysis. Consumers do not need its credentials, database or repository access.

Public responsibilities: stable datasets, schemas, provenance, deterministic exports, catalogues, compatibility tests and immutable releases.

## Completed workflow migration
On 2026-12-06 IST, the pinned election diagnostics (three jobs) and historical biography and assembly career diagnostics (six jobs) passed in the private research workspace. Their duplicate public workflow definitions were retired. Collector implementations and tests remain for now, and the lab runs a pinned public revision. No public data paths or publication workflows have changed.

## Handoff
Reviewed export packages enter this repository through ordinary pull requests. Require source version, scope, rights decision, schema version, file SHA-256, row count, review evidence and compatibility validation. No raw restricted data or unreviewed identity candidates. No public-to-private access. Never promote a candidate match solely from name similarity.

## Further migration
Move diagnostic workloads only after their private replacement passes. Retain scheduled production publication and validation. Audit dependencies before removing legacy code. The public repository remains independently buildable. Automated cross-repository credentials are not required for manual reviewed handoffs.

## Second migration wave
Five additional private replacements passed: historical RS imports, Wikidata identifiers, weekly official roster staging, compact official portraits, and historical portrait coverage. Their public workflow definitions were retired; collector code and published data remain. Compact official portrait archive generation remains in the Lab, with manifest-only artifact retention; no new public image release is implied. Weekly staging now runs in the Lab. Four failed diagnostics remain in the public repository pending remediation. Public publication and validation are unchanged.

## Third migration wave
Retired official-roster-diagnostics, historical-ls-diagnostics after corrected dependency runs passed in the lab. The historical LS run retrieved all 18 partitions. Source collector code and publication remain unchanged. Live portrait diagnostics are staged separately; the public publisher is retained until verified.

## Fourth migration wave
Private cross-validation run 47562296727 retrieved all 18 LS partitions with zero failed partitions; retire the duplicate workflow. Private live portrait run 47562676274 passed; remove the live job from the public portrait workflow but preserve its publication job and manual trigger. These are execution migrations; no collector code or data paths removed. Public workflow count 12. Retain secondary-source diagnostics pending source acquisition review.
