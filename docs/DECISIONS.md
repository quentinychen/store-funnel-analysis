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

## Still to decide

Primary hypothesis and smallest gap that matters (step 4), minimum segment size and statistical test (step 5).
