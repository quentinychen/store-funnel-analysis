# Hypothesis

Written on Dec 18, 2026, using only the overall funnel. No result by device, source, category or week had been calculated when this was committed to Git.

## Business question

The store can fund one change to its shopping funnel before next holiday season. Which change should it be, and how would we know it worked?

## Which drop to work on

| Drop (closed funnel, Nov 26 to Jan 31) | Sessions lost | Share lost | Can we trust it? |
|---|---|---|---|
| Looked at products to cart | 40,939 | 74% | Weak. `view_item` mixes product pages and lists |
| **Cart to checkout** | **9,380** | **64%** | Fair. Both events are clear, but some carts aren't recorded |
| Checkout to payment | 1,494 | 29% | Good |
| Payment to purchase | 947 | 26% | Good |

**Picked: cart to checkout.** The largest drop is earlier, but many of those sessions are only browsing, and the starting event is unclear. People with a cart have shown they want something. Among the steps after that, this one loses the most.

## Primary hypothesis

Sessions that add to cart on **mobile** go on to begin checkout less often than those on **desktop**.

**Why we expect this:** reviewing a cart and starting a form is harder on a small screen. This is a common assumption in e-commerce, so it's worth testing before money is spent on it.

## Primary comparison

- **Groups:** mobile and desktop. Tablets are left out because there are few.
- **Who counts:** sessions in the clean window that looked at products and then added to cart.
- **Measure:** the share that begin checkout at or after the cart, in the same session.
- **Test:** two-sided two-proportion z-test at the 5% level, with a 95% confidence interval for the gap.

## Smallest gap that matters

**5 percentage points.** With about 35.6% of carts reaching checkout overall, that is roughly a one in seven change. A smaller gap would be hard to notice in orders and wouldn't justify using the store's one change on mobile. This is a judgement call, made before seeing the result.

## Checks planned in advance

1. Repeat the comparison counting each user once.
2. Repeat it with the open funnel, in any order.
3. Compare the share of purchase sessions with no cart event on mobile and desktop. If tracking differs by device, the comparison is unfair.
4. See whether the gap holds by week, traffic source and product category.

## What each result would mean

| Result | Decision |
|---|---|
| Mobile is lower by 5 points or more | Recommend a mobile cart change |
| The gap is real but under 5 points | Device isn't the main problem. Recommend a cart change for all devices |
| No clear gap, and the interval rules out 5 points | The same, and say plainly that the hypothesis was wrong |
| The interval is too wide to tell | Say we can't tell, and don't choose based on device |
