# Portrait consumers

Read the catalogue at one pinned commit, then load portraits.json at that same commit. Match exact source scheme and identifier or a non-null reviewed person_id. Never infer an identity by name. The reference-only index does not grant image reuse or provide a proxy. Use a placeholder until your independently authorized image delivery is available. See resolve.mjs for lookup and selection. A downstream Render, Worker or static host may supply its own approved image URL keyed by portrait_id. No runtime service operated by Sansad Data.
