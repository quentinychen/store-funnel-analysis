# Learning log

| Concept | In one line | Where it's used |
|---|---|---|
| Virtual environment | A private set of packages for one project | `.venv`, [step 0](docs/explained/00_setup.md) |
| Pinned versions | Exact package versions, so installs always match | `requirements.txt` |
| `.gitignore` | The list of files Git must never record | `.gitignore` |
| Wildcard table | `events_*` reads many daily tables as one | `sql/00_test_connection.sql` |
| `_TABLE_SUFFIX` | Filters a wildcard to the days you want | `sql/00_test_connection.sql` |
| Dry run | A free check of a query's size | `src/bq.py` |
| Columnar storage | Cost depends on the columns you read | [step 0](docs/explained/00_setup.md) |
| Hash | A short fingerprint that changes when the text changes | `src/bq.py` |
| Parquet | A compact table file that keeps column types | `src/bq.py` |
| `assert` | Stops the program if something isn't true | `src/step00_test_connection.py` |
