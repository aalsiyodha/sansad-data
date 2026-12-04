# Sansad Data

Open, independent and non-partisan parliamentary and electoral data for India. Built for developers, researchers, journalists and civic-tech projects.

**Version:** v0.5 (development)

## Available data

| Dataset | Availability |
|---|---|
| Parliamentary directory | 781 source-reported MP records (540 Lok Sabha, 241 Rajya Sabha) |
| Lok Sabha member history | Know More India LS18 snapshot |
| Parliamentary questions | Import pipeline for LS13–18; bulk release not yet confirmed |
| Committees, debates, elections, MPLADS and geography | Planned |

Records are observations, not a certified current roster. Official identity reconciliation is ongoing.

## Use the data

- [Member directory (JSON)](data/members.json)
- [Member directory (CSV)](data/members.csv)
- [Lok Sabha member snapshot](data/external/knowmoreindia/members_ls18.csv)
- [Dataset releases](https://github.com/aalsiyodha/sansad-data/releases)
- [Developer contract](docs/developer-contract.md)
- [Source registry](data/external/sources.json)

Pin a commit or release for reproducible analysis. Generated exports are available only after successful publication.

## How it works

Official and supplementary sources → isolated source snapshots → identity reconciliation → canonical promotion → normalisation → validation → publication.

v0.5 adds guarded pagination, bounded retries, deterministic provisional IDs, evidence-aware membership validation and expanded catalogue/identifier exports. Existing published IDs are retained.

Small datasets use JSON, CSV and JSONL. Bulk question exports are designed for compressed CSV, Parquet and DuckDB through GitHub Releases. Representative exports follow a Popolo-oriented model; catalogue and provenance use DCAT and PROV-O vocabularies. Full standards conformance remains under validation.

## Updates and status

Routine refreshes are weekly. Code changes run validation; scheduled and manual runs may publish. The [validation workflow](https://github.com/aalsiyodha/sansad-data/actions/runs/47243698729) passed against the existing snapshot. Live Digital Sansad collection and bulk publication remain unconfirmed. Failed collection must preserve the previous published snapshot.

## Run locally

Use Python 3.12 in a disposable checkout.

```sh
python -m pip install jsonschema==4.25.1 duckdb==1.4.3
python -m unittest discover -s tests
python collectors/normalize.py
python collectors/validate_release.py
python collectors/build_catalog.py
python collectors/export_standards.py
python collectors/build_catalog.py
python collectors/export_standards.py
```

For live roster collection, run `python collectors/official_roster.py`, `python collectors/reconcile_official.py`, and `python collectors/promote_roster.py` before normalisation. The supplementary RTI Wiki collector only writes its own source snapshot. For bulk questions, run `python collectors/import_external_questions.py` separately.

## Sources and licence

Primary collection targets Digital Sansad. Existing snapshots include RTI Wiki and Know More India. Code: MIT; original data contributions: CC BY 4.0. Third-party collections retain applicable terms. See [data licensing](LICENSE-DATA.md). No bulk personal mobile numbers or political rankings.

## Contribute

Open an issue with the record ID, source URL and proposed correction. Contributions of verified datasets, source adapters and identity crosswalks are welcome.
