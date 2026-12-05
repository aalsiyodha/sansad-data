# Roster drift checks

The new collectors.drift.compare function compares equivalent source-scoped, date-bounded roster snapshots and reports house-count, missing-field, duplicate-ID and identity-removal anomalies. Defaults are provisional review thresholds (15 members, 2 percentage points missingness, 2% ID removal). It is not wired to automatic promotion: source scope, baseline provenance and reviewed election or dissolution transitions must first be enforced. Synthetic tests do not establish real-world threshold calibration. No new blocking gate for existing releases is activated.
