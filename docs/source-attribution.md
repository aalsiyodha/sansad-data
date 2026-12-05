# Sources, attribution and reuse

Source-specific attribution is machine-readable in [config/source-attribution.json](../config/source-attribution.json). The human-facing acknowledgement is [NOTICE.md](../NOTICE.md). This inventory supplements (does not override) existing pinned source manifests and dataset licenses.

| Source | Role | Release treatment |
| --- | --- | --- |
| Digital Sansad | Official roster, LS1–18, names, institutional email, portraits | Review each scope; portal copyright policy asks for permission: https://sansad.in/ls/privacyPolicy |
| Know More India | Pinned LS questions and profiles | Preserve existing pinned terms and credits |
| RTI Wiki | Existing secondary roster | Preserve existing baseline; verify source-specific terms |
| Wikidata | QIDs and multilingual structured facts | CC0 structured data; no automatic joins |
| TCPD/PCT/SURF | Historical election data, identity research | Seek dataset-specific permission, software license separate |
| PRS MP Track | Attendance and activity | Non-commercial with acknowledgement: https://prsindia.org/aboutus/disclaimer ; separate from unrestricted data |
| ADR/MyNeta | Candidate affidavit transcription | Rights and bulk-use review; ECI filing is separate |
| DataMeet / Vonter | Maps, election and affidavit backfills | Exact asset/license and upstream review; do not blanket relicense |
| OpenSanctions | Cross-validation | Non-commercial terms; commercial license generally required: https://www.opensanctions.org/docs/bulk/ |
| Wikimedia Commons | Portraits | Individual file license, author and attribution |

Neta Resume's NOTICE, docs/data-sources.md and source registry (commit 75e1245e152f6f78100d1eaee4ea38eec2052c70) inspired this source inventory. The source references include Indian Politician Bios, MyNeta API, DataGovIndia, Bharat Courts and OpenJustice. Discovery is not ingestion or permission. Where their documents conflict (e.g. PRS licensing), use the source publisher's own terms. Never infer that MIT code or public visibility permits unrestricted use of its output.

## Required on every new release
Dataset ID and version, publisher and source URLs, source revision or response hashes, retrieval and reporting dates where known, terms/permission evidence and scope, transforms, counts and limitations, identity status, per-asset SHA-256, schema version, and citation text. No private permission correspondence published unless authorised; use a public permission reference or a redacted decision reference. Record missing values as unknown; never fabricate.
