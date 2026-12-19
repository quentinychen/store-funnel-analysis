# Work log

A diary of the project, newest entry last.

## Step 0: Setup (Dec 18, 2026) - in progress

**Goal:** get a working project folder and prove that Python can reach BigQuery.

**What was done**
- Checked the PC. Python 3.13 and Git were already installed. The Google Cloud CLI was missing.
- Created the folder, a Git repository and a virtual environment, and installed the packages in [requirements.txt](requirements.txt).
- Wrote [src/bq.py](src/bq.py), the one function that runs every query.
- Wrote the test query, [sql/00_test_connection.sql](sql/00_test_connection.sql), and the script that runs it, [src/step00_test_connection.py](src/step00_test_connection.py).
- Wrote the full explanation: [docs/explained/00_setup.md](docs/explained/00_setup.md).

**Key results**
- All packages installed with no conflicts.
- The query function passed its tests against a pretend BigQuery. No real query has run yet, so there are no data results.

**Decisions** (reasons in [docs/DECISIONS.md](docs/DECISIONS.md))
- Python 3.13, exact package versions, a 5 GB limit per query, and a private GitHub email on commits.

**Problems and fixes**
- `python` opens a Microsoft Store placeholder on this PC. Fix: use `py`, or `.venv\Scripts\python.exe` inside the project.
- `gcloud` failed with "running scripts is disabled on this system". PowerShell blocks script files (`.ps1`) by default, and it picked `gcloud.ps1`. Fix: type `gcloud.cmd`, which does the same job. No security setting was changed.

**What changed in the plan**
- Python 3.13 is used, not 3.12, because it was already installed.

**Waiting on Quentin**
- Create the BigQuery project, install the Google Cloud CLI, sign in, and share the project ID.
