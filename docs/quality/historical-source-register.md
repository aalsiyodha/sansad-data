# Historical expansion source register

Status is source discovery, not publication. No source is deemed complete merely because it is listed.

| Dataset | Source | Scope | Release gate |
|---|---|---|---|
| LS membership | https://sansad.in/ls/members | LS1–18 | term-specific official roster, by-election and nominated members; independent count reconciliation |
| RS membership | https://github.com/tcpd/rs-data-release | 1952–2022-07-20 | pinned blob 151166a55fcc5a70da278a74f015c6b152f57cce; redistribution terms unresolved |
| Elections | https://github.com/tcpd/IndianElectionsDataset_1951-to-1962 | early elections | inspect codebook and terms; distinguish elected from actually seated |
| Elections | https://lokdhaba.ashoka.edu.in/ | 1962 onward | pinned release, candidate IDs are source claims, not canonical IDs |
| Elections | https://github.com/in-rolls/eci_results | LS2024 | verify source report, terms and complete seat reconciliation |
| Cabinet | https://cabsec.gov.in/archives | 1990 onward | document-level dated evidence, distinguish snapshots from change orders |
| Cabinet | https://eparlib.sansad.in/bitstream/123456789/759802/1/Council_of_Ministers_English.pdf | 1947–2015 | page-level evidence and reviewed transcription |
| Contacts | https://sansad.in/ls/members | public role correspondence | current source record and identity evidence; no mailbox probing |
| Geography | existing versioned PIN index | 2024 reference | official delimitation and independent locality evidence; never equate overlap to eligibility |

Cabinet target: LS14–18 governments first, then earlier governments. Government IDs independent of legislature; overlapping caretaker and transition dates require evidence. Store appointment and portfolio change events separately. Do not manufacture missing end dates. Retain source spelling and document date separately from effective date.

Historical coverage: report each LS term separately, including by-elections and nominations. RS uses individual terms, not LS numbers. Unknown coverage is null, not zero. Source-local person IDs remain namespaced; aliases and merges require reviewed evidence and a reversible decision record.
