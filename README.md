# Sansad Data — v0.4 development

Independent, non-partisan, reusable Indian parliamentary, electoral and legislative data infrastructure inspired by ParlParse. Not affiliated with Parliament. Built for developers, researchers and civic-tech projects, including [SansadConnect](https://github.com/aalsiyodha/sansad-connect).

**Release status:** v0.4 code is committed to main. The push-triggered validation pipeline [passed](https://github.com/aalsiyodha/sansad-data/actions/runs/47243698729) (tests, normalization, schema validation, catalog and standards generation). Live official API collection and publication were skipped in that run; end-to-end refresh, generated bulk releases and full standards conformance remain unconfirmed. Earlier RTI Wiki refresh failures were reported as HTTP 403 by independent review.

## Data availability

| Dataset | Status |
|---|---|
| RTI Wiki parliamentary directory | Published snapshot: 540 LS + 241 RS observations; not independently verified current membership |
| Know More India LS18 member CSV | Published upstream snapshot, approximately 545 observations; overlaps directory |
| Lok Sabha questions (13th–18th) | Pinned import pipeline; approximately 393,500 upstream-reported rows, not confirmed published |
| Official member crosswalks | Provisional source-label keys only; verified external IDs pending |
| MLA/MLC, debates, committees, MPLADS, affidavits, PIN mappings | Planned or awaiting source validation |

## v0.4 official-source transition

The weekly roster workflow now targets the undocumented first-party Digital Sansad LS and RS endpoints. Response shape and live accessibility have not yet been independently validated by this build. Fail closed on unexpected payloads; retain the prior published roster. House-scoped official IDs are source-reported, with unique exact name/state/seat migration matches marked provisional and unmatched cases requiring review. Notification and expiration dates are preserved as reported, not asserted as legal term dates. Push runs validate; weekly/manual runs publish. RTI Wiki remains a historical secondary snapshot.

## v0.3 foundation

- Opaque UUIDs for new provisional identities; existing IDs retained. Label changes still require reviewed reconciliation; no automatic cross-house or fuzzy merges.
- Identifier crosswalk export, fetched-source vs official verification URL, JSON Schema and foreign-key validation.
- Coverage regression gate with explicit reviewed-transition override.
- Roster success/change timestamps and previous-commit reference; failure telemetry and automated rollback remain incomplete.
- Pinned question importer with retries and compressed CSV, Parquet and DuckDB output; GitHub Releases workflow rather than bulk CSV commits.
- Question participants retain source names and unresolved person IDs until reviewed.
- Weekly scheduled updates; manual dispatch and code-change triggers also available.

## Developer access

- [Developer contract](docs/developer-contract.md)
- [Source registry](data/external/sources.json)
- [Directory JSON](data/members.json)
- [Know More India member snapshot](data/external/knowmoreindia/members_ls18.csv)
- [Dataset releases](https://github.com/aalsiyodha/sansad-data/releases)
- [Workflow status](https://github.com/aalsiyodha/sansad-data/actions)

Use a pinned Git commit for reproducibility. The generated `data/catalog.json` is intended as the small-dataset discovery entry point; bulk question assets use release manifests. Availability must be checked before consuming generated paths. DuckDB is an embedded open-source engine; no account or database server required.

## Run locally

```sh
python -m pip install jsonschema==4.25.1 duckdb==1.4.3
python -m unittest discover -s tests
python collectors/official_roster.py
python collectors/reconcile_official.py
python collectors/normalize.py
python collectors/validate_release.py
python collectors/build_catalog.py
python collectors/export_standards.py
# Optional bulk import, requires network access:
python collectors/import_external_questions.py
```

Run in a disposable checkout to avoid overwriting a known-good local snapshot. Inspect validation results before publication. Bulk outputs are intended for `build/questions/`, not normal Git history.

## Standards

Popolo-oriented representative projections, DCAT 3 and PROV-O JSON-LD, Frictionless CSV packages and JSON Schema validation. These are partial implementations, not certified conformance. GeoJSON, legislative document standards and electoral/infrastructure profiles remain future work. Preserve original source data separately and document Indian-specific extensions.

## Sources and licensing

Code MIT; original data contributions CC BY 4.0 (see LICENSE-DATA.md). Third-party collections retain applicable terms. RTI Wiki directory and Know More India data are attributed; official verification via https://sansad.in/ls/members and https://sansad.in/rs/members. Public availability alone does not establish redistribution rights. No political rankings or bulk personal mobile numbers.

## Independent review and outstanding work

An independent Z.ai review identified the official roster endpoints and weaknesses in RTI Wiki availability, identity resolution and CI. The official-source adapter, conservative migration, privacy allowlist, validation-only roster push runs, timeout and party-membership projection are implemented. Official API envelope/pagination compatibility, KMI member-number reconciliation, seat-level coverage, stable rebuilds, failure telemetry, pin-drift detection, DCAT validation and SQLite distribution remain open. Do not treat a successful push validation as a successful live refresh.

ParliamentWatch (https://github.com/pranaykotas/parliamentwatch) is a promising committee metadata source. Its latest config identifies the newer RS endpoint `https://integration.rajyasabha.digital/committee-integration/api/v1/web/committee-reports`; the legacy RS endpoint is reported stale. Integration is not yet implemented. Preserve source-specific attribution and avoid assigning RS reports to arbitrary Lok Sabha terms.

## Next priorities

Verify workflow execution and release assets; complete permanent identity reconciliation, direct official collectors, failure status and rollback, catalog-to-release linkage, standards validation and broader dataset coverage. Weekly routine updates, minimal infrastructure expenditure, backward compatibility and evidence-based corrections remain core requirements.

## Corrections

Open an issue with the affected record ID, official source and proposed correction. Do not include private information.
