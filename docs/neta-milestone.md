# Neta Resume-inspired milestone, increment 2

This increment extends the source-specific experimental acquisition and offline builds. Neta Resume reference implementation: packages/neta-sources/neta_sources/prs/client.py and ingestion/neta_ingest/pipelines/enrich/native_names.py. Independent implementation; do not infer data redistribution permission.

- Historical LS 1–18: separate paginated source partitions, coverage diagnostics, name anchors for 1 and 18, duplicate partition detection within batches. Historical dates are not invented; term parameter is requested, not independently verified. Raw normalized records remain on ephemeral runner, only coverage reports uploaded.
- Native-language names: official locale=hi probe matched on house-scoped native ID, not name. Devanagari coverage only, no generated transliteration or unreviewed canonical link. If the source ignores locale this yields zero, not fabricated names.
- PRS MP Track: bounded two-profile-per-house pilot; cumulative counts, attendance and reporting dates; null distinct from zero. Restricted data stays runner-local pending permission.
- Career view: offline source-scoped historical events and person-scoped current observations; only reviewed identifier links bridge them. Not a complete political career.
- Source policy validator: validates existing manifests, requires license evidence for allowed redistribution. This is not yet a scheduler or a global publication enforcement gate.
- All new outputs experimental, no existing public IDs changed. Production weekly workflow remains on main and is not altered in this increment. TCPD-IID and ECI affidavit acquisition remain blocked on source acquisition and rights review, not declared complete.
