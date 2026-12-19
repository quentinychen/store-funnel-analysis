"""Step 1: explore the data. Runs each query once and prints what it shows."""

import pandas as pd

from bq import SUMMARY_DIR, run_sql

# Show every column and row in the terminal, not a shortened "..." view.
pd.set_option("display.width", 200, "display.max_columns", None, "display.max_rows", 100)

# Google replaced some values for privacy. These spellings all mean "not known".
UNKNOWN = {"<Other>", "(not set)", "(data deleted)", ""}


def is_unknown(column: pd.Series) -> pd.Series:
    """True where a value is scrambled, blank or missing."""
    return column.isna() | column.isin(UNKNOWN)


def main() -> None:
    print(run_sql("01a_event_counts.sql", SUMMARY_DIR), "\n")

    daily = run_sql("01b_daily_counts.sql", SUMMARY_DIR)
    print(daily.describe(), "\n")
    print("Quietest days:\n", daily.nsmallest(3, "events"), "\n")

    print(run_sql("01c_session_key.sql", SUMMARY_DIR).T, "\n")
    print(run_sql("01d_source_by_event.sql", SUMMARY_DIR), "\n")

    attributes = run_sql("01e_session_attributes.sql")
    total = attributes["sessions"].sum()
    for column in attributes.columns.drop("sessions"):
        # dropna=False keeps missing values as their own group instead of hiding them.
        counts = attributes.groupby(column, dropna=False)["sessions"].sum()
        unknown = attributes.loc[is_unknown(attributes[column]), "sessions"].sum()
        print(f"{column}: {unknown / total:.1%} of sessions unknown")
        print(counts.sort_values(ascending=False).head(12), "\n")

    print(run_sql("01f_item_categories.sql", SUMMARY_DIR), "\n")


if __name__ == "__main__":
    main()
