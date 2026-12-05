# Biographical and career observations

Use biography-observations.json or CSV, as discovered through the catalogue. Data derives from the pinned KMI LS18 source CSV. Preserve source-scoped identifiers, raw labels and nulls. Occupation groups are nonexclusive, exact vocabulary mappings in config/occupation-groups.json; unmapped labels remain available. A missing group does not prove absence of that occupation. CSV array fields contain JSON arrays.

Birth dates are source reported; age_on_2024_06_04 is an explicitly dated election-result-era reference, not current age or age at oath. For another date calculate completed years from birth_date. Never infer living status from birth date. Died is an explicit source status; resigned does not establish vital status. Distinct reported LS terms do not prove uninterrupted membership or complete careers. Prior MLA service is unknown until state legislature evidence is integrated. No nationwide MLA collection is asserted. Source status describes the source snapshot, not today's office.

Canonical person IDs are populated only via the reviewed registry. The dataset is not a caste/religion inference or targeted contact directory. Use public institutional correspondence separately. Future enrichment can use verified official RS biographies and state legislature/election histories; keep their source and temporal scope distinct.

biography-quality.json measures actual coverage, not targets. No new runtime service is required.

## Historical expansion

Pinned TCPD RS v1.30 and four archived in-rolls biography snapshots now have private enrichment adapters. Birth years never become invented dates, professional labels are retained, and RS observations preserve their term scope. TCPD historical assembly results and in-rolls recent assembly results have a pinned first-position observation adapter. Shared TCPD PID is a review candidate only, not proof of prior MLA membership. No nationwide current MLA roster, exact current MLA ages or reviewed prior-MLA associations have been published. Results are staged outside the repository; CI logs report aggregates only. See historical-biographies.yml.
