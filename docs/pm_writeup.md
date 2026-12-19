# PM write-up: fixing the cart page

**Problem.** The store can fund one change to its funnel before next holiday season. Of the sessions that add to cart, 64% never begin checkout.

**Metric.** The share of product sessions that purchase: 6.5% counting every buyer, or 4.9% counting only sessions that did each step in order. Guardrails are average order value (68.96 USD) and cart abandonment.

**What we found** (Nov 26, 2020 to Jan 31, 2021)

1. The expected problem wasn't there. Mobile and desktop carts reach checkout at almost the same rate, 36.0% and 35.3%.
2. The loss is at the Shopping Cart page. Of 10,282 cart sessions that opened it, 50.4% began checkout.
3. Most who leave do so before the login page: 3,725 sessions, against 1,378 after it.

**Recommendation.** Rebuild the cart page for all devices, with the full cost, a delivery date and one clear checkout button. Our data shows where people stop. The reason is an assumption based on outside research, and the test checks it.

**Expected size.** Between 14 and 274 extra orders over 67 days of similar traffic, with 68 in the likely case (about 4,720 USD). This assumes 2% to 10% more checkouts, and that the extra ones buy 25% to 100% as often as today's. The maths is in [step 7](explained/07_recommendation.md).

**A/B test**

| | |
|---|---|
| Hypothesis | Clear costs and delivery on the cart page make more users buy |
| Who is randomized | Users who open the cart page, 50/50 |
| Primary metric | Share of them who purchase (29.0% today) |
| Guardrails | Average order value, page load time, errors |
| Smallest lift to detect | 10% relative (29.0% to 32.0%) |
| Sample and duration | 3,942 users per group, about 9 weeks |
| Decision rule | Launch if the 95% interval is above zero and guardrails hold |

**What this means for a store this size.** It can only detect big improvements. The likely gain is smaller than the test can find, so the team should test a bold change and be ready for an unclear result.

**Main risks.** The sample was altered for privacy, a quarter of purchase sessions have no cart event, and we don't know what the cart page showed at the time.
