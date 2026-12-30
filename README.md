# Rescue Candidate Explorer

A **Python, Dash and MongoDB dashboard** for exploring animal-shelter records: choose a rescue profile, inspect the matching records and breed counts, then select an animal to see its recorded coordinates. This is a maintained edition of Phillip Hogan's undergraduate **CS340 — Client/Server Development** project at Southern New Hampshire University.

The original notebook and CRUD module are preserved. The maintained application runs without Jupyter and defaults to **16 explicitly synthetic records**. The repository did not contain the original shelter dataset or referenced logo, so neither is reconstructed or presented as supplied evidence.

## Preview

![Synthetic-data desktop dashboard](docs/screenshots/dashboard-desktop.png)

[Mobile screenshot](docs/screenshots/dashboard-mobile.png) · [Capture provenance](docs/SCREENSHOT_PROVENANCE.json) · [Passing CI run](https://github.com/TheTechGuy-PH4/CS340/actions/runs/52805006231)

On narrow screens, the table scrolls horizontally within its panel so all source columns remain available.

## Run the synthetic demo

Use Python 3.12; Python 3.11 or later is declared by the package.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
python -m pip install --no-deps -e .
python -m rescue_dashboard --demo
```

Open **http://127.0.0.1:8050**. On Windows, activate with `.venv\Scripts\Activate.ps1`. The demo needs no database credentials, external logo or map tiles. All demo names, IDs, ages and coordinates are fictional. The application binds to loopback by default and uses Dash's local development server.

## Read a configured MongoDB collection

```bash
export MONGODB_URI='mongodb://127.0.0.1:27017/'
export MONGODB_DATABASE='AAC'
export MONGODB_COLLECTION='animals'
python -m rescue_dashboard --mongo
```

Provide credentials securely through your local environment when needed; do not commit them. `.env.example` documents the settings but is not automatically loaded. MongoDB mode must be selected explicitly and fails startup on invalid data or a failed connection; it never silently substitutes synthetic records. The dashboard itself is read-only and does not create, update or delete animals.

The separate `MongoShelter` repository implements current PyMongo CRUD APIs. Writes require a unique `animal_id` index; each write provisions/verifies that index and fails if existing duplicate IDs prevent it. Read-only dashboard startup does not create an index or alter the database. See [data and CRUD contract](docs/DATA_AND_FILTERS.md) before connecting an existing collection.

## What the filters and charts mean

| View or value | Interpretation |
|---|---|
| Rescue profile | A course-derived combination of breed, recorded sex/status and age-at-outcome range |
| Table count | Number of records remaining after the selected profile and table filters; includes all matching pages |
| Breed chart | Counts animals in each breed category, rather than treating breed names as numerical values |
| Focused animal | A stable record ID, retained correctly when the table is sorted or filtered |
| Coordinates | The latitude/longitude stored on that record, not an animal's live location |

Profile switching follows the current selection rather than cumulative button-click history. Empty filters produce a clear empty state. The coordinate view is a tile-free plot, explicitly labeled as such; it is not a street map. These filters create a data shortlist and do **not** determine whether an animal is fit for rescue work.

## Verify the application

```bash
python -m pip install --require-hashes -r requirements-dev.txt
python -m pip install --no-deps -e .
python -m pip check
python scripts/audit_originals.py
python -m pytest -q
python -m playwright install --with-deps chromium
CAPTURE_DOCS=1 python tests/browser_check.py
```

Four integration tests need an explicit `MONGODB_TEST_URI` pointing to a disposable test server. They create unique test databases and remove only those databases afterward. Without that setting they are reported as skipped. CI supplies a disposable MongoDB service and exercises the real CRUD path as well as a Chromium browser workflow.

The maintained dependencies are version- and hash-locked. Dash 3's bundled DataTable emits a deprecation notice; its current behavior is deliberately retained under a `<4` framework bound. A future grid migration requires new browser checks, not an untested major-version upgrade.

[Audit findings](docs/AUDIT_FINDINGS.md) · [Data/filter contract](docs/DATA_AND_FILTERS.md) · [Validation](docs/VALIDATION.md) · [Original manifest](docs/original-artifacts-manifest.json)

The original notebook contains embedded course database credentials. They are absent from maintained code but remain in the preserved private snapshot and original Git history. Rotate them if they are still valid; this repository has not been cleared for public release. The course's Grazioso Salvare scenario is credited without inventing ownership of the missing logo or dataset. No original-dataset performance, deployment, or historical notebook rerun is claimed.
