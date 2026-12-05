<div align="center">

# Sansad Data

**Open data infrastructure for Indian democracy.**

One repository. Connected datasets. Independent applications.

[Browse datasets](DATASETS.md) · [Start building](docs/integration.md) · [Documentation](docs/README.md) · [Machine-readable reference](llm/) · [हिन्दी](README.hi.md)

[![Code: MIT](https://img.shields.io/badge/code-MIT-24756b)](LICENSE)
[![Data catalogue](https://img.shields.io/badge/data-CSV%20%7C%20JSON%20%7C%20Parquet-315b83)](data/catalog.json)
[![Workflows](https://img.shields.io/badge/updates-workflow%20status-64748b)](https://github.com/aalsiyodha/sansad-data/actions)

</div>

---

Sansad Data brings fragmented Indian parliamentary records into documented, reusable datasets. Built for researchers, journalists, civic organisations and developers. No account, API key or hosted database required.

## Download data

| Dataset | Scope (live counts in catalogue) | Download |
|---|---:|---|
| Parliamentary directory | Source-reported LS and RS directory | [CSV](https://raw.githubusercontent.com/aalsiyodha/sansad-data/main/data/members.csv) · [JSON](data/members.json) |
| Lok Sabha profiles | LS18 source profiles and portrait references | [CSV](https://raw.githubusercontent.com/aalsiyodha/sansad-data/main/data/member-profiles.csv) · [JSON](data/member-profiles.json) |
| Biographies and occupations | Source-reported birth dates, occupations and LS career observations | [Guide](docs/biography.md) · [Catalogue](data/catalog.json) |
| Historical terms | Reported historical terms | [JSON](data/historical-memberships.json) |
| Postal constituency mapping | Approximate 2024 boundary reference | [JSON](data/pincode-index.json) · [Method](docs/pincode.md) |
| Parliamentary questions | LS13–18 question metadata | [Term files](data/external/knowmoreindia/questions/) · [Bulk releases](https://github.com/aalsiyodha/sansad-data/releases) |
| National party directory | National parties; partial institutional contacts | [JSON](data/party-directory.json) · [CSV](data/party-contacts.csv) |
| Legislative relationships | Institutions, terms and boundary editions | [JSON](data/legislative-model.json) · [Model](docs/legislative-versions.md) |
| Portraits | Source URLs and partial archived images | [Portrait release](https://github.com/aalsiyodha/sansad-data/releases/tag/portraits-43fffd9d387109dd) · [Portrait integration](docs/portraits.md) · [Source-scoped Popolo portraits](data/standards/source-person-portraits.json) |

**[All datasets and current availability →](DATASETS.md)** · [Machine-readable catalogue](data/catalog.json)

Compact official-source WebP collection targets 320 px and at most 20,000 bytes per image. It is a separate workflow artifact, not an open portrait release; actual coverage must be checked in its manifest. [Collection status](https://github.com/aalsiyodha/sansad-data/actions/runs/47315148242).

Counts are generated from published files in DATASETS.md and the catalogue, not maintained manually here. Use the catalogue for current counts and checksums. Public contacts, comprehensive historical rosters, activity, debates, committees and MPLADS remain incomplete or unpublished unless the catalogue says otherwise.

## Start building

```python
import pandas as pd

base = "https://raw.githubusercontent.com/aalsiyodha/sansad-data/main/data/"
members = pd.read_csv(base + "members.csv")
print(members.groupby("house").size())
```

For reproducible applications, resolve a Git commit once and use that revision for every related download. Verify SHA-256 against the catalogue. See the [integration guide](docs/integration.md) and [runnable examples](examples/).

## Application integration

Read the catalogue at a pinned commit, select only required datasets and verify their hashes. The PIN index provides candidate seats, not verified representative matches; person/profile and question-participant crosswalks remain incomplete. Do not invent missing contact channels. Use official directory links as fallback. See [consumer readiness and remaining work](docs/quality/foundation-review.md).

## Understand the data

- **People and membership:** source-reported records, provisional person IDs, historical observations; no automatic name-only joins.
- **Geography:** versioned electoral boundaries, multiple candidate constituencies per PIN, area overlap rather than voter eligibility.
- **Parliamentary records:** historical question metadata and official document links; question participants are not verified person IDs.
- **Trust:** provenance, source terms, measured coverage and explicit unknowns. Missing records are not evidence of vacancies.

[Data dictionary](docs/data-dictionary.md) · [Data model](docs/data-model.md) · [Coverage and quality](docs/status.md) · [Source registry](data/external/sources.json)

## Research and publication

Experimental acquisition and heavy analysis are progressively moving to a separate private research workspace. Public datasets remain independently usable. See [research and publication separation](docs/research-boundary.md).

## Explore the repository

| Folder | Purpose |
|---|---|
| [data/](data/) | Published snapshots, source collections, catalogue |
| [llm/](llm/) | Machine-readable integration documentation |
| [docs/](docs/) | Guides, methodology and maintenance records |
| [schemas/](schemas/) | Machine-readable validation contracts |
| [config/](config/) | Institutions, terms and boundary editions |
| [collectors/](collectors/) | Source ingestion and deterministic exports |
| [examples/](examples/) | Consumer examples |
| [tests/](tests/) | Regression tests |

Routine collection is scheduled weekly; source access and publication may lag. [Contribute or report a correction](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Citation](CITATION.md) · [Workflow results](https://github.com/aalsiyodha/sansad-data/actions).

Code MIT. Original data contributions CC BY 4.0; third-party datasets and portraits retain their own terms. [Attribution and acknowledgements](NOTICE.md) · [Source and reuse register](docs/source-attribution.md). [Licensing](LICENSE-DATA.md). Independent, non-partisan, not affiliated with Parliament.
