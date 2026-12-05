# Neta Resume engineering review

Reference: https://github.com/citizen-apps-india/neta-resume (inspected tree 75e1245e152f6f78100d1eaee4ea38eec2052c70). Credit Sahil Sawant and contributors. Independent implementations inspired by documented design and endpoint contracts; no third-party dataset copied. Neta Resume application code is MIT; upstream rights remain separate.

## Findings
- Actual names/scoring code is under packages/neta-core and ingestion/neta_ingest/pipelines/identity, not the older paths in docs. SURF similarity and generic match functions are stubs; stitch_score.py is implemented. Do not describe it as a validated TCPD SURF implementation.
- We preserve native scripts, remove only leading honorifics, retain Md/Mohd and never use name similarity alone as proof. Missing signals are unknown, party/state changes not identity vetoes. Scores are heuristic, not calibrated probabilities.
- Official roster endpoints and response fields learned from packages/neta-sources/neta_sources/sansad/client.py. Current LS/RS and historical LS1 exploratory probe run separately from offline PR build. Only institutional sansad.in email retained. Historical endpoint parameter semantics not verified; no complete history claim.
- Field-level evidence view is generated from existing KMI profiles and provisional crosswalks. It is source-scoped, not reviewed identity. Source blob and original URL are retained. Portrait URL rights unchanged.
- Source registry is descriptive; no new scheduler or automatic publisher. TCPD IID, ECI and PRS adapters are not implemented by this manifest. Raw official responses are not published; normalized diagnostics remain local until rights review.
- No automatic merging, relative/family data ingestion, criminal scoring or non-commercial bulk redistribution. Historical affiliations, assets, case statuses, attendance and cabinet events still require source-specific ingestion and evidence.
- Keep existing IDs and public paths. Do not conflate candidate scores, verified identity links and source-reported records.

## Execution evidence
- Commit 52a5ebda72b9de5482f4b69d6c381d60e1aa3708: initial integration. Run 47521825313 succeeded (783 current records, 571 institutional email fields, 542 LS1 probe records; historical semantics not verified). Run 47521825267 failed because the existing official collector API was overwritten.
- Commit cd688e43ea91eabe631326775954e9921105c9d0 restores legacy collector functions and tests, fixes official LS response shape and uses the original digital-sansad-*-mpsno namespace. The separate probe is not a replacement for the existing collector.
- Review queue suppresses reviewed rejects and already verified source keys; evidence remains advisory. Live comparison reports candidate counts and historical/current overlap without publishing official source rows.
