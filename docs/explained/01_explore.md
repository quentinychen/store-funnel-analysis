# Step 1: Explore the data

Files: `sql/01a` to `01f`, run by [src/step01_explore.py](../../src/step01_explore.py).

## What this step does and why it matters

Before calculating anything, you learn what the data is: what one row means, which dates it covers, how to identify a visit, and which columns are usable. Analysts call this **profiling**. Many wrong analyses come from a wrong assumption made here, such as thinking one row is one visit.

## The concepts

### One row is one event

An event is one recorded action. If you open the store, view a hat and add it to your cart, that makes several rows.

| event_date | event_name | user_pseudo_id |
|---|---|---|
| 20201201 | session_start | 123.456 |
| 20201201 | view_item | 123.456 |
| 20201201 | add_to_cart | 123.456 |

`user_pseudo_id` is a random ID stored in a browser. It isn't a person: the same shopper on a phone and a laptop counts as two.

### Nested columns and `UNNEST`

In a spreadsheet, a cell holds one value. In this data, a cell can hold a whole list. Two columns matter:

- `event_params`: a list of extra details, each a **key** and a **value**, such as `ga_session_id = 5678`
- `items`: the list of products in the event

`UNNEST` unpacks a list into rows, so that SQL can search it.

### The session key

A **session** is one visit. GA4 gives each a number, `ga_session_id`, but different people can have the same number. So a session is the pair `user_pseudo_id` + `ga_session_id`. It's like a street number: "12" means nothing without the street name.

### First-touch source and session source

- `traffic_source` says how the user **first ever** found the store.
- `source` and `medium` inside `event_params` describe how they arrived **around this event**.

Someone who found the store through Google in October and typed the address in December has a first touch of Google, but a direct December visit.

## The SQL, clause by clause

### Pulling a value out of `event_params` (used everywhere)

```sql
(SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS ga_session_id
```

- `UNNEST(event_params)` turns this row's list into a small table.
- `WHERE key = 'ga_session_id'` keeps the one detail we want.
- `value.int_value` reads it as a whole number. Text details use `value.string_value`.
- The brackets make it a **subquery**: a small query whose answer becomes one column.

### `01a_event_counts.sql`

- `GROUP BY event_name` makes one pile of rows per event name.
- `COUNT(*)` is the number of rows in each pile.
- `COUNT(DISTINCT user_pseudo_id)` counts each user once.
- `COUNT(DISTINCT event_date)` is the number of days the event appears on. This column revealed the biggest problem in the data.
- `WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'` keeps the 92 daily tables.

### `01b_daily_counts.sql`

- `PARSE_DATE('%Y%m%d', event_date)` turns the text `20201101` into a real date.
- `COUNTIF(condition)` counts only the rows where the condition is true.

### `01c_session_key.sql`

This uses **CTEs** (`WITH name AS (...)`), which are named steps. `events` feeds `sessions`, and `sessions` feeds the final answer.

- `GROUP BY user_pseudo_id, ga_session_id` makes one row per session across all days.
- `COUNT(DISTINCT event_date) AS days_touched` is 2 for a session that crossed midnight.
- `SUM(days_touched)` gives the number you'd get by wrongly adding up daily session counts.
- `/ 1e6 / 3600` turns microseconds into seconds, then hours.

### `01d_source_by_event.sql`

For each event name, it counts how many rows have a `source` and a `medium`.

### `01e_session_attributes.sql`

`ARRAY_AGG(device IGNORE NULLS ORDER BY event_timestamp LIMIT 1)[SAFE_OFFSET(0)]` means: list this session's device values in time order, skip blanks, keep one, and take it out of the list. `SAFE_OFFSET(0)` is the first position, and gives NULL if the list is empty. The result is the first known value in the session.

### `01f_item_categories.sql`

`FROM events, UNNEST(items) AS item` joins each event to its own products. One event with three products becomes three rows, so `COUNT(*)` counts products listed, not events.

## The Python

`is_unknown()` returns True for NULL, blank, `<Other>`, `(not set)` and `(data deleted)`. These are spellings of "we don't know". `groupby(column, dropna=False)` keeps missing values as their own group. pandas drops them by default, which would hide the problem.

## What happens behind the scenes

BigQuery reads only the named columns from the 92 tables. `event_params` is large because it holds every detail of every event, so queries that use it read 1 GB or more, while `01a` reads 0.19 GB. To group by session, BigQuery sends all rows of a session to the same machine, called a **shuffle**, and each machine then works on its own sessions.

## Results

| Measure | Value |
|---|---|
| Events | 4,295,584 |
| Dates | Nov 1, 2020 to Jan 31, 2021, all 92 days present |
| Users | 270,154 |
| Sessions (correct key) | 360,129 |
| Session count using `ga_session_id` alone | 349,545 (10,584 too few) |
| Session count adding up each day | 360,974 (845 too many) |
| Sessions crossing midnight | 845 (0.2%) |

Funnel events:

| Event | Events | Users | Days seen |
|---|---|---|---|
| view_item | 386,068 | 61,252 | 92 |
| add_to_cart | 58,543 | 12,545 | **74** |
| begin_checkout | 38,757 | 9,715 | 92 |
| add_shipping_info | 19,722 | 9,714 | 92 |
| add_payment_info | 13,899 | 5,751 | 92 |
| purchase | 5,692 | 4,419 | 92 |

Two things look wrong. `add_to_cart` is missing on 18 days, and checkout and shipping have almost exactly the same number of users. Step 2 follows both up.

Share of sessions where the value is unknown:

| Column | Unknown |
|---|---|
| Device | 0.0% |
| Country | 0.8% |
| First-touch medium | 20.7% |
| First-touch source | 33.2% |
| Session medium | 35.1% |
| Session source | 42.3% |

What this means for later steps:

- **Device** is the cleanest split: 208,942 desktop, 143,185 mobile and 8,002 tablet sessions.
- **Session source** exists but is patchy. `session_start` never carries it. In 14.9% of sessions the source is the store's own shop address, which says nothing about where the shopper came from.
- **Product category** is rarely blank, but the names change along the funnel. Views and carts use paths like `Home/Apparel/Hats/`, and checkout and purchase use plain names like `Apparel`. They can't be compared directly, so step 6 must match products by name.

## Other ways it could have been done

- Use the BigQuery website's Preview tab. It's good for a first look, but leaves no record.
- Build sessions from gaps of 30 minutes between events. That's what you do when there's no session number. Here there is one.

## How it was checked

- The daily event counts cover all 92 days with no gaps, and the quietest days (Dec 25, Jan 1, Dec 26) make sense.
- Every event has both a user ID and a session number, so no event is lost when building sessions.

## Mistakes beginners usually make here

- Counting rows and calling them visits.
- Using `ga_session_id` alone.
- Calling `traffic_source` the source of the visit.
- Ignoring NULLs, then reporting shares that quietly leave out a third of the data.
