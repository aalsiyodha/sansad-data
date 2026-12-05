# Neta Resume-inspired milestone, increment 2

This increment extends the source-specific experimental acquisition and offline builds. Neta Resume reference implementation: packages/neta-sources/neta_sources/prs/client.py and ingestion/neta_ingest/pipelines/enrich/native_names.py. Independent implementation; do not infer data redistribution permission.

- Historical LS 1–18: separate paginated source partitions, coverage diagnostics, name anchors for 1 and 18, duplicate partition detection within batches. Historical dates are not invented; term parameter is requested, not independently verified. Raw normalized records remain on ephemeral runner, only coverage reports uploaded.
- Native-language names: official locale=hi probe matched on house-scoped native ID, not name. Devanagari coverage only, no generated transliteration or unreviewed canonical link. If the source ignores locale this yields zero, not fabricated names.
- PRS MP Track: bounded two-profile-per-house pilot; cumulative counts, attendance and reporting dates; null distinct from zero. Restricted data stays runner-local pending permission.
- Career view: offline source-scoped historical events and person-scoped current observations; only reviewed identifier links bridge them. Not a complete political career.
- Source policy validator: validates existing manifests, requires license evidence for allowed redistribution. This is not yet a scheduler or a global publication enforcement gate.
- All new outputs experimental, no existing public IDs changed. Production weekly workflow remains on main and is not altered in this increment. TCPD-IID and ECI affidavit acquisition remain blocked on source acquisition and rights review, not declared complete.

## Weekly staging increment
- New weekly read-only workflow creates local official observations, source-scoped facts, public-office contacts and pending review candidates. Only aggregate QA is uploaded; public source records remain withheld until rights approval. Scheduled workflows on GitHub run from default branch, so this is not a live weekly schedule until merged.
- Cross-house hints require exact multi-token name, shared reported state and party. They are advisory, may reflect conflicting simultaneous memberships, and cannot merge people.
- Fact view also covers current membership and historical term observations; no source date or hash is invented. Reviewed historical events are included in canonical person timelines only after an explicit accepted crosswalk.
- Existing production refresh remains unchanged. No source-wide publication claim, no final identity benchmark and no bulk affidavit import.

## Wikidata interoperability
Source-scoped CC0 QIDs, English/Hindi labels, and P4978 (PRS MP ID) claims via SPARQL, targeted to Wikidata's 18th Lok Sabha position Q125498038. P4978 is retained as an external claim, not assumed to match a current PRS profile or a Digital Sansad ID. This is a secondary source, not a complete or independently verified roster. Public CI artifact permitted under https://www.wikidata.org/wiki/Wikidata:Copyright; no automatic canonical ID merges.
