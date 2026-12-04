# Data coverage and quality

- [Roster source snapshot](../data/members.json) — the updated field is a source import date, not proof of current membership.
- [Roster pipeline status](../data/status.json) — last attempted/successful/changed timestamps concern the published pipeline.
- [Quality flags](../data/quality.json) — independent membership and official identity verification remain incomplete.
- [Question manifest](../data/external/knowmoreindia/questions/manifest.json) — 393,513 pinned observations, LS13–18. Latest source date must be measured from the records, not inferred from import time.
- [Actions](https://github.com/aalsiyodha/sansad-data/actions) — historical failures include rejected outdated Git pushes; latest successful validation does not prove live collection.
- [Update register](update-register.md) — acceptance evidence and remaining work.

Do not equate missing seats with vacancies, missing data with zero, or an import timestamp with source freshness. Official directories: https://sansad.in/ls/members and https://sansad.in/rs/members. Upstream question browsing: https://knowmoreindia.com/.

## Published enrichment baseline (2026-12-04)
- 545 LS18 profiles and portrait references; 1,095 reported historical term observations, not complete historical rosters.
- 19,312 PINs, 543 approximate seat polygons; 10,656 ambiguous including four unmatched. [Geography method](pincode.md).
- Versioned legislative projection published; reservation/lineage data and verified seat crosswalks incomplete.
- First licensed portrait archive: two actual images ([run](https://github.com/aalsiyodha/sansad-data/actions/runs/47310025260), [release](https://github.com/aalsiyodha/sansad-data/releases/tag/portraits-43fffd9d387109dd)). Not full MP coverage.
- Public contacts, comprehensive former MPs, activity, debates, MPLADS and committee reports not published at reviewed revision. Check catalogue for changes.

National party directory: six records, five with reviewed institutional contact channels; BSP verification pending. Not delivery tested. See party-sources.md.

Compact official-source portrait workflow: https://github.com/aalsiyodha/sansad-data/actions/runs/47315148242 (running at review time; manifest required for actual counts). See [foundation review](quality/foundation-review.md) for remaining consumer integration gaps.
