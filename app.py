"""Step 9: the dashboard. Reads small saved tables, so it never queries BigQuery.

Run it with:  .venv\\Scripts\\python.exe -m streamlit run app.py
"""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from charts import BLUE, ORANGE, horizontal_bars, rates_with_intervals  # noqa: E402
from statsmodels.stats.proportion import proportion_confint  # noqa: E402

DATA = ROOT / "data" / "summary"
STEPS = {
    "did_view": "Looked at products",
    "did_cart": "Added to cart",
    "did_checkout": "Began checkout",
    "did_payment": "Entered payment details",
    "did_purchase": "Purchased",
}
SOURCES = {
    "organic": "Unpaid search", "referral": "Link from another site", "(none)": "Direct",
    "cpc": "Paid search", "affiliate": "Affiliate", "email": "Email", "unknown": "Unknown",
}
MIN_CARTS = 350  # below this, rates are too uncertain. See docs/DECISIONS.md, entry 15.

st.set_page_config(page_title="Store funnel", layout="centered")


@st.cache_data
def load(name: str) -> pd.DataFrame:
    """Read a saved table once and keep it in memory between clicks."""
    return pd.read_csv(DATA / name)


st.title("Where the Google Merchandise Store loses shoppers")
st.caption(
    "Nov 26, 2020 to Jan 31, 2021. Data: Google's GA4 sample ecommerce dataset, "
    "which Google altered for privacy."
)
st.info(
    "**Fix the Shopping Cart page for everyone, not just mobile.** "
    "Half of the sessions that open the cart page never begin checkout, "
    "and mobile does as well as desktop."
)

# --- Funnel, with filters --------------------------------------------------------
st.subheader("The funnel, step by step")
funnel = load("06_funnel_by_device_source.csv")
left, right = st.columns(2)
device = left.selectbox(
    "Device", ["All devices", "desktop", "mobile", "tablet"], format_func=str.capitalize
)
present = [s for s in SOURCES if s in set(funnel["session_medium"])]
source = right.selectbox(
    "How the session arrived", ["All sources", *present], format_func=lambda s: SOURCES.get(s, s)
)
if device != "All devices":
    funnel = funnel[funnel["device"] == device]
if source != "All sources":
    funnel = funnel[funnel["session_medium"] == source]

counts = [int(funnel[step].sum()) for step in STEPS]
table = pd.DataFrame({"Step": list(STEPS.values()), "Sessions": counts})
# Dividing by zero would fail, so an empty selection shows blanks instead.
table["Share of viewers"] = [c / counts[0] if counts[0] else None for c in counts]
table["Share of previous step"] = [None] + [
    now / before if before else None for before, now in zip(counts, counts[1:])
]
hover = [f"{c:,} sessions" for c in counts[:1]] + [
    f"{now:,} sessions<br>{now / before:.1%} of the previous step" if before else f"{now:,} sessions"
    for before, now in zip(counts, counts[1:])
]
st.plotly_chart(horizontal_bars(list(STEPS.values()), counts, hover), config={"displayModeBar": False})
if counts[1] < MIN_CARTS:
    st.warning(f"Only {counts[1]:,} carts in this selection. Under {MIN_CARTS}, the rates are too uncertain to use.")
st.caption(
    "Each step counts only if it came after the one before, in the same session. Counting every "
    "session that bought, in any order, 6.5% of product sessions purchased, not 4.9%. "
    "Source is unknown or unclear for many sessions, so don't draw conclusions from it."
)
with st.expander("Show the numbers"):
    st.dataframe(
        table.style.format(
            {"Sessions": "{:,}", "Share of viewers": "{:.1%}", "Share of previous step": "{:.1%}"}, na_rep=""
        ),
        hide_index=True,
    )

# --- Where carts stop --------------------------------------------------------------
st.subheader("Where carts stop")
path = load("05_cart_to_checkout_path.csv").set_index("device").loc["all"]
parts = {
    "Never opened the cart page": "never_opened_cart_page",
    "Left the cart page before login": "left_without_login_page",
    "Left after the login page": "left_after_login_page",
    "Began checkout": "began_checkout",
}
values = [int(path[column]) for column in parts.values()]
st.plotly_chart(
    horizontal_bars(list(parts), values, [f"{v:,} sessions<br>{v / path['carts']:.1%} of carts" for v in values]),
    config={"displayModeBar": False},
)
st.caption(f"All {int(path['carts']):,} sessions that added to cart, on every device. Filters above don't apply here.")

# --- The primary comparison --------------------------------------------------------
st.subheader("Mobile carts reach checkout as often as desktop carts")
primary = load("05_primary_comparison.csv").iloc[0]
rows = []
for label, n, rate, color in [
    ("Mobile", primary["n_a"], primary["rate_a"], ORANGE),
    ("Desktop", primary["n_b"], primary["rate_b"], BLUE),
]:
    low, high = proportion_confint(round(n * rate), n, method="wilson")
    rows.append({"label": label, "n": int(n), "rate": rate, "low": low, "high": high, "color": color})
st.plotly_chart(rates_with_intervals(pd.DataFrame(rows)), config={"displayModeBar": False})
st.caption(
    f"Share of carts that began checkout, with 95% confidence intervals. The gap is "
    f"{primary['gap'] * 100:.1f} points (95% interval {primary['ci_low'] * 100:.1f} to "
    f"{primary['ci_high'] * 100:.1f}). We decided beforehand that 5 points would matter. "
    "The axis starts at 30%."
)

# --- Findings ----------------------------------------------------------------------
st.subheader("What we'd do next")
st.markdown(
    "- **Change:** rebuild the cart page to show the full cost and delivery date beside one checkout button.\n"
    "- **Possible gain:** 14 to 274 extra orders over 67 days, with 68 in the likely case. These are estimates from assumptions.\n"
    "- **Proof:** a 9-week A/B test that can detect a 10% rise in purchases.\n"
    "- **Limits:** the data shows where shoppers stop, not why. Cart tracking was missing for most of November, so those weeks are left out."
)
