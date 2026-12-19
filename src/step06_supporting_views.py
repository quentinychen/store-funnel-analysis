"""Step 6: short exploratory views by device, source, season and category."""

import pandas as pd
from statsmodels.stats.multitest import multipletests

from bq import SUMMARY_DIR, run_sql
from rates import CLEAN_START, MIN_SEGMENT, SESSION, compare, load_clean_sessions, rate_table
from step05_deep_dive import added_products, product_categories

# Each step of the closed funnel: (name, who is counted, what they do next).
STEPS = [
    ("view to cart", "did_view", "did_cart"),
    ("cart to checkout", "did_cart", "did_checkout"),
    ("checkout to payment", "did_checkout", "did_payment"),
    ("payment to purchase", "did_payment", "did_purchase"),
]


def main() -> None:
    sessions = load_clean_sessions()
    tests = []

    def add_test(view: str, name: str, a: pd.Series, b: pd.Series) -> None:
        if min(len(a), len(b)) >= MIN_SEGMENT:
            tests.append({"view": view, "test": name, **compare(a, b)})

    # --- Device: the steps other than the primary comparison ------------------
    for name, start, end in STEPS:
        if name == "cart to checkout":
            continue  # already tested once, as the primary comparison
        base = sessions[sessions[start]]
        add_test("device", f"{name}: mobile vs desktop",
                 base.loc[base["device"] == "mobile", end], base.loc[base["device"] == "desktop", end])

    # --- Source: each medium against all the others, cart to checkout ---------
    carts = sessions[sessions["did_cart"]]
    for medium in sorted(carts["session_medium"].unique()):
        here = carts["session_medium"] == medium
        add_test("source", f"cart to checkout: {medium} vs rest",
                 carts.loc[here, "did_checkout"], carts.loc[~here, "did_checkout"])

    # --- Season: Nov 26 to Dec 24 against January, as context -----------------
    holiday = sessions["session_date"] <= "2020-12-24"
    january = sessions["session_date"] >= "2021-01-01"
    for name, start, end in STEPS:
        add_test("season", f"{name}: holiday vs January",
                 sessions.loc[holiday & sessions[start], end], sessions.loc[january & sessions[start], end])

    results = pd.DataFrame(tests)
    # Holm's method raises p-values to allow for running many tests.
    results["p_holm"] = multipletests(results["p_value"], method="holm")[1]
    results.to_csv(SUMMARY_DIR / "06_exploratory_tests.csv", index=False)
    print(f"{len(results)} exploratory tests")
    print(results.round(4).to_string(index=False), "\n")

    # --- The two source fields side by side: do they agree? -------------------
    for column in ["session_medium", "first_touch_medium"]:
        table = rate_table(carts, column, "did_checkout")
        table = table[table["n"] >= MIN_SEGMENT].sort_values("rate", ascending=False)
        table.to_csv(SUMMARY_DIR / f"06_{column}.csv", index=False)
        print(table.round(3).to_string(index=False), "\n")

    # --- Funnel counts per device and source, for the dashboard ---------------
    funnel = (
        sessions.groupby(["device", "session_medium"])[[f"did_{s}" for s in ["view", "cart", "checkout", "payment", "purchase"]]]
        .sum().astype(int).reset_index()
    )
    funnel.to_csv(SUMMARY_DIR / "06_funnel_by_device_source.csv", index=False)

    # --- Product categories: added to cart, then bought in the same session ---
    clean = sessions[SESSION]
    added = added_products().drop_duplicates(SESSION + ["item_name"]).merge(clean, on=SESSION)
    bought = run_sql("05c_purchase_items.sql")[SESSION + ["item_name"]].drop_duplicates()
    bought["bought"] = True
    added = added.merge(bought, on=SESSION + ["item_name"], how="left")
    added["bought"] = added["bought"].notna()
    # Categories come from purchases, so a product nobody bought has none. Its rate
    # is zero by definition, which makes it a gap in the data and not a finding.
    added["category"] = added["item_name"].map(product_categories())
    print(f"product adds: {len(added):,} | no category found: {added['category'].isna().mean():.1%}")
    added = added.dropna(subset=["category"])
    categories = rate_table(added, "category", "bought").sort_values("n", ascending=False)
    categories["enough_data"] = categories["n"] >= MIN_SEGMENT

    # Quality check: of products bought in sessions with a known add, how many do
    # we also see being added under the same name? A low share means the rate above
    # is too low because of names, not shoppers.
    with_adds = bought.merge(added[SESSION].drop_duplicates(), on=SESSION)
    with_adds = with_adds.merge(
        added[SESSION + ["item_name"]].assign(seen_added=True), on=SESSION + ["item_name"], how="left"
    )
    with_adds["category"] = with_adds["item_name"].map(product_categories())
    found = with_adds["seen_added"].notna().groupby(with_adds["category"]).mean()
    categories["bought_items_seen_added"] = categories["category"].map(found)
    categories.to_csv(SUMMARY_DIR / "06_categories.csv", index=False)
    print(categories.round(3).to_string(index=False))
    print("overall:", round(added["bought"].mean(), 3))


if __name__ == "__main__":
    main()
