# Step 0: Setup

## What this step does and why it matters

This step builds the workshop before any analysis happens. By the end, the project has:

- its own folder, with a place for each kind of file
- its own private set of Python packages
- a history of every change (Git)
- one safe way to send questions to BigQuery

At work, analysts do this so a teammate can open the project, install the same tools and get the same numbers. That is called being **reproducible**. If nobody can reproduce a number, nobody should base a decision on it.

## The concepts

### Virtual environment (`.venv`)

Python packages are add-ons written by other people. If every project shared one set, updating a package for one project could break another. A virtual environment is a private set of packages for one project, stored in the `.venv` folder.

Example: your `nba_draft_analysis` project can use one version of pandas while this one uses another, and neither notices.

### `requirements.txt`

This is the shopping list of packages. Each line pins an exact version, such as `pandas==3.1.2`. Anyone can rebuild the environment with one command.

| Package | What it does here |
|---|---|
| google-cloud-bigquery | Sends SQL to BigQuery and brings back the answer |
| db-dtypes | Lets pandas understand BigQuery's date and time types |
| pandas | Works with tables in Python |
| pyarrow | Reads and writes parquet files |
| plotly | Draws the charts |
| streamlit | Turns a Python script into a dashboard web page |
| statsmodels | Confidence intervals, significance tests, power calculations |

### Git, commits and `.gitignore`

Git records snapshots of the project. Each snapshot is a **commit**. `.gitignore` lists what Git must never record. Ours leaves out:

- `.venv/`, because it is huge and can be rebuilt from `requirements.txt`
- `data/raw/`, because it can be recreated by running the SQL again
- `.env` and credential files, because they are personal

### BigQuery

BigQuery is Google's database for very large tables. Your laptop sends a question written in SQL. Google's computers read the data and do the work, and only the answer comes back. Nothing large is downloaded.

BigQuery is **columnar**: it stores each column separately. Asking for 2 columns out of 20 reads only those 2, so a query's size depends on which columns you name. This is why `SELECT *` is a bad habit here.

### Dry run

A dry run asks BigQuery "how much data would this query read?" without running it. It is free. The sandbox gives 1 TiB of queries a month (about 1,100 GB), so checking first protects that allowance.

### Parquet

Parquet is a file format for tables, like CSV but smaller and faster. It also remembers types. A CSV turns a date into plain text, while parquet keeps it as a date.

### Signing in (Application Default Credentials)

`gcloud.cmd auth application-default login` opens the browser, you sign in to Google, and a key is saved in your Windows user folder. Python finds it there by itself. No password or key is ever written in this project, which is why the code is safe to publish.

## The code, piece by piece

### `sql/00_test_connection.sql`

```sql
SELECT
  MIN(event_date) AS first_day,
  MAX(event_date) AS last_day,
  COUNT(*)        AS events
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
WHERE _TABLE_SUFFIX = '20201101'
```

- `MIN(event_date)` and `MAX(event_date)` give the earliest and latest day found. Both should be Nov 1, 2020, which proves the filter worked.
- `COUNT(*)` counts rows. In this data one row is one event, such as one page view.
- `AS events` gives the column a readable name.
- `FROM ... events_*` names the data in three parts: project, dataset, table. The data has one table per day (`events_20201101`, `events_20201102` and so on). The `*` is a **wildcard** that means "all tables starting with `events_`".
- `WHERE _TABLE_SUFFIX = '20201101'` keeps one of those tables. `_TABLE_SUFFIX` is whatever the `*` stood for. Without this line the query would read all 92 days.

### `src/bq.py`, function `get_project_id()`

BigQuery needs to know whose allowance to use, and the project ID says that. The function looks in two places in order: the computer's environment variables, then the `.env` file. If it finds nothing, it stops with a message saying how to fix it.

`line.partition("=")` splits `GOOGLE_CLOUD_PROJECT=abc` at the first equals sign into three parts: before, the sign itself, and after. The underscore in `key, _, value` is a Python habit meaning "I don't need this one".

### `src/bq.py`, function `run_sql()`

1. **Read the SQL file.** The SQL lives in its own file so that you, or an interviewer, can read it without digging through Python.
2. **Make a fingerprint.** `hashlib.sha256(...)` turns the SQL text into a short code. The same text always gives the same code, and changing one letter gives a different one.
3. **Look for a saved result.** If the result exists and its fingerprint matches, return it and stop. No query is used.
4. **Dry run.** `QueryJobConfig(dry_run=True, use_query_cache=False)` asks for the size only. `/ 1e9` converts bytes to gigabytes.
5. **Check the limit.** Over 5 GB, `raise RuntimeError` stops the program before any data is read.
6. **Run it.** `client.query(sql)` starts the query, `.result()` waits for it to finish, and `.to_dataframe()` turns the answer into a pandas table, called a **DataFrame**.
7. **Save and log.** The result goes to parquet and the size goes to `data/summary/query_log.csv`.

### `src/step00_test_connection.py`

It runs the test query and prints the answer. `assert` means "stop with an error if this is not true". A query can run without errors and still return nothing, so the script checks that there really were events.

## What happens behind the scenes

1. Python reads the SQL file and sends the text to Google over the internet, with your sign-in key.
2. BigQuery checks the SQL, finds the one daily table and reads only the `event_date` column.
3. Many machines each scan a piece and count it, then the pieces are added together.
4. One row with three columns comes back, and pandas holds it in your laptop's memory.

## Other ways it could have been done

- **Type queries into the BigQuery website.** This is good for exploring, but there's no record of which query made which number.
- **Download the dataset and use only pandas.** It is nested, has millions of rows and would strain a laptop. Letting BigQuery do the heavy work is also how analytics teams do it.
- **Conda in place of venv.** It also works, but venv comes with Python, so there is nothing extra to install.

The choices with their reasons are in [DECISIONS.md](../DECISIONS.md).

## How it was checked

- `pip check` found no conflicts between packages.
- `run_sql()` was tested with a pretend BigQuery, so no account was needed. The test confirmed four things: it saves a result, it reuses that result, it runs again when the SQL changes, and it blocks a query over the limit.
- The test query ran on the real BigQuery and found events on the right day.

## Problems along the way

Typing `python` on this PC gives "Python was not found". The cause is that Windows ships a placeholder called `python` that only points to the Microsoft Store. The real Python is started with `py`. Inside this project, use `.venv\Scripts\python.exe`, which always works and always uses the right packages.

Typing `gcloud` gave "running scripts is disabled on this system". PowerShell has a safety rule, the **execution policy**, that blocks script files ending in `.ps1`. Google installs both `gcloud.ps1` and `gcloud.cmd`, and PowerShell picks the first. Typing `gcloud.cmd` runs the other one, which the rule doesn't cover. The common advice online is to loosen the policy, but that weakens a protection for no gain here.

The first sign-in failed with "scope is required but not consented". A **scope** is one permission that a program asks for. Google's page shows it as a checkbox, and the Google Cloud one wasn't ticked.

## Mistakes beginners usually make here

- Installing packages without using the virtual environment, then wondering why the import fails.
- Committing a key or password to Git. Deleting it later doesn't remove it from the history.
- Adding `LIMIT 10` to make a query cheaper. BigQuery usually still reads the whole columns, so `LIMIT` shortens the answer and not the reading.
- Confusing the project **name** with the project **ID**. BigQuery needs the ID.

## Result

The dry run said 0.0003 GB. The query returned 31,272 events, all on Nov 1, 2020. The connection works.
