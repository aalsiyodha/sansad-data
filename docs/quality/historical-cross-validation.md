# Historical cross-source validation

Compare official requested LS term partitions with source-pinned first-position election rows from TCPD, DataMeet and in-rolls ECI results, archival LS biographies (2014/2015), and existing KMI LS18 profiles. Exact normalized name, state and constituency with unique keys on both sides are corroborating observations, not verified person IDs. Party agreement/difference and available TCPD PID are reported separately. No automatic promotion.

Election years approximate the initial general election cohort; term membership also includes by-elections, replacements, nominations and multi-member seats. First-position filtering may omit additional elected members in early multi-member constituencies. Party and geography labels may differ. Unmatched rows are not errors; shared ECI origin does not constitute independent confirmation. Only aggregate metrics appear in public CI, never restricted source rows or identity candidates. Historical official endpoint failures are recorded, not treated as empty data.

Run `python -m collectors.cross_validate_history /tmp/cross-validation.json --terms 15 16 18` in an authorised environment. This first pass measures exact contextual agreement; reviewed aliases, term-specific seat crosswalks and record-level evidence review remain necessary.
