"""Small statistics helpers shared by the analysis steps."""

import pandas as pd
from statsmodels.stats.proportion import (
    confint_proportions_2indep,
    proportion_confint,
    proportions_ztest,
)

SESSION = ["user_pseudo_id", "ga_session_id"]
CLEAN_START = pd.Timestamp("2020-11-26")

# Below about 350 sessions, a rate near 36% is uncertain by more than 5 points
# either way, which is the smallest gap we care about (docs/hypothesis.md).
MIN_SEGMENT = 350

# Scrambled or missing values are kept together as one honest "unknown" group.
UNKNOWN = ["<Other>", "(data deleted)", "(not set)", ""]


def load_clean_sessions() -> pd.DataFrame:
    """The session table for the clean window, with true/false funnel columns."""
    from bq import run_sql

    df = run_sql("05a_session_funnel.sql")
    df["session_date"] = pd.to_datetime(df["session_date"])
    df = df[df["session_date"] >= CLEAN_START].copy()
    for step in ["view", "cart", "checkout", "payment", "purchase"]:
        df[f"did_{step}"] = df[f"{step}_at"].notna()
    for column in ["session_medium", "first_touch_medium"]:
        df[column] = df[column].fillna("unknown").replace(UNKNOWN, "unknown")
    return df


def rate_table(df: pd.DataFrame, group: str | list[str], outcome: str) -> pd.DataFrame:
    """Rate of a true/false column per group, with a 95% Wilson interval."""
    table = df.groupby(group)[outcome].agg(successes="sum", n="size").reset_index()
    table["successes"] = table["successes"].astype(int)
    table["rate"] = table["successes"] / table["n"]
    low, high = proportion_confint(table["successes"], table["n"], method="wilson")
    table["ci_low"], table["ci_high"] = low, high
    return table


def compare(a: pd.Series, b: pd.Series) -> dict[str, float]:
    """Compare two true/false columns: gap (a minus b), 95% interval and p-value."""
    successes = [int(a.sum()), int(b.sum())]
    sizes = [len(a), len(b)]
    _, p_value = proportions_ztest(successes, sizes)
    # Newcombe's method builds the interval from two Wilson intervals.
    low, high = confint_proportions_2indep(
        successes[0], sizes[0], successes[1], sizes[1], method="newcomb"
    )
    rate_a, rate_b = successes[0] / sizes[0], successes[1] / sizes[1]
    return {
        "n_a": sizes[0], "rate_a": rate_a, "n_b": sizes[1], "rate_b": rate_b,
        "gap": rate_a - rate_b, "ci_low": low, "ci_high": high, "p_value": p_value,
    }
