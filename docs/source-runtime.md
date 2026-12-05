# Source runtime and replay

Inspired by Neta Resume's content-addressed provenance and separation of Git-owned manifests from runtime state. Python stdlib SQLite, no hosted database, orchestration service or admin UI.

- config/source-manifests.json: source-specific hosts, rate limits, retries, response and request caps, minimum counts, partition coverage regression threshold, quarantine threshold and contract version. Unimplemented adapters disabled.
- config/source-controls.json: Git-wide pause/quarantine controls with actor, reason and date. A reviewed commit removes the block; local resume cannot override it.
- SANSAD_SOURCE_STORE or ~/.local/share/sansad-data/source-store: private SQLite ledger outside checkout, mode 0700 directory and 0600 database on POSIX. Exact bytes deduplicated by SHA-256; run metadata, source/partition, manifest hash, URLs, retrieval timestamps, output hash, failure and control audit. Schema failures and count regression quarantine immediately; repeated operational failures quarantine after threshold. Serial transactions; interrupted execution rolls back.
- Integrated: official current/historical and Hindi roster acquisition, PRS pilot and Wikidata. Legacy collectors and unimplemented adapters not covered. Raw responses may contain restricted information; use only authorised private storage. Do not upload database/raw bytes to public CI.
- Hosted GitHub runners are ephemeral: private replay bytes and local failure counts persist only within that runner. For durable replay across jobs use a private persistent runner/store; Git controls persist across CI. Source rights and reviewed identity safeguards are separate.

## Commands

```sh
export SANSAD_SOURCE_STORE="$HOME/.local/share/sansad-data/source-store"
python -m collectors.source_runtime status
python -m collectors.official_history /tmp/ls-history --terms 1 2 3
# Copy the run_id printed during acquisition.
python -m collectors.source_runtime replay RUN_ID /tmp/replayed.json
python -m collectors.source_runtime quarantine digital-sansad-ls --actor maintainer --reason "Schema drift"
python -m collectors.source_runtime resume digital-sansad-ls --actor maintainer --reason "Reviewed fix"
```

Replay uses stored bytes and original dates, verifies ordered URLs and checksums, and reports whether current parser output equals the original hash. Private diagnostic replay of a quarantined source does not imply release approval. No automatic merges or publication.
