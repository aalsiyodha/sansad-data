# Sansad Data

Open, independent and non-partisan parliamentary data for India. Download public data, explore it in a spreadsheet, or build applications with it.

## Download data

| Dataset | Coverage | Download |
|---|---|---|
| Members of Parliament | 781 source-reported records: 540 Lok Sabha, 241 Rajya Sabha | [CSV](https://raw.githubusercontent.com/aalsiyodha/sansad-data/main/data/members.csv) · [JSON](https://raw.githubusercontent.com/aalsiyodha/sansad-data/main/data/members.json) |
| Lok Sabha questions | 393,513 metadata records, 13th–18th Lok Sabha | [CSV files and manifest](data/external/knowmoreindia/questions/) · [Bulk releases](https://github.com/aalsiyodha/sansad-data/releases) |
| LS18 member snapshot | 545 upstream records, including former members | [CSV](https://raw.githubusercontent.com/aalsiyodha/sansad-data/main/data/external/knowmoreindia/members_ls18.csv) |

Open CSV files in Excel or LibreOffice. For additional formats and datasets, see [dataset catalogue](DATASETS.md) and [data dictionary](docs/data-dictionary.md).

## Member enrichment

[Profile source (LS18)](data/external/knowmoreindia/members_ls18.csv) includes source-reported parliamentary terms, status and portrait URLs. Portrait rights are separate from metadata. Public correspondence and historical member enrichment are separate datasets under development; PIN geography is being built from postal and electoral boundaries. Check the catalogue for actual availability.

See [portrait archive policy](docs/portraits.md) and [legislative versions](docs/legislative-versions.md). Licensed image archives, when published, are in [Releases](https://github.com/aalsiyodha/sansad-data/releases).

## What you should know

The member directory is a source-reported snapshot, not a verified list of current MPs. The 540 Lok Sabha records do not establish that the remaining three seats are vacant. Rajya Sabha members represent states or union territories or are nominated; Lok Sabha-style constituency fields are not applicable. Question participants are source names, not verified links to our person IDs.

The pinned question corpus is historical metadata, not live proceedings. See [coverage and quality](docs/status.md), [source registry](data/external/sources.json) and [citation guidance](CITATION.md).

## Start building

```python
import pandas as pd
url = "https://raw.githubusercontent.com/aalsiyodha/sansad-data/main/data/members.csv"
members = pd.read_csv(url)
print(members.groupby("house").size())
```

Use main for discovery; pin the same commit for reproducible downloads. See [examples](examples/), [data model](docs/data-model.md) and [developer contract](docs/developer-contract.md).

For coding agents: [AGENTS.md](AGENTS.md) · [LLM index](llms.txt) · [single-file documentation](llms-full.txt) · [integration recipes](docs/integration.md).

## Updates and contributions

Routine collection is weekly; source coverage can lag. [Workflow status](https://github.com/aalsiyodha/sansad-data/actions) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [हिन्दी](README.hi.md).

Code MIT; original data contributions CC BY 4.0. Third-party data retains applicable terms. See [licensing](LICENSE-DATA.md). Not affiliated with Parliament.
