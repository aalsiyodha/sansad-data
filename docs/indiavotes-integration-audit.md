# IndiaVotes / ParliamentWatch integration audit

Reviewed 2026-12-04 from repository README and LICENSE files. This is a documentation-level audit, not validation of record contents or endpoint availability.

| Repository | Corpus | Rights status |
|---|---|---|
| https://github.com/pranaykotas/parliamentwatch | Committee reports, LS 14–18 per README | LICENSE not found at root; clarify |
| https://github.com/indiavotes/parliamentwatch-data | DRSC, CAG, bills, Law Commission, financial committees | LICENSE not found at root; clarify |
| https://github.com/indiavotes/proceedings-data | LS/RS questions and debates | LICENSE not found at root; clarify |
| https://github.com/indiavotes/sansadsaar-proceedings-data | Earlier proceedings indexes | LICENSE not found at root; clarify |
| https://github.com/indiavotes/SansadSaar | Browser application | MIT, copyright 2026 Chirag Patnaik; not a licence for sibling datasets |

## Integration gates
1. Confirm dataset-specific reuse terms and original source rights; do not copy restricted records or code.
2. Obtain pinned manifests, sample records, schemas and source identifiers. Measure actual corpus coverage instead of quoting targets as counts.
3. Map official member IDs using reviewed crosswalks; never merge on name alone. Preserve original identifiers, document URLs, house, session, publication dates, retrieval dates and upstream revision.
4. Separate document metadata from text and individual participation records. Preserve English/Hindi variants and report versions. Keep ambiguous person links unresolved.
5. Implement independently authored adapters, deterministic shard outputs, checksums, separate last-success and last-change timestamps, extraction status, and per-corpus completeness reports. Reject partial updates and maintain prior good snapshot.
6. Publish only after validation and licensing gates pass; do not import phone numbers. Keep unlicensed candidates as links only.

## Priority
Proceedings first (questions/debates), then committee report metadata; CAG, bills, gazettes and Law Commission as distinct document collections later. Seek coordination with IndiaVotes rather than duplicating its scraping schedules. Existing member directory and normalization remain unchanged.
