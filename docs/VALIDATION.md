# Validation evidence

The maintained implementation is checked locally where the editing environment permits it and by the repository's GitHub Actions workflow. Final workflow IDs, exact tested commits and outcomes are recorded after the remote checks finish.

Preservation verification compares all archived byte counts and SHA-256 hashes against `original-artifacts-manifest.json`. Historical build products are not used as maintained runtime artifacts.

## Local result — 2026-12-30

Local verification: 26 pytest cases passed, including all four real-MongoDB integration cases against a disposable MongoDB 7.0.24 instance. Runtime: Python 3.12.16, Dash 3.4.0, Plotly 6.9.0 and PyMongo 4.20.3. Two upstream deprecation warnings were reported (Dash DataTable and its pytest plugin); no test failure was suppressed. Browser checks run in GitHub Actions because this editing workspace restricts browser startup.

## Completed remote validation

[Run 52805006231](https://github.com/TheTechGuy-PH4/CS340/actions/runs/52805006231) passed against maintained commit `4f6bd60fb82dae09dd5fcfe203ff2e569c59bfce`. Python 3.12.16 executed **26 pytest cases with no skips or failures**, including all four real MongoDB integration cases. The disposable MongoDB image reported server version **8.0.40**.

Playwright Chromium 161.0.8219.4 passed the full browser workflow: switching every profile, selecting a stable record ID, applying an empty filter, clearing it, and checking mobile overflow. Desktop and mobile screenshots were retrieved from artifact `18262548031`, visually inspected, and committed without image alteration. The artifact and image hashes are recorded separately.

The first browser attempt exposed an overly broad test selector matching a case-sensitivity button; the selector was corrected to target editable fields. No application failure was suppressed. Upstream Dash deprecation warnings remain visible and documented. No original shelter dataset was available or evaluated.
