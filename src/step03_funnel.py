"""Step 3: the funnel, open and closed, with an independent check in pandas."""

import pandas as pd

from bq import SUMMARY_DIR, run_sql

SESSION = ["user_pseudo_id", "ga_session_id"]
WINDOW_START = {"full": "2020-11-01", "clean": "2020-11-26"}
STEPS = ["view_item", "add_to_cart", "begin_checkout", "add_payment_info", "purchase"]


def to_long(wide: pd.DataFrame, funnel: str) -> pd.DataFrame:
    """Turn one row per date window into one row per step, with the two rates."""
    steps = [s for s in STEPS if s in wide.columns]
    long = wide.melt(
        id_vars="date_window", value_vars=steps, var_name="step", value_name="sessions"
    )
    # melt orders by step, so each window's rows are already in funnel order.
    by_window = long.groupby("date_window")["sessions"]
    long["share_of_viewers"] = long["sessions"] / by_window.transform("first")
    long["share_of_previous_step"] = long["sessions"] / by_window.shift(1)
    long.insert(0, "funnel", funnel)
    return long.sort_values(["date_window", "share_of_viewers"], ascending=[True, False])


def closed_funnel_in_pandas(
    events: pd.DataFrame, session_dates: pd.DataFrame, steps: list[str]
) -> dict[str, list[int]]:
    """Rebuild the closed funnel without the SQL, to catch mistakes in the SQL."""
    current = None
    reached = []
    for step in steps:
        rows = events[events["event_name"] == step]
        if current is not None:
            # Keep events from sessions still in the funnel, at or after the last step.
            rows = rows.merge(current, on=SESSION)
            rows = rows[rows["event_timestamp"] >= rows["previous_at"]]
        current = (
            rows.groupby(SESSION)["event_timestamp"].min().rename("previous_at").reset_index()
        )
        reached.append(current.merge(session_dates, on=SESSION))
    return {
        window: [int((r["session_date"] >= start).sum()) for r in reached]
        for window, start in WINDOW_START.items()
    }


def main() -> None:
    opened = run_sql("03a_open_funnel.sql", SUMMARY_DIR)
    closed = run_sql("03b_closed_funnel.sql", SUMMARY_DIR)
    closed_no_cart = run_sql("03c_closed_funnel_without_cart.sql", SUMMARY_DIR)

    closed_product_page = run_sql("03e_closed_funnel_product_page.sql", SUMMARY_DIR)

    for row in opened.itertuples():
        share = row.view_item / row.all_sessions
        print(f"{row.date_window}: {row.view_item:,} of {row.all_sessions:,} sessions viewed a product ({share:.1%})")

    funnels = pd.concat(
        [
            to_long(opened, "open"),
            to_long(closed, "closed"),
            to_long(closed_no_cart, "closed_without_cart"),
            to_long(closed_product_page, "closed_from_product_page"),
        ],
        ignore_index=True,
    )
    funnels.to_csv(SUMMARY_DIR / "03_funnel_steps.csv", index=False)
    print(funnels.to_string(index=False, float_format="{:.3f}".format), "\n")

    # Independent check: same question, different tool, and the counts must match.
    events = run_sql("03d_funnel_events.sql")
    session_dates = run_sql("02b_session_steps.sql")[SESSION + ["session_date"]]
    session_dates["session_date"] = pd.to_datetime(session_dates["session_date"])
    # For the product page version, drop view_item events that listed many products.
    product_page_events = events[
        (events["event_name"] != "view_item") | (events["items_listed"] == 0)
    ]
    for name, wide, steps, source in [
        ("closed", closed, STEPS, events),
        ("closed without cart", closed_no_cart, [s for s in STEPS if s != "add_to_cart"], events),
        ("closed from product page", closed_product_page, STEPS, product_page_events),
    ]:
        rebuilt = closed_funnel_in_pandas(source, session_dates, steps)
        for window, counts in rebuilt.items():
            from_sql = wide.loc[wide["date_window"] == window, steps].iloc[0].astype(int).tolist()
            assert counts == from_sql, f"{name}, {window}: pandas {counts}, SQL {from_sql}"
            print(f"check passed: {name}, {window}, SQL and pandas agree on {counts}")


if __name__ == "__main__":
    main()
