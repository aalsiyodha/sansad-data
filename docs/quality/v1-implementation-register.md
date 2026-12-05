# Foundation v1 — implementation and limitations register

Updated 2026-12-05. Development branch: v1-foundation-hardening. Production main remains unchanged. This register distinguishes code, successful executions, public datasets and verified coverage.

| Workstream | Evidence / commit | Actual status | Remaining limitations |
|---|---|---|---|
| Identity validation | [42d3ead](https://github.com/aalsiyodha/sansad-data/commit/42d3eade01fbe48eac3bdec48fb885295fd0a91f) | Validator implemented | Existing IDs remain provisional; durable alias/merge/split ledger and independent source evidence required |
| Profile projection | [4c205aa](https://github.com/aalsiyodha/sansad-data/commit/4c205aad9578d64330907a55232021381d20d3de) | Existing data projection implemented; reproducibility tested | Not full historical profiles; no automatic verified joins |
| Tests and build | [8735509](https://github.com/aalsiyodha/sansad-data/commit/8735509c83956a89be586fd99949129b0680f804) | [Successful CI](https://github.com/aalsiyodha/sansad-data/actions/runs/47514584650) | 15 tests are targeted, not comprehensive accuracy certification |
| Historical Rajya Sabha | [c5504fb](https://github.com/aalsiyodha/sansad-data/commit/c5504fbe5a9d1209c13d7096411bef255b3dff1d), [a2c24d0](https://github.com/aalsiyodha/sansad-data/commit/a2c24d043db27ca9543db3941210b4340dd43f24) | [Successful import diagnostics](https://github.com/aalsiyodha/sansad-data/actions/runs/47516866930): 3,538 observations, 2,412 source IDs, 3 warning records, source coverage through 2022-07-20 | Inspect warnings; reconcile identities; collect post-2022 terms; reuse terms unresolved, no public normalized rows released |
| Historical RS annual coverage | [b3e2bdb](https://github.com/aalsiyodha/sansad-data/commit/b3e2bdba0c68877abedf7401ab3a03a14f438f6f) | Diagnostic added | Updated run not yet verified in this review |
| LS1–18 | [fbfaebb](https://github.com/aalsiyodha/sansad-data/commit/fbfaebb2bdbe5e3c01f2ac9526713b3dca6c6059) | Source register only; existing partial LS term observations | No complete term roster importer or verified term counts; include nominations, vacancies, midterm changes and by-elections |
| Electoral histories | fbfaebb; [ec8fd0f](https://github.com/aalsiyodha/sansad-data/commit/ec8fd0f4dadbe91366633ff44de5de27672c1c2c) | Sources and validation contract | No additional election data imported; inspect official ECI and TCPD schemas, licences, candidate IDs and cross-election joins |
| Cabinet history | fbfaebb; ec8fd0f | Sources and validation contract | No dated cabinet appointments ingested; collect LS14–18 including all minister ranks, reshuffles, additional charges and effective dates |
| Public email coverage | 42d3ead | Contact validation contract | No new verified contact rows; official publication and mailbox deliverability differ; avoid private addresses |
| PIN mapping | ec8fd0f | Candidate mapping validation contract | No new geographical intersections or accuracy improvement; existing mapping approximate and boundary-edition scoped |
| Identity review queue | [faaa409](https://github.com/aalsiyodha/sansad-data/commit/faaa4097d09def9888bb7d69c7d4ac0bc3e15a74), [6e4e285](https://github.com/aalsiyodha/sansad-data/commit/6e4e28527015c72965f522b5d8420ecd9ef4cabf) | Generator and workflow committed | Execution not yet verified in this review; no new verified identities claimed |
| Standards | Existing partial Popolo, DCAT, PROV-O, Frictionless projections | No new conformance verified | Validate upstream schemas; document extensions and versioning |

## Release blockers

- No name-only merges. Preserve source identifiers, evidence, reviewer decisions and reversible aliases.
- Publish per-term/per-source coverage with unknown denominators explicitly null; no unsupported completeness claims.
- Distinguish actual membership from election outcomes and ministerial appointments.
- Cabinet snapshots are not change events; document date is not necessarily effective date.
- Contact syntax and DNS checks do not prove mailbox deliverability.
- PIN polygons are not electoral eligibility; no single-seat guarantee.
- Preserve pinned revisions, licence attribution and checksums; no redistribution of source-restricted records.
- Validate actual collectors and consumer integration before promotion to main.

## Next acquisition work

1. Inspect official LS roster responses across terms and archive evidence for every term.
2. Acquire TCPD/ECI election releases and reconcile source keys without name-only joins.
3. Extract cabinet appointment documents, retaining page/document references and uncertain dates.
4. Expand official public role correspondence with source-date evidence.
5. Acquire independent locality/boundary data and benchmark PIN ambiguity and disagreement.
6. Review historical RS source terms and warnings, then publish eligible records and crosswalks.

See historical-source-register.md for sources. Update this register with commit hashes, run URLs, measured coverage and remaining limitations after each implementation increment.

## Neta Resume-inspired increment (2026-12-05)
See ../neta-resume-integration.md for source code findings, changes and compatibility correction. Official diagnostic run 47521825313 observed 783 current records and 571 institutional email fields. The LS1 probe returned 542 records but is not verified as historical. No new public data snapshot or reviewed identity links are claimed. Prior baseline run 47519937614 passed 59 tests and isolated relational build. Latest follow-up checks must pass before promotion. Historical data acquisition and redistribution reviews remain incomplete.
