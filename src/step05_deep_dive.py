"""Step 5: test the primary hypothesis, then find where cart sessions stop."""

import pandas as pd

from bq import SUMMARY_DIR, run_sql
from rates import CLEAN_START, MIN_SEGMENT, SESSION, compare, load_clean_sessions, rate_table


def split(df: pd.DataFrame, outcome: str) -> dict[str, float]:
    """Compare mobile with desktop. A positive gap means mobile is higher."""
    return compare(
        df.loc[df["device"] == "mobile", outcome], df.loc[df["device"] == "desktop", outcome]
    )


def added_products() -> pd.DataFrame:
    """One row per session and product that was really added to the cart.

    Most cart events list a page of 12 products. Only the rows with a quantity
    are treated as added.
    """
    items = run_sql("05b_cart_items.sql")
    return items[items["has_quantity"]].sort_values("first_at")


def product_categories() -> pd.Series:
    """Each product's most common category in purchases, where names are tidy."""
    bought = run_sql("05c_purchase_items.sql")
    bought = bought[~bought["item_category"].fillna("").isin(["", "(not set)"])]
    return bought.groupby("item_name")["item_category"].agg(lambda c: c.mode().iloc[0])


def main() -> None:
    sessions = load_clean_sessions()
    carts = sessions[sessions["did_cart"]].copy()

    # --- Primary comparison and the checks planned in docs/hypothesis.md ------
    rows = [{"comparison": "PRIMARY: cart to checkout, by session", **split(carts, "did_checkout")}]

    # Each user once. Users seen on both devices can't belong to one group.
    users = (
        carts[carts["device"].isin(["mobile", "desktop"])]
        .groupby("user_pseudo_id")
        .agg(did_checkout=("did_checkout", "max"), devices=("device", "nunique"), device=("device", "first"))
    )
    rows.append({"comparison": "check: by user", **split(users[users["devices"] == 1], "did_checkout")})

    open_carts = sessions[sessions["any_cart"]]
    rows.append({"comparison": "check: open funnel", **split(open_carts, "any_checkout")})

    buyers = sessions[sessions["any_purchase"]].copy()
    buyers["no_cart_event"] = ~buyers["any_cart"].astype(bool)
    rows.append({"comparison": "check: purchases with no cart event", **split(buyers, "no_cart_event")})

    primary = pd.DataFrame(rows)
    primary.to_csv(SUMMARY_DIR / "05_primary_comparison.csv", index=False)
    print(primary.round(4).to_string(index=False), "\n")

    # --- Does the answer hold inside each week, source and category? ----------
    carts["week"] = carts["session_date"].dt.to_period("W-SUN").dt.start_time.dt.strftime("%Y-%m-%d")
    first_product = added_products().drop_duplicates(SESSION)[SESSION + ["item_name"]]
    carts = carts.merge(first_product, on=SESSION, how="left")
    carts["category"] = carts["item_name"].map(product_categories()).fillna("no category found")

    strata = []
    for dimension in ["week", "session_medium", "category"]:
        for value, group in carts.groupby(dimension):
            sizes = group["device"].value_counts()
            if min(sizes.get("mobile", 0), sizes.get("desktop", 0)) >= MIN_SEGMENT:
                strata.append({"dimension": dimension, "value": value, **split(group, "did_checkout")})
    strata = pd.DataFrame(strata)
    strata.to_csv(SUMMARY_DIR / "05_gap_by_segment.csv", index=False)
    print(strata.round(4).to_string(index=False), "\n")
    print("segments tested:", len(strata), "| intervals excluding zero:",
          int(((strata["ci_low"] > 0) | (strata["ci_high"] < 0)).sum()),
          "| gaps of 5 points or more:", int((strata["gap"].abs() >= 0.05).sum()), "\n")

    weekly = rate_table(carts, "week", "did_checkout")
    weekly.to_csv(SUMMARY_DIR / "05_weekly_checkout_rate.csv", index=False)
    print(weekly.round(3).to_string(index=False), "\n")

    # --- Where between cart and checkout do sessions stop? --------------------
    path = run_sql("05e_cart_to_checkout_path.sql").merge(
        sessions[SESSION + ["device", "did_purchase"]], on=SESSION
    )
    checked_out = path["checkout_at"].notna()
    # A page counts only if it was seen before checkout, or if there was no checkout.
    saw_cart_page = path["cart_page_at"].notna() & (
        ~checked_out | (path["cart_page_at"] <= path["checkout_at"]).fillna(False)
    )
    saw_login = path["login_page_at"].notna() & (
        ~checked_out | (path["login_page_at"] <= path["checkout_at"]).fillna(False)
    )
    parts = []
    for device in ["all", "desktop", "mobile"]:
        keep = path["device"].eq(device) if device != "all" else pd.Series(True, index=path.index)
        parts.append({
            "device": device,
            "carts": keep.sum(),
            "never_opened_cart_page": (keep & ~saw_cart_page).sum(),
            "opened_cart_page": (keep & saw_cart_page).sum(),
            "left_without_login_page": (keep & saw_cart_page & ~saw_login & ~checked_out).sum(),
            "left_after_login_page": (keep & saw_cart_page & saw_login & ~checked_out).sum(),
            "began_checkout": (keep & checked_out).sum(),
        })
    parts = pd.DataFrame(parts)
    assert (parts["never_opened_cart_page"] + parts["opened_cart_page"] == parts["carts"]).all()
    assert (
        parts[["left_without_login_page", "left_after_login_page", "began_checkout"]].sum(axis=1)
        == parts["opened_cart_page"]
    ).all()
    parts["cart_page_to_checkout"] = parts["began_checkout"] / parts["opened_cart_page"]
    parts.to_csv(SUMMARY_DIR / "05_cart_to_checkout_path.csv", index=False)
    print(parts.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
