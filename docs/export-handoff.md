# Export handoff contract (pre-v1)

The first manifest integrity gate is `python -m collectors.validate_export MANIFEST --git-root STAGED_GIT --release-root DOWNLOADED_ASSETS --rights APPROVAL_REGISTRY`. It checks schema, unique sources/artifacts, scope-specific separate rights decisions, paths, symlinks, byte counts, streaming SHA-256 and row counts for CSV, JSON arrays, JSONL and Parquet. Release-only assets are checked identically, not skipped. The approval registry must be independently maintained and reviewed; an export cannot grant itself rights. Synthetic tests exercise negative cases.

This is a component, not a complete publishing service. Dataset-specific field/schema validation, approved rights registry governance, actual release-asset downloads, immutable tagging, PR enforcement, and rollback remain to be integrated. No real export manifest or rights approvals are created in this increment. Existing assets remain available.

Pre-v1: no external consumers are known; deliberate breaking improvements are acceptable with documented migration and verified last-good recovery. No force-push or history rewrite needed.
