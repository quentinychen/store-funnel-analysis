# Decisions

Every real choice in the project: the options, the pick, the reason, and what would change it.

## 1. Python version

- **Options:** 3.12 (in the plan), 3.13 or 3.15 (both already installed).
- **Picked:** 3.13.
- **Why:** it was already there, and every package installed on it without conflicts. The newest version is riskier, because some packages take time to support it.
- **What would change it:** the dashboard host not supporting 3.13.

## 2. Exact package versions

- **Options:** list package names only, or pin exact versions.
- **Picked:** exact versions.
- **Why:** a future update can't quietly change results or break the dashboard.
- **What would change it:** a security fix or a needed feature. Then update on purpose and test again.

## 3. One function runs every query

- **Options:** call BigQuery separately in each script, or share one function.
- **Picked:** the shared function `run_sql()` in `src/bq.py`.
- **Why:** the dry run, size limit, saved results and log can't be forgotten.
- **What would change it:** nothing likely at this size.

## 4. A 5 GB limit per query

- **Options:** no limit, or a fixed limit.
- **Picked:** 5 GB, which a script can raise on purpose.
- **Why:** the free allowance is 1 TiB a month, so one mistake uses less than 1% of it. The number is a judgement call.
- **What would change it:** a necessary query that is larger.

## 5. Email on commits

- **Options:** a personal email, or GitHub's private "noreply" address.
- **Picked:** the noreply address, set for this project only.
- **Why:** commits become public when the project is published, and this still links them to the GitHub account.
- **What would change it:** Quentin preferring a public email.

## 6. Source field for sessions

- **Options:** `traffic_source` (first touch), or `source` and `medium` from the session's own events.
- **Picked:** the first known session medium, with unknown as its own group. First-touch medium is the cross-check.
- **Why:** the question is about visits, and first touch describes the user's first ever visit.
- **Weakness:** unknown for 35.1% of sessions, against 20.7% for first touch. Source names are worse (42.3%), so the split uses medium.
- **What would change it:** the two fields giving opposite answers. Then the source split isn't reliable enough to use.

## 7. Dates for the main funnel

- **Options:** all 92 days, Nov 25 onward, Nov 26 onward, or December onward.
- **Picked:** sessions starting Nov 26, 2020 to Jan 31, 2021.
- **Why:** cart tracking was missing or thin before that. Nov 25 looks only partly tracked.
- **What would change it:** an analysis that doesn't use the cart step. Checkout, payment and purchase are usable for all 92 days.

## 8. Shipping step

- **Options:** keep `add_shipping_info`, or leave it out.
- **Picked:** leave it out.
- **Why:** it fires within a second of `begin_checkout` in 99.7% of clean window sessions with both, so it isn't a separate action.
- **What would change it:** proof that it records a real action.

## 9. Open or closed funnel

- **Options:** open, closed, or closed without the cart step.
- **Picked:** closed for comparing steps, with the open rate always beside it.
- **Why:** in a closed funnel each rate follows the same sessions. The open one shows the 887 purchase sessions that the closed one leaves out.
- **What would change it:** finding that the missing cart events aren't random, for example mostly on one device. Step 5 must check this.

## 10. What counts as looking at a product

- **Options:** any `view_item`, or only those from a single product page.
- **Picked:** any `view_item`, described as "looked at products". The product-page version is reported as a check.
- **Why:** most cart sessions have no product page recorded first, so the strict version would lose about two thirds of them.
- **What would change it:** choosing view-to-cart as the main hypothesis. That needs a tighter definition first.

## 11. Repeated and incomplete purchases

- **Options:** trust the recorded events, or clean them.
- **Picked:** for revenue, count one purchase per session and transaction ID. With no ID, count one per session and amount. Leave zero-revenue purchases out of order value, but keep them in the funnel.
- **Why:** repeats are 6.3% of recorded revenue. The zero-revenue purchases have no items either, so their value is missing, not zero.
- **What would change it:** learning that zero-revenue purchases were tests or failed orders.

## 12. Which drop to work on

- **Options:** looked at products to cart (74% lost), or cart to checkout (64% lost).
- **Picked:** cart to checkout.
- **Why:** shoppers with a cart have shown interest, and the event is clearer.
- **What would change it:** product views being recorded properly.

## 13. Primary hypothesis

- **Options:** compare devices, sources or seasons.
- **Picked:** mobile against desktop at cart to checkout, written down first.
- **Why:** device is never unknown in this data, and a team can act on it.
- **Result:** the hypothesis was wrong.

## 14. Smallest gap that matters

- **Options:** any significant gap, or a size set by the business question.
- **Picked:** 5 percentage points.
- **Why:** it's about a one in seven change in the rate. Less wouldn't justify using the one change on mobile.
- **What would change it:** a cheaper fix, which would be worth it for a smaller gap.

## 15. Minimum segment size

- **Picked:** 350 sessions per group.
- **Why:** at that size, a rate near 36% is uncertain by about 5 points, which matches entry 14.
- **What would change it:** a different smallest gap.

## 16. Statistical methods

- **Picked:** two-proportion z-test, Wilson intervals for one rate, Newcombe intervals for a gap, and Holm's correction for exploratory tests.
- **Why:** they're standard for rates and simple to explain. No segment showed a gap, so a regression would add nothing.
- **What would change it:** a gap that appeared only in some segments.

## 17. The recommendation

- **Options:** a mobile fix, guest checkout, more cart visits, apparel size guides, or a rebuilt cart page.
- **Picked:** a rebuilt cart page for all devices.
- **Why:** half the sessions that open it don't begin checkout, and most of those leave before the login page.
- **What would change it:** finding that the page already shows full costs and delivery dates clearly.

## 18. Primary metric for the test

- **Options:** checkout starts, or purchases.
- **Picked:** purchases, with checkout starts as the secondary metric.
- **Why:** a page could push more people into checkout without selling more.
- **Cost:** a longer test, 9 weeks against 3.

## 19. Where the dashboard gets its data

- **Options:** query BigQuery live, or read saved tables.
- **Picked:** saved tables in `data/summary/`.
- **Why:** it's fast and free, and no key has to be stored on a public website.
- **What would change it:** data that updates every day.
