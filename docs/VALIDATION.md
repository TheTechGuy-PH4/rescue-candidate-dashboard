# Validation evidence

The maintained implementation is checked locally where the editing environment permits it and by the repository's GitHub Actions workflow. Final workflow IDs, exact tested commits and outcomes are recorded after the remote checks finish.

Preservation verification compares all archived byte counts and SHA-256 hashes against `original-artifacts-manifest.json`. Historical build products are not used as maintained runtime artifacts.

## Local result — 2026-12-30

Local verification: 26 pytest cases passed, including all four real-MongoDB integration cases against a disposable MongoDB 7.0.24 instance. Runtime: Python 3.12.16, Dash 3.4.0, Plotly 6.9.0 and PyMongo 4.20.3. Two upstream deprecation warnings were reported (Dash DataTable and its pytest plugin); no test failure was suppressed. Browser checks run in GitHub Actions because this editing workspace restricts browser startup.
