"""Step 2: tracking audit. Checks whether the funnel events can be trusted.

Every number in docs/tracking_audit.md is printed here and saved to
data/summary/02_audit_summary.csv.
"""

import pandas as pd

from bq import SUMMARY_DIR, run_sql

SESSION = ["user_pseudo_id", "ga_session_id"]

# First day on which add_to_cart is recorded normally. See docs/DECISIONS.md.
CLEAN_START = pd.Timestamp("2020-11-26")


def main() -> None:
    daily = run_sql("02a_funnel_events_by_day.sql", SUMMARY_DIR)
    sessions = run_sql("02b_session_steps.sql")
    purchases = run_sql("02c_purchases.sql")
    list_lengths = run_sql("02d_items_per_event.sql", SUMMARY_DIR)
    page_types = run_sql("02e_view_item_page_types.sql", SUMMARY_DIR).set_index("list_type")
    daily["day"] = pd.to_datetime(daily["day"])
    sessions["session_date"] = pd.to_datetime(sessions["session_date"])
    purchases["day"] = pd.to_datetime(purchases["day"])

    findings: list[tuple[str, float]] = []

    def record(name: str, value: float) -> None:
        findings.append((name, value))

    # --- 1. Days on which cart tracking was missing or thin -------------------
    before = daily[daily["day"] < CLEAN_START]
    after = daily[daily["day"] >= CLEAN_START]
    record("days before clean window", len(before))
    record("days before clean window with zero add_to_cart", (before["add_to_cart"] == 0).sum())
    record("median add_to_cart per day, before", before["add_to_cart"].median())
    record("median add_to_cart per day, clean window", after["add_to_cart"].median())
    record("lowest add_to_cart day, clean window", after["add_to_cart"].min())

    # --- 2. Is shipping a separate step, or does it fire with checkout? -------
    both = sessions.dropna(subset=["begin_checkout_at", "add_shipping_info_at"])
    gap_seconds = (both["add_shipping_info_at"] - both["begin_checkout_at"]) / 1e6
    clean_both = both["session_date"] >= CLEAN_START
    record("sessions with begin_checkout", sessions["begin_checkout_at"].notna().sum())
    record("sessions with add_shipping_info", sessions["add_shipping_info_at"].notna().sum())
    record("share within 1 second of each other, all days", (gap_seconds.abs() < 1).mean())
    record(
        "share within 1 second of each other, clean window",
        (gap_seconds[clean_both].abs() < 1).mean(),
    )

    # --- 3. Purchases with no earlier funnel step -----------------------------
    bought = sessions[sessions["purchase_at"].notna()]
    for label, group in [
        ("all days", bought),
        ("clean window", bought[bought["session_date"] >= CLEAN_START]),
    ]:
        record(f"purchase sessions, {label}", len(group))
        for step in ["view_item", "add_to_cart", "begin_checkout", "add_payment_info"]:
            # fillna(False): a step that never happened did not happen earlier.
            earlier = (group[f"{step}_at"] < group["purchase_at"]).fillna(False)
            record(f"purchase sessions with no earlier {step}, {label}", (~earlier).sum())

    # Could the missing cart event be a cart filled in an earlier visit?
    no_cart = bought[
        (bought["session_date"] >= CLEAN_START) & bought["add_to_cart_at"].isna()
    ]
    carts = sessions.loc[
        sessions["add_to_cart_at"].notna(), ["user_pseudo_id", "add_to_cart_at"]
    ].rename(columns={"add_to_cart_at": "any_cart_at"})
    matched = no_cart[SESSION + ["purchase_at"]].merge(carts, on="user_pseudo_id")
    matched = matched[matched["any_cart_at"] < matched["purchase_at"]]
    record("clean window purchase sessions with no cart event at all", len(no_cart))
    record("  of those, same user carted in an earlier session", len(matched.drop_duplicates(SESSION)))

    # --- 4. Steps out of order (by the first time each step happened) ---------
    for first, second in [
        ("view_item", "add_to_cart"),
        ("add_to_cart", "begin_checkout"),
        ("begin_checkout", "add_payment_info"),
        ("add_payment_info", "purchase"),
    ]:
        pair = sessions[sessions["session_date"] >= CLEAN_START].dropna(
            subset=[f"{first}_at", f"{second}_at"]
        )
        reversed_order = pair[f"{second}_at"] < pair[f"{first}_at"]
        record(f"share where first {second} is before first {first}, clean window", reversed_order.mean())
    pair = sessions[sessions["session_date"] >= CLEAN_START].dropna(
        subset=["view_item_at", "add_to_cart_at"]
    )
    record(
        "share where view_item and add_to_cart have the same timestamp, clean window",
        (pair["view_item_at"] == pair["add_to_cart_at"]).mean(),
    )

    # --- 5. Transaction IDs and duplicates ------------------------------------
    no_id = purchases["transaction_id"].isna() | purchases["transaction_id"].eq("(not set)")
    with_id = purchases[~no_id]
    # An ID alone is not enough: a few IDs are shared by different shoppers.
    repeat = with_id.duplicated(SESSION + ["transaction_id"])
    users_per_id = with_id.groupby("transaction_id")["user_pseudo_id"].nunique()
    record("purchase events", len(purchases))
    record("purchase events with no transaction ID", no_id.sum())
    record("repeat purchase events (same session and ID)", repeat.sum())
    record("revenue in repeat events, USD", with_id.loc[repeat, "revenue_usd"].sum())
    record("transaction IDs shared by different users", (users_per_id > 1).sum())

    # --- 6. Revenue -----------------------------------------------------------
    no_id_paid = purchases[no_id & (purchases["revenue_usd"] > 0)]
    # Without an ID, the best sign of a repeat is the same session and amount.
    no_id_repeat = no_id_paid.duplicated(SESSION + ["revenue_usd"])
    raw = purchases["revenue_usd"].sum()
    clean = raw - with_id.loc[repeat, "revenue_usd"].sum() - no_id_paid.loc[no_id_repeat, "revenue_usd"].sum()
    record("revenue as recorded, USD", raw)
    record("revenue after removing repeats, USD", clean)
    record("share of recorded revenue that was repeats", 1 - clean / raw)

    zero = purchases["revenue_usd"].fillna(0) == 0
    late = purchases["day"] >= "2021-01-26"
    record("purchase events with zero revenue", zero.sum())
    record("  of those, with no items listed", (zero & purchases["items_revenue_usd"].isna()).sum())
    record("  of those, on Jan 26 to 31", (zero & late).sum())
    record("all purchase events on Jan 26 to 31", late.sum())
    best = purchases.groupby(SESSION)["revenue_usd"].max()
    record("purchase sessions with only zero-revenue purchases", (best == 0).sum())

    priced = purchases.dropna(subset=["items_revenue_usd"])
    gap = (priced["revenue_usd"] - priced["items_revenue_usd"]).abs()
    record("purchase events with items to compare", len(priced))
    record("share where revenue equals the item sum exactly", (gap == 0).mean())
    record("share within 1 USD", (gap <= 1).mean())
    record("largest gap, USD", gap.max())

    # --- 7. What view_item and add_to_cart really describe --------------------
    single = page_types.loc["empty item list"]
    listing = page_types.loc["has items"]
    record("view_item events", single["events"] + listing["events"])
    record("view_item events with an empty item list", single["events"])
    record("  share of those whose page title is a product name", single["title_is_a_product_name"] / single["events"])
    record(
        "  share of the rest on category, home or search pages",
        (listing["title_is_a_category_page"] + listing["title_is_home_or_search"]) / listing["events"],
    )
    cart_lists = list_lengths[list_lengths["event_name"] == "add_to_cart"]
    record(
        "share of add_to_cart events that list exactly 12 items",
        cart_lists.loc[cart_lists["items_listed"] == "12", "events"].sum() / cart_lists["events"].sum(),
    )

    summary = pd.DataFrame(findings, columns=["check", "value"])
    summary["value"] = summary["value"].astype(float).round(4)
    summary.to_csv(SUMMARY_DIR / "02_audit_summary.csv", index=False)
    for check, value in summary.itertuples(index=False):
        print(f"{check:<80}{value:>14,.4g}" if value < 1 else f"{check:<80}{value:>14,.0f}")


if __name__ == "__main__":
    main()
