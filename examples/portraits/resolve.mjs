// No network calls; authorization and hosting are downstream responsibilities.
export function references(rows, scheme, identifier) {
  return rows.filter(r => r.subject.scheme === scheme && r.subject.identifier === String(identifier));
}
export function approvedImage(rows, scheme, identifier, approvedAssets) {
  const matches = references(rows, scheme, identifier);
  if (matches.length !== 1) return null;
  const entry = approvedAssets.get(matches[0].portrait_id);
  if (!entry || entry.reuseApproved !== true || entry.identityReviewed !== true) return null;
  try {
    const url = new URL(entry.url);
    return url.protocol === 'https:' && !url.username && !url.password ? url.href : null;
  } catch { return null; }
}
