# Step 5: The deep dive

Files: `sql/05a` to `05e`, [src/rates.py](../../src/rates.py) and [src/step05_deep_dive.py](../../src/step05_deep_dive.py). The test was planned in [hypothesis.md](../hypothesis.md).

## The answer

**The hypothesis was wrong.** Mobile carts reach checkout as often as desktop carts.

| Cart to checkout | Mobile | Desktop | Gap (mobile minus desktop) | 95% interval | p-value |
|---|---|---|---|---|---|
| **Primary, by session** | 36.0% of 5,816 | 35.3% of 8,433 | +0.7 points | -0.9 to +2.3 | 0.37 |
| By user | 38.4% of 4,680 | 38.2% of 6,841 | +0.3 points | -1.5 to +2.1 | 0.75 |
| Open funnel | 39.2% of 5,820 | 38.6% of 8,446 | +0.5 points | -1.1 to +2.2 | 0.52 |

This isn't a "we couldn't tell" result. The smallest gap that matters was 5 points, and the interval rules that out in both directions. So a mobile-only fix isn't the right use of the store's one change.

**The useful finding is where carts stop, on every device:**

| Of 14,559 cart sessions | Sessions | Share |
|---|---|---|
| Never opened the Shopping Cart page | 4,277 | 29% |
| Opened it, left without seeing the login page | 3,725 | 26% |
| Opened it, saw the login page, left | 1,378 | 9% |
| Began checkout | 5,179 | 36% |

Of the 10,282 sessions that opened the cart page, only half (50.4%) began checkout: 50.6% on mobile and 50.1% on desktop.

## What this step does and why it matters

Testing the idea took one line of statistics. The value came from what followed: checking that the answer holds, then following the shoppers to find where they stop. A PM needs a place to act, and "the cart page" is a place.

## The concepts

### Confidence interval

We measured 36.0% from 5,816 sessions. Other weeks would give slightly different numbers. A 95% confidence interval is a range built by a method that contains the true value 95% of the time. More data makes it narrower.

We use the **Wilson** interval for one rate. The textbook version can go below 0% for small groups, and Wilson can't. For the gap between two rates we use **Newcombe's** method, which combines two Wilson intervals.

### p-value

If mobile and desktop were truly the same, how often would chance alone give a gap at least this big? Here, 37% of the time. So the gap is the kind chance produces easily.

A p-value doesn't say how big or important a gap is, or the chance that the hypothesis is true.

### Two-proportion z-test

It divides the gap by its typical random wobble, called the **standard error**. A result beyond about 2 in either direction is unusual. Ours is about 0.9.

### "No gap found" and "no gap that matters"

A small study can miss a real gap. That's why the interval matters more than the p-value here: its whole range is inside plus or minus 5 points.

### Independence

The test assumes sessions don't affect each other, but one person can have several. Counting each user once checks whether that changes the answer. It doesn't.

## The SQL, clause by clause

### `05a_session_funnel.sql`

The closed funnel from step 3, kept as one row per session with device and source attached. `i.*` means "every column from `session_info`". Saving rows and not totals means every split afterwards is done in pandas with no new query.

### `05b_cart_items.sql`

Cart events list 12 products, but only some have a quantity. `item.quantity IS NOT NULL AS has_quantity` marks them. A typical session has just one such product, which suggests quantity marks what was really added.

### `05c_purchase_items.sql`

One row per session and product bought.

### `05d_pages_after_cart.sql`

Counts which pages cart sessions saw after adding to cart. `COUNT(DISTINCT IF(checkout_at IS NULL, session, NULL))` counts sessions only when the condition holds. This is the query that pointed to the Shopping Cart and Log In pages.

### `05e_cart_to_checkout_path.sql`

For each cart session, the first time it reached the cart page, the login page and checkout. It's the `MIN(IF(...))` pattern from step 2.

## The Python, piece by piece

- `load_clean_sessions()` loads the table once, keeps the clean window and adds true/false columns such as `did_cart`.
- `rate_table()` groups, counts and adds Wilson intervals.
- `compare()` takes two true/false columns and returns the gap, interval and p-value. Every comparison in the project goes through it, so they're all calculated the same way.
- `groupby("user_pseudo_id").agg(did_checkout=("did_checkout", "max"))` gives one row per user. The `max` of true/false values is True if any is True.
- The two `assert` lines check that the parts add up to the whole, so no session is lost or counted twice.

## Does it hold everywhere?

The gap was checked inside every week, source and category with at least 350 carts on each device: 16 segments. **None** has an interval that excludes zero, and **none** has a gap of 5 points or more. Results are in [05_gap_by_segment.csv](../../data/summary/05_gap_by_segment.csv).

The rate does move over time, on both devices together. It was 37% to 39% from Nov 26 to Dec 13, fell to 24% in the week of Jan 4, and was back to 41% in the week of Jan 18. Something changed for everyone, and this data doesn't say what.

## What to be careful about

- **The devices are almost too similar.** Every step is within about 2 points. Google altered this sample for privacy, and that could have blurred a real difference. The finding applies to this dataset, and the store should confirm it with its own data.
- **Missing cart events don't explain it.** 23.7% of mobile and 24.3% of desktop purchase sessions have no cart event, which is about the same.
- **Leaving the cart page isn't always a problem.** Some people are saving or comparing.
- **We see where people stop, not why.**

## How it was checked

- The session table gives exactly the same totals as the step 3 funnels, open and closed.
- The path query finds the same 14,559 carts and 5,179 checkouts.
- Every checkout passed through the Shopping Cart page first, which fits how a store works.

## Other ways it could have been done

- **Logistic regression** could adjust for week, source and category at once. With no gap in any segment, it would add complexity and no new answer.
- **A chi-squared test** gives the same p-value as a two-sided z-test for two groups.

## Mistakes beginners usually make here

- Hiding a result because it isn't exciting.
- Writing "there is no difference". The honest version is "any difference is smaller than 2.3 points".
- Testing more splits until something is significant.
- Reading "left the cart page" as "was annoyed by the cart page".
