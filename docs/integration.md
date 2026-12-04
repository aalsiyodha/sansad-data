# Integrate Sansad Data

No key, server, framework or repository clone is required. Read the catalogue first. Main is mutable discovery, not an immutable release. Obtain main's commit SHA (GitHub API commits/main or GitHub UI), then use https://raw.githubusercontent.com/aalsiyodha/sansad-data/<commit>/ followed by the catalogue path. Use the same SHA for all related files. For development branch review substitute the actual branch/commit; never assume unmerged files are on main.

| Task | Read | Important limits |
|---|---|---|
| Find a representative, constituency or party | data/members.csv | Source-reported, not verified current; RS constituency blank |
| Build person profiles | data/people.json | Provisional IDs; names not unique |
| Join person, party and seat | data/membership-observations.json, people.json, parties.json, constituencies.json | Join person_id, party_id, constituency_id to id; same commit; constituency_id nullable |
| External identifier lookup | data/identifiers.csv when catalogued | namespace + external_id, inspect review_status; historical identifiers may not be in current roster |
| Question keyword search | per-term CSV or release questions.parquet | Subject metadata, not full text; use official document links |
| Ministry trends | question CSV/Parquet/DuckDB | Duplicate source observations retained; report counting policy |
| MP-level question attribution | Not supported reliably | names in members field are not verified IDs |
| Profiles and portraits | data/member-profiles.json; licensed portrait releases | Source member IDs; URL references are not redistribution permission |
| Historical terms | data/historical-memberships.json | Partial term observations; earlier party/seat unknown |
| PIN candidates | data/pincode-index.json | Approximate overlap, multiple candidates; no verified seat-to-person join |
| Legislative versions | data/legislative-model.json | Configured institutions/terms; reservation and lineage initially empty |
| National party offices | data/party-directory.json, data/party-contacts.csv | Institutional contacts only; partial coverage and source-scoped IDs |
| Contacts, voting, attendance, MPLADS | Check catalogue availability | Never guess or promise planned functionality |

## Minimal pinned consumer
```python
import csv, io, json, urllib.request
repo = "aalsiyodha/sansad-data"
with urllib.request.urlopen("https://api.github.com/repos/"+repo+"/commits/main", timeout=20) as r:
    sha = json.load(r)["sha"]
base = "https://raw.githubusercontent.com/"+repo+"/"+sha+"/"
with urllib.request.urlopen(base+"data/members.csv", timeout=20) as r:
    rows = list(csv.DictReader(io.StringIO(r.read().decode("utf-8-sig"))))
print(sha, len(rows))
```
For production handle rate limits, timeouts, cache the last good snapshot and check hashes. The PIN index currently exceeds the example downloader's default 5,000,000-byte limit; explicitly pass --max-bytes 10000000 for that dataset. Coordinate lookup is not published. See quality/foundation-review.md for readiness. See examples/fetch_dataset.py for a fail-closed implementation.

## Bulk
Select the release actually published; verify manifest assets and SHA-256 before use. A release tag is not a source commit. Do not infer the tag from a hash or assume latest contains a particular file. Question source dates and import dates differ. Query Parquet locally with DuckDB; avoid transferring full archives to mobile clients. For full text follow supplied official PDF/DOC links where available.

## Data semantics and licensing
Read data-dictionary.md, data-model.md, status.md, ../CITATION.md and ../LICENSE-DATA.md. Code MIT; original data CC BY 4.0; upstream terms apply separately. Cite source and revision. No claim of certified standards compliance. Prefer local fixtures in tests. Do not interpret missing seats as vacancies or unsupported fields as facts.
