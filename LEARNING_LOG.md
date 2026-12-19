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
| Event data | One row is one action, not one visit | [step 1](docs/explained/01_explore.md) |
| `UNNEST` | Turns a list inside a cell into rows | `sql/01c_session_key.sql` |
| Session key | User ID plus session number | `sql/01c_session_key.sql` |
| CTE | A named step inside a query | `sql/01c_session_key.sql` |
| `COUNTIF` | Counts only rows that meet a condition | `sql/01b_daily_counts.sql` |
| `ARRAY_AGG ... LIMIT 1` | Takes the first value in time order | `sql/01e_session_attributes.sql` |
| First touch and session source | First ever visit against this visit | [step 1](docs/explained/01_explore.md) |
| Tracking audit | Checking events before trusting them | [step 2](docs/explained/02_tracking_audit.md) |
| `MIN(IF(...))` | The first time one kind of event happened | `sql/02b_session_steps.sql` |
| `HAVING` | Filters after grouping, while `WHERE` filters before | `sql/02b_session_steps.sql` |
| `duplicated()` | pandas marks the second and later copies | `src/step02_tracking_audit.py` |
| Open and closed funnel | Any order, or strictly in order | [step 3](docs/explained/03_funnel.md) |
| `LEFT JOIN` | Keeps rows that have no match | `sql/03b_closed_funnel.sql` |
| `melt` | Turns columns into rows | `src/step03_funnel.py` |
| `shift(1)` | Puts the previous row's value beside this one | `src/step03_funnel.py` |
| Independent check | The same answer from two different methods | `src/step03_funnel.py` |
