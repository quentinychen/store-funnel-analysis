"""One safe way to run BigQuery queries, shared by every step of the project.

Every query goes through run_sql(), which:
  1. reads the SQL from a file in sql/,
  2. returns the saved result if that exact SQL has already been run,
  3. otherwise does a free dry run to see how much data it would read,
  4. refuses to run if that is over a limit,
  5. runs it, saves the result as parquet, and logs the size.
"""

import csv
import hashlib
import os
from datetime import datetime
from pathlib import Path

import pandas as pd
from google.cloud import bigquery

# This file is src/bq.py, so the project folder is two levels up. Building paths
# from here means the scripts work no matter which folder you run them from.
ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = ROOT / "sql"
RAW_DIR = ROOT / "data" / "raw"
SUMMARY_DIR = ROOT / "data" / "summary"
QUERY_LOG = SUMMARY_DIR / "query_log.csv"

# The public dataset is stored in the US, and queries must run where the data is.
LOCATION = "US"

# The sandbox allows about 1,000 GB of queries a month. Stopping at 5 GB per
# query means one mistake cannot use up a large part of that.
DEFAULT_MAX_GB = 5.0


def get_project_id() -> str:
    """Return the Google Cloud project ID from the environment or the .env file."""
    if os.environ.get("GOOGLE_CLOUD_PROJECT"):
        return os.environ["GOOGLE_CLOUD_PROJECT"]

    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            key, _, value = line.partition("=")
            if key.strip() == "GOOGLE_CLOUD_PROJECT" and value.strip():
                return value.strip()

    raise RuntimeError("No project ID found. Copy .env.example to .env and fill it in.")


def run_sql(
    sql_file: str,
    folder: Path = RAW_DIR,
    max_gb: float = DEFAULT_MAX_GB,
    client: bigquery.Client | None = None,
) -> pd.DataFrame:
    """Run sql/<sql_file> and return the result as a pandas DataFrame.

    folder is RAW_DIR for large results (not uploaded to GitHub) or SUMMARY_DIR
    for small tables that the dashboard needs (uploaded).
    """
    sql = (SQL_DIR / sql_file).read_text(encoding="utf-8")
    stem = Path(sql_file).stem
    result_file = folder / f"{stem}.parquet"

    # A hash is a short fingerprint of the text. If the SQL changes, so does the
    # fingerprint, which stops us from reusing a result made by an older query.
    fingerprint = hashlib.sha256(sql.encode("utf-8")).hexdigest()[:12]
    fingerprint_file = RAW_DIR / f"{folder.name}_{stem}.sqlhash"
    if (
        result_file.exists()
        and fingerprint_file.exists()
        and fingerprint_file.read_text() == fingerprint
    ):
        print(f"{sql_file}: using the saved result, no query run")
        return pd.read_parquet(result_file)

    client = client or bigquery.Client(project=get_project_id(), location=LOCATION)

    # A dry run checks the SQL and reports its size without running it. The cache
    # is off so that the size is the real one and not zero.
    dry_config = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
    dry_run_bytes = client.query(sql, job_config=dry_config).total_bytes_processed
    gb = dry_run_bytes / 1e9
    print(f"{sql_file}: dry run says {gb:.4f} GB")
    if gb > max_gb:
        raise RuntimeError(f"{sql_file} would read {gb:.2f} GB, over the {max_gb} GB limit")

    # The REST API is used for the download because the faster Storage API needs
    # an extra package and these results are small.
    df = client.query(sql).result().to_dataframe(create_bqstorage_client=False)

    folder.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    df.to_parquet(result_file, index=False)
    fingerprint_file.write_text(fingerprint)
    _log_query(sql_file, gb, len(df))
    print(f"{sql_file}: {len(df):,} rows saved to {result_file.relative_to(ROOT)}")
    return df


def _log_query(sql_file: str, gb: float, rows: int) -> None:
    """Add one line to the query log, so data use can be checked later."""
    is_new = not QUERY_LOG.exists()
    QUERY_LOG.parent.mkdir(parents=True, exist_ok=True)
    with QUERY_LOG.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(["run_at", "sql_file", "dry_run_gb", "rows"])
        writer.writerow(
            [datetime.now().isoformat(timespec="seconds"), sql_file, f"{gb:.4f}", rows]
        )
