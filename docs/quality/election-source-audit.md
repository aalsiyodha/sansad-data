# Election source discovery and acquisition

These sources supplement official parliamentary membership, not replace it. Election candidates, winners and sitting MPs are distinct observations.

- DataMeet: pinned parliamentary CSV, begins in 1951; source README warns of possible errors. No licence grant established for this file.
- TCPD: pinned June 2023 archive of LokDhaba general election records. Preserve PID as source-native evidence only. Dataset permission under review; no implicit software or data licence.
- in-rolls/eci_results: ECI-based 2024 Lok Sabha results aligned to TCPD columns, but PID fields are intentionally unfilled. Do not assume MIT code licence covers every upstream record.
- Vonter affidavits: publisher archived repository due to MyNeta terms; do not restore old dumps for redistribution.
- Other Neta Resume references remain in source rights register. SURF code and identity algorithm, biography corpus, OpenSanctions, MyNeta API, DataGovIndia, PRS, court data require individual adapters and scope-specific review.

The new diagnostic pipeline verifies exact Git blob, caps decompression, validates CSV headers, reports per-year coverage and nonempty reported PID fields. Exact original bytes retained only in private runtime store (ephemeral on hosted runners), no raw or person records uploaded. Aggregate row counts may include NOTA, by-elections and duplicate candidates; not counts of unique people or seats. No inferred identity links. No new production dataset yet.
