# Step 2: Tracking audit

The findings are in [tracking_audit.md](../tracking_audit.md). This page explains how they were found. Files: `sql/02a` to `02e`, run by [src/step02_tracking_audit.py](../../src/step02_tracking_audit.py).

## What this step does and why it matters

Events are sent by code that developers add to a website. That code can break, fire twice or fire at the wrong moment. If it does, the data looks normal but describes something that never happened. The audit checks for this before anyone makes a decision.

At work, a PM might see "cart adds fell to zero" and start redesigning the cart page. An analyst who audits first says "the tracking broke, the cart is fine".

## The concepts

- **Data quality:** whether data describes what really happened. Ask if anything is missing, repeated, impossible or mislabelled.
- **Duplicate (repeat):** the same real thing recorded twice. Reloading a confirmation page is a common cause.
- **Timestamp:** when an event happened, here in microseconds (millionths of a second).
- **Median:** the middle value when sorted. Unlike an average, one extreme day can't drag it.
- **Clean window:** the dates where tracking works well enough to use.
- **Sensitivity check:** doing the calculation another reasonable way to see if the answer changes.

## The SQL, clause by clause

### `02a_funnel_events_by_day.sql`

One row per day, with one `COUNTIF` per step. Reading down a column shows the day tracking stopped.

### `02b_session_steps.sql`

This squeezes 4.3 million events into one row per session.

```sql
MIN(IF(event_name = 'add_to_cart', event_timestamp, NULL)) AS add_to_cart_at
```

- `IF(condition, a, b)` gives the time if the event is a cart add, otherwise NULL.
- `MIN` takes the earliest and skips NULLs.
- The result is the first cart time, or NULL if there was none.

Before, three rows for one session:

| event_name | time |
|---|---|
| view_item | 10:00 |
| add_to_cart | 10:05 |
| add_to_cart | 10:09 |

After, one row:

| view_item_at | add_to_cart_at | purchase_at |
|---|---|---|
| 10:00 | 10:05 | NULL |

`HAVING` filters after grouping, while `WHERE` filters before. Here it keeps sessions with at least one funnel event, which leaves 77,318 rows.

### `02c_purchases.sql`

One row per purchase event. `(SELECT SUM(item_revenue_in_usd) FROM UNNEST(items))` adds up the products inside the event, so the sum can be compared with the event's own revenue.

### `02d_items_per_event.sql`

`ARRAY_LENGTH(items)` counts the products listed. `CASE WHEN ... THEN ... END` sorts the counts into groups, like a chain of ifs. `APPROX_TOP_COUNT(title, 3)` gives the three most common page titles.

### `02e_view_item_page_types.sql`

It builds a list of real product names, then checks whether each page title is one of them. `LIKE '%| Google Merchandise Store'` matches titles with that ending, where `%` means "anything".

## The Python, piece by piece

- `record(name, value)` adds each finding to one list. The printout and the CSV come from that list, and the documents quote it.
- `sessions.dropna(subset=[...])` keeps rows where both steps happened, since you can't compare the time of something that never happened.
- `(earlier_time < purchase_time).fillna(False)` compares times. A missing time gives "unknown", and `fillna(False)` turns that into "no, it didn't happen earlier". `~` then flips True and False.
- `duplicated(SESSION + ["transaction_id"])` marks the second and later copies and leaves the first.
- `merge(carts, on="user_pseudo_id")` joins two tables on the user, like `JOIN` in SQL. It finds earlier carts by the same person.

## How the main problems were found

1. Step 1 showed `add_to_cart` on 74 days when the other steps had 92.
2. Daily counts showed the zeros were in blocks, not scattered.
3. Purchases carried on during those blocks, so shoppers were almost certainly still using carts.
4. So the tracking had a gap, and those days can't be used for the cart step.

The `view_item` problem came from a number that looked odd. Those events listed about 7 products each on average, when one product view should list one. Looking at the page titles explained it.

## Other ways it could have been done

- **Keep all the dates and mention the gap.** Simple, but the main number would be wrong.
- **Estimate the missing carts.** That invents data.
- **Drop November entirely.** Safe, but it loses Nov 26 to 30, which includes Black Friday and Cyber Monday, for no reason.

## How it was checked

- Checkout, payment and purchase are in the right order in nearly every session, which suggests the time comparison works.
- Order revenue was never more than 4 USD away from the sum of its items, so those columns mean what we think.

## Mistakes beginners usually make here

- Skipping the audit because the query ran without errors.
- Calling every repeated transaction ID a repeat, when a few belong to different users.
- Deleting odd rows without writing down how many and why.
- Claiming to know why tracking broke. The data shows the gap, not the cause.
