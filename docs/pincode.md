# PIN-to-constituency mapping

The [published index](../data/pincode-index.json) covers 19,312 PINs and 543 electoral seat polygons in the approximate 2024 community reference. The [versioned copy](../data/geography/in-pc-2024-reference/pincode-index.json) preserves the edition. First computation: 10,656 ambiguous including four unmatched; 8,656 single-candidate complete under the engine's criteria. Not independently verified.

For each six-digit string PIN, read pins[pin].matches, then resolve each match.id in seats. fraction is intersection area divided by postal polygon area, not population or probability. Keep every candidate including slivers; never silently select a winner. coverage can differ from 1 because of gaps or overlaps. Missing and unmatched are distinct. The seat IDs are edition-scoped source keys, not canonical constituency identifiers. Verify actual electoral constituency via https://electoralsearch.eci.gov.in/.

Sources: Government Open Data License India postal boundaries and 2024 community electoral reference (DataMeet CC BY-SA 2.5 India base, Unlicense supplements), via https://github.com/yashveeeeeeer/india-geodata. Source hashes are embedded. The edition includes Assam 2023 and J&K 2022 updates; small-area accuracy is not certified.

Build: see collectors/build_geography.py and config/legislatures.json. Future editions require reviewed sources and configured seat counts. Browser location lookup needs point-in-polygon against compatible boundaries; no published coordinate API is asserted. No DIGIPIN dependency.
