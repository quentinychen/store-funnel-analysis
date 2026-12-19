# Decision memo: which funnel change to fund

**To:** the merchandising team
**Data:** Google Merchandise Store sample, Nov 26, 2020 to Jan 31, 2021

## Recommendation

Test a rebuilt Shopping Cart page, for all devices, that shows the full cost with shipping and a delivery date beside one clear checkout button. Don't fund a mobile-only fix.

## Why

- **Half the sessions that open the cart page never begin checkout.** That's 5,103 of 10,282.
- **Mobile isn't the problem.** Carts reach checkout 36.0% of the time on mobile and 35.3% on desktop. The data rules out a gap of 5 points or more, the size we'd said would matter.
- **Most people who leave the cart page never see the login page** (3,725 of 5,103), so the cart page comes first.

The data shows where shoppers stop, not why. The content of the change is based on [outside survey research](https://baymard.com/lists/cart-abandonment-rate), where extra costs are the top reason for abandoning a purchase, once people who were only browsing are set aside.

## Expected impact

For 67 days of similar traffic, as estimates from stated assumptions:

| | Low | Likely | High |
|---|---|---|---|
| Extra orders | 14 | 68 | 274 |
| Extra revenue, USD | 944 | 4,720 | 18,881 |

## How we'll know it worked

An A/B test on users who open the cart page. The measure is the share who purchase, 29.0% today. Finding a 10% lift takes 3,942 users per group, or about 9 weeks. Launch only if purchases rise, the 95% interval is above zero, and order value and page speed hold.

## Risks

- **The test may not give a clear answer.** The likely lift is smaller than a 9-week test can detect. That's why the change should be bold.
- **The benefit may not cover the cost.** Compare the build cost with the range above, using the store's real traffic.
- **Seeing shipping costs earlier could put some people off.** The test would show this.
- **The sample was altered for privacy.** Confirm the device result in the store's own data before relying on it.
- **Tracking has gaps.** Fix the issues in the [tracking audit](tracking_audit.md) before the test starts.

## Before building

Check what the cart page shows today. If the full cost and delivery date are already clear, choose a different change. Removing the account requirement, if there is one, is the next candidate: 1,378 sessions left after reaching the login page.
