"""Step 0: run one tiny query to prove the BigQuery connection works."""

from bq import run_sql

df = run_sql("00_test_connection.sql")
print(df.to_string(index=False))

# Fail loudly if the answer is empty, so that "it ran" also means "it worked".
assert df.loc[0, "events"] > 0, "The query ran but found no events"
print("Connection works.")
