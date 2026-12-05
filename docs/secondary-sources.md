# Secondary enrichment sources

[Indian Politician Bios](https://github.com/in-rolls/indian_politician_bios): four archival parliamentary snapshots pinned to commit 9f3cac194f65cd1727f75d13a2f8f7aca1830279. The README licenses scripts, figures and writing under CC BY 2.0, not explicitly the CSV datasets. Private diagnostics only; no MyNeta corpus or family/contact details redistributed.

[OpenSanctions in_sansad](https://www.opensanctions.org/datasets/in_sansad/): FollowTheMoney entities. Diagnostic fetch counts schema types only, using the narrow source, not the global sanctions dataset. It is derived from Digital Sansad and is not independent corroboration of the same underlying claim. Public office does not imply sanctions or misconduct. Noncommercial terms apply; no public entity data or automatic joins. Its open-source crawler reveals official LS biodata and RS term-years/bio-data endpoints for future direct acquisition.

[DataGovIndia](https://github.com/addypy/datagovindia): MIT catalogue client. We test the official lists endpoint without credentials; it may require a key. For full discovery, export metadata with the upstream tool using your own OGD key, then run `python -m collectors.ogd_discovery metadata.csv /tmp/ogd-candidates.json`. Candidate resources require publisher, GODL scope, freshness and schema review. No secret-bearing URLs stored in replay ledger.

All three have operational manifests and private replay integration. Diagnostic counts do not imply published records. See Actions for live results.
