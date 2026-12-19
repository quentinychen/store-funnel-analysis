# Step 3: The funnel

Files: `sql/03a` to `03e`, run by [src/step03_funnel.py](../../src/step03_funnel.py). All versions are saved in [03_funnel_steps.csv](../../data/summary/03_funnel_steps.csv).

## The answer

Of 55,498 sessions that looked at products from Nov 26 to Jan 31, 4.9% went through every step in order and bought.

| Step | Sessions | Share of viewers | Share of previous step | Lost at this step |
|---|---|---|---|---|
| Looked at products | 55,498 | 100% | | |
| Added to cart | 14,559 | 26.2% | 26.2% | 40,939 |
| Began checkout | 5,179 | 9.3% | 35.6% | 9,380 |
| Entered payment details | 3,685 | 6.6% | 71.2% | 1,494 |
| Purchased | 2,738 | 4.9% | 74.3% | 947 |

The biggest drop is from looking to adding to cart. The second is from cart to checkout, where nearly two in three sessions leave.

For context, 20.5% of the 271,105 sessions in this window looked at products at all.

## What this step does and why it matters

A funnel shows where people leave on the way to buying. A team can't fix everything, so it shows where to look first. It doesn't say why people leave. That takes research or an experiment.

## The concepts

- **Conversion rate:** the share of people who reach a step.
- **Share of viewers:** compares every step with the start. It answers "how far do people get?"
- **Step-to-step rate:** compares a step with the one before. It answers "which step loses the most?"
- **Open funnel:** a session counts at a step if it did that step at any point, in any order.
- **Closed funnel:** a session counts only if it did every earlier step first, in order.

Example: a shopper's saved cart takes them straight to checkout. The open funnel counts their checkout and purchase. The closed funnel stops counting them at the cart step.

## The SQL, clause by clause

### `03a_open_funnel.sql`

`COUNTIF(event_name = 'view_item') > 0 AS viewed` gives true or false for each session. The final `SELECT` counts the trues. The small `windows` table holds two start dates, and joining on `session_date >= start_date` gives both date ranges from one query.

### `03b_closed_funnel.sql`

The core query of the project. It walks through the funnel one step at a time.

```sql
viewed AS (
  SELECT user_pseudo_id, ga_session_id, MIN(event_timestamp) AS view_at
  FROM events
  WHERE event_name = 'view_item'
  GROUP BY user_pseudo_id, ga_session_id
)
```

Everyone starts here: each session and the first time it saw products.

```sql
carted AS (
  SELECT s.user_pseudo_id, s.ga_session_id, view_at, MIN(e.event_timestamp) AS cart_at
  FROM viewed AS s
  LEFT JOIN events AS e
    ON  e.user_pseudo_id  = s.user_pseudo_id
    AND e.ga_session_id   = s.ga_session_id
    AND e.event_name      = 'add_to_cart'
    AND e.event_timestamp >= s.view_at
  GROUP BY ALL
)
```

- `FROM viewed AS s LEFT JOIN events AS e` matches each session to its events. `LEFT` keeps the session even when nothing matches.
- The first two `ON` lines keep events from the same session.
- `e.event_name = 'add_to_cart'` keeps only cart events.
- `e.event_timestamp >= s.view_at` is what makes the funnel closed: the cart must come at or after the view.
- `MIN(...)` takes the first such cart. With no match it is NULL.
- `GROUP BY ALL` groups by every column that isn't being calculated.

The other steps repeat this pattern. Comparing anything with NULL is never true, so a session with no cart gets no checkout either.

In the last part, `COUNT(cart_at)` counts only rows where `cart_at` isn't NULL. That is the number of sessions that reached the step.

**Why the filter is in `ON` and not `WHERE`:** in `WHERE`, sessions with no cart would be deleted, and the number of viewers would shrink. This is a very common mistake in funnel SQL.

### `03c`, `03d` and `03e`

- `03c` is the closed funnel without the cart step.
- `03d` downloads the funnel events for the check in pandas.
- `03e` starts the closed funnel from a single product page.

## The Python, piece by piece

- `to_long()` uses `melt` to turn columns into rows, because charts and rates are easier with one row per step.
- `transform("first")` gives every row its window's first value, the viewers. Dividing by it gives the share of viewers.
- `shift(1)` moves values down one row, so each step sits beside the one before it.
- `closed_funnel_in_pandas()` rebuilds the funnel without the SQL logic. For each step it keeps events at or after the previous step, and takes the first one per session.
- `assert counts == from_sql` stops the script if the two disagree.

## Which version, and why

Sessions at each step in the clean window:

| Version | View | Cart | Checkout | Payment | Purchase | View to purchase |
|---|---|---|---|---|---|---|
| **Closed (main story)** | 55,498 | 14,559 | 5,179 | 3,685 | 2,738 | 4.9% |
| Open | 55,498 | 14,576 | 7,432 | 4,951 | 3,625 | 6.5% |
| Closed, no cart step | 55,498 | | 7,182 | 4,759 | 3,490 | 6.3% |
| Closed, from a product page | 32,059 | 4,631 | 1,930 | 1,607 | 1,277 | 4.0% |

**The closed funnel is the main story** because it follows one path in order, so each rate means "of those who did this, how many went on to do that".

**Its weakness is real.** It leaves out 887 of the 3,625 sessions that bought, mostly because they have no cart event. So use the open funnel for the store's overall conversion rate (6.5%), and the closed funnel for comparing steps.

**What holds in every version with a cart step:** the biggest loss is between viewing and adding to cart. Cart to checkout is less certain: 36% continue in the closed funnel and 51% in the open one.

## What to be careful about

- "Looked at products" includes category pages, because that is how the store records it. From a single product page, 14.4% add to cart, not 26.2%.
- Most sessions with a cart event have no product page recorded before it. Part of the view-to-cart drop may be about how events are recorded, so step 4 must weigh this before choosing a hypothesis.
- These are patterns. They don't show why shoppers leave.

## How it was checked

- The closed funnels were calculated twice, once in SQL and once in pandas. All 6 comparisons match exactly.
- Each step is smaller than the one before it.
- The closed funnel is never larger than the open one.

## Other ways it could have been done

- **Window functions** such as `LAG`, which look at the previous row. They suit "what happened right before?", but shoppers do many things between steps.
- **Counting users, not sessions.** That credits a purchase made days later. Step 5 uses it as a check.
- **GA4's own funnel report.** It's quick, but you can't see or check the logic.

## Mistakes beginners usually make here

- Counting events, so one shopper adding five items counts five times.
- Putting the step filter in `WHERE`.
- Mixing up "share of viewers" and "share of the previous step".
- Reporting one funnel without saying whether it is open or closed.
