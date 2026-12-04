# Contributing

Report a correction with the dataset, record ID or row key, official evidence URL and proposed correction. Do not include private contact details. Use the correction issue template.

For a new source, provide coverage, licence, source identifiers, fixtures, update cadence and validation tests. Never merge identities based solely on names.

Run offline checks: python -m pip install -r requirements.txt; python -m unittest discover -s tests; python collectors/build_all.py.

Weekly publication must preserve the last good snapshot on failure. See docs/developer-contract.md and docs/status.md. Do not force-push publication branches.
