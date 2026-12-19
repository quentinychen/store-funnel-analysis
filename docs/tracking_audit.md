# Tracking audit

**Can the funnel data be trusted? Yes for checkout, payment and purchase, and only partly for product views and carts.** Cart data is usable from Nov 26, 2020, so the main funnel uses Nov 26 to Jan 31.

Every number comes from [src/step02_tracking_audit.py](../src/step02_tracking_audit.py) and is saved in [02_audit_summary.csv](../data/summary/02_audit_summary.csv). "Clean window" means sessions that started on Nov 26 or later.

## What we found

| # | Problem | Size | Effect | How we handle it |
|---|---|---|---|---|
| 1 | Cart tracking missing in November | Zero `add_to_cart` events on 18 of the first 25 days | Makes the cart step look worse than it is | Use the clean window |
| 2 | `view_item` also fires on lists of products | Only 37% of `view_item` events (144,192 of 386,068) look like a single product page | "Viewed a product" often means "saw a page of products" | Say so, and report a product-page version |
| 3 | `add_shipping_info` fires with `begin_checkout` | Within 1 second in 99.7% of clean window sessions with both | It isn't a separate shopper action | Leave it out of the funnel |
| 4 | Purchases with no cart event | 873 of 3,625 purchase sessions (24%) in the clean window | The closed funnel undercounts purchases | Report open and closed funnels together |
| 5 | Repeated purchase events | 320 events repeat the same session and transaction ID | Adds 21,518 USD to revenue | Remove repeats from revenue. The funnel counts sessions, so it isn't affected |
| 6 | No transaction ID | 906 of 5,692 purchase events (16%), including every one from Nov 1 to 10 | Repeats are harder to spot | Treat same session and same amount as a repeat |
| 7 | Purchases with zero revenue and no items | 450 events, 232 of them on Jan 26 to 31 | Drags down average order value | Keep in the funnel, leave out of order value |

## The details

### 1. Cart tracking

Before Nov 26 the median day has 0 cart events. From Nov 26 it has 656, and no day falls below 229. Shoppers were still buying in early November, so the missing events point to a tracking gap and not a change in behaviour. Tracking came on for a few days from Nov 16 to 20, stopped, and came back on Nov 25. Nov 25 itself looks partial, which is why the window starts the next day.

### 2. What `view_item` means

- **Empty item list:** 144,192 events. In 92% the page title is a product name, so these look like single product pages.
- **With items:** 241,876 events, mostly listing 12 products. In 97% the page is a category, home or search page.

`add_to_cart` has a similar problem: 91% of its events list exactly 12 products. The event can't simply be read as "these products were added".

### 3. Shipping

11,106 sessions have `begin_checkout` and 11,105 have `add_shipping_info`. The second seems to fire automatically with the first. A funnel with both would show a step with no drop-off, which looks like a great result and means nothing.

### 4. Purchases without earlier steps

| Earlier step missing, clean window | Purchase sessions | Share of 3,625 |
|---|---|---|
| view_item | 143 | 3.9% |
| add_to_cart | 902 | 24.9% |
| begin_checkout | 1 | 0.0% |
| add_payment_info | 1 | 0.0% |

Of the 902, 873 have no cart event at all, and 29 have one only after the purchase. For 234 of the 873, the same user added to a cart in an earlier session, so those may be saved carts. The other 639 are unexplained.

### 5. Order of steps

In the clean window, 10.5% of sessions with both steps have their first checkout before their first cart event. Payment and purchase are almost always in order. In 15% of sessions with a view and a cart, both have the same timestamp, so the closed funnel accepts "at the same time or later".

### 6. Revenue

| | USD |
|---|---|
| As recorded | 362,165 |
| After removing repeats | 339,343 |

Repeats are 6.3% of recorded revenue. Where items are listed, revenue matches the sum of the items exactly in 81% of purchases and within 1 USD in 98%. The largest gap is 4 USD, which looks like rounding.

Fifteen transaction IDs are shared by different users, so an ID alone isn't enough to call something a repeat.

## How much this changes the funnel

| | All 92 days | Clean window |
|---|---|---|
| Closed funnel, view to cart | 19.7% | 26.2% |
| Closed funnel, view to purchase | 3.7% | 4.9% |

Without the audit, the funnel would have blamed shoppers for a tracking gap.

## What we'd ask the engineers to fix

1. Why was `add_to_cart` missing from Nov 2 to 15 and Nov 21 to 24? Add an alert for any funnel event that drops to zero for a day.
2. Use `view_item_list` for pages of products, and keep `view_item` for single product pages.
3. Send only the added product in `add_to_cart`.
4. Fire `add_shipping_info` when shipping details are submitted.
5. Find the purchase path that skips `add_to_cart`.
6. Send `purchase` once per order, always with a transaction ID, revenue and items. Check what changed around Jan 26.

## What we can't know

This is a public sample that Google altered for privacy. Some of these problems may come from that and not from the real store's tracking.
