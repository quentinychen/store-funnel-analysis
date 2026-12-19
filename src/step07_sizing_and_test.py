"""Steps 7 and 8: size the recommended change, then plan the A/B test."""

import pandas as pd
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

from bq import SUMMARY_DIR, run_sql
from rates import CLEAN_START, SESSION, load_clean_sessions

# ASSUMPTIONS, not measurements. How much the change lifts the share of cart-page
# sessions that begin checkout, and how well those EXTRA checkouts buy compared
# with today's. People who needed a nudge are likely to buy less often.
SCENARIOS = {
    "low": {"lift": 0.02, "quality": 0.25},
    "likely": {"lift": 0.05, "quality": 0.50},
    "high": {"lift": 0.10, "quality": 1.00},
}
ALPHA, POWER = 0.05, 0.80


def average_order_value() -> tuple[float, int]:
    """Mean revenue per order in the clean window, without repeats or blanks."""
    orders = run_sql("02c_purchases.sql")
    orders["day"] = pd.to_datetime(orders["day"])
    has_id = orders["transaction_id"].notna() & orders["transaction_id"].ne("(not set)")
    orders = orders[has_id & (orders["day"] >= CLEAN_START) & (orders["revenue_usd"] > 0)]
    orders = orders.drop_duplicates(SESSION + ["transaction_id"])
    return orders["revenue_usd"].mean(), len(orders)


def users_needed(baseline: float, relative_lift: float) -> int:
    """Users per group to detect a relative lift, two-sided."""
    effect = proportion_effectsize(baseline * (1 + relative_lift), baseline)
    return int(NormalIndPower().solve_power(effect, alpha=ALPHA, power=POWER)) + 1


def main() -> None:
    sessions = load_clean_sessions()
    days = (sessions["session_date"].max() - CLEAN_START).days + 1
    path = run_sql("05e_cart_to_checkout_path.sql").merge(sessions, on=SESSION, suffixes=("", "_funnel"))
    path = path[path["cart_page_at"].notna()]

    checkouts = int(path["did_checkout"].sum())
    purchases = int(path["did_purchase"].sum())
    buy_rate = purchases / checkouts
    order_value, order_count = average_order_value()
    total_buyers = int(sessions["any_purchase"].sum())
    print(f"days {days} | cart page sessions {len(path):,} | checkouts {checkouts:,} "
          f"({checkouts / len(path):.1%}) | purchases {purchases:,} ({buy_rate:.1%} of checkouts)")
    print(f"average order {order_value:.2f} USD from {order_count:,} orders | all purchase sessions {total_buyers:,}\n")

    sizes = []
    for name, s in SCENARIOS.items():
        extra_checkouts = checkouts * s["lift"]
        extra_orders = extra_checkouts * buy_rate * s["quality"]
        sizes.append({
            "scenario": name, "assumed_lift": s["lift"], "assumed_quality": s["quality"],
            "extra_checkouts": extra_checkouts, "extra_orders": extra_orders,
            "extra_revenue_usd": extra_orders * order_value,
            "orders_vs_today": extra_orders / total_buyers,
        })
    sizes = pd.DataFrame(sizes)
    sizes.to_csv(SUMMARY_DIR / "07_sizing.csv", index=False)
    print(sizes.round(3).to_string(index=False), "\n")

    # The test assigns USERS, so the baselines are per user who opened the cart page.
    users = path.groupby("user_pseudo_id")[["did_checkout", "did_purchase"]].max()
    per_week = len(users) / (days / 7)
    print(f"users who opened the cart page: {len(users):,}, about {per_week:,.0f} a week")
    plan = []
    for metric in ["did_checkout", "did_purchase"]:
        baseline = users[metric].mean()
        print(f"baseline {metric} per user: {baseline:.1%}")
        for lift in [0.02, 0.05, 0.10, 0.15, 0.20]:
            n = users_needed(baseline, lift)
            plan.append({
                "metric": metric, "baseline": baseline, "relative_lift": lift,
                "points": baseline * lift, "users_per_group": n, "weeks": 2 * n / per_week,
            })
    plan = pd.DataFrame(plan)
    plan.to_csv(SUMMARY_DIR / "08_test_plan.csv", index=False)
    print(plan.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
