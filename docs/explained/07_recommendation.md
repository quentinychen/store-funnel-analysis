# Step 7: The recommendation

File: [src/step07_sizing_and_test.py](../../src/step07_sizing_and_test.py). The one-page version for a manager is [decision_memo.md](../decision_memo.md).

## The answer

**Rebuild the Shopping Cart page for all devices, so it shows the full cost with shipping and a delivery date, next to one clear checkout button.**

| Estimate for 67 days of similar traffic | Low | Likely | High |
|---|---|---|---|
| Extra checkouts | 104 | 259 | 518 |
| Extra orders | 14 | 68 | 274 |
| Extra revenue, USD | 944 | 4,720 | 18,881 |
| Extra orders compared with today | 0.4% | 1.9% | 7.6% |

These are estimates from stated assumptions, not measurements.

## What this step does and why it matters

Analysis has to end in a decision. This step connects what we measured (where people stop) to a change (what to do there), and says what it could be worth. Showing the assumptions lets someone disagree with a number and redo the maths.

## Why the cart page

1. It's where the loss is: 5,103 of the 10,282 sessions that opened it didn't begin checkout.
2. Most of them (3,725) left without seeing the login page, so login isn't the main place they stop.
3. The loss is the same on mobile and desktop, so one change can help everyone.

## Why show cost and delivery

**Our data doesn't show why people leave.** This part comes from outside research. In [Baymard Institute's survey](https://baymard.com/lists/cart-abandonment-rate), setting aside people who were only browsing, the reasons for abandoning a purchase included:

- extra costs such as shipping and tax were too high: 40%
- delivery was too slow: 20%
- the site wanted an account: 18%
- the total cost couldn't be seen up front: 12%

The survey covers online shopping in general, not this store. The same page says 42% of US online shoppers have abandoned a cart because they were just browsing, so many of these sessions can't be won back by any change.

## The sizing, line by line

**Measured in the clean window:**
- 10,282 sessions opened the cart page
- 5,179 of them began checkout (50.4%)
- 2,738 of those purchased (52.9%)
- The average order was 68.96 USD, from 3,605 orders without repeats or missing revenue

**Assumed:**

| | Low | Likely | High |
|---|---|---|---|
| Lift in checkouts | 2% | 5% | 10% |
| How well the extra checkouts buy, compared with today's | 25% | 50% | 100% |

The second row matters. Someone who needed a nudge to reach checkout is probably less keen than someone who went there unaided. Assuming they buy just as often would overstate the result.

**The likely case:**

```
extra checkouts = 5,179 x 5%              = 259
extra orders    = 259 x 52.9% x 50%       = 68
extra revenue   = 68.45 x 68.96 USD       = 4,720 USD
```

## Being honest about the size

The likely case is small, at under 5,000 USD for 67 days. If rebuilding the page costs more than that, it only pays off over a longer time or with a bigger effect. The store should compare this with its real traffic and revenue, because the public sample may not include everything.

## Options that were not chosen

| Option | Why not |
|---|---|
| Mobile-only fix | No gap between devices |
| Guest checkout (no account needed) | 1,378 sessions left after the login page, against 3,725 before it. A good second change |
| Getting more people to open the cart | 4,277 never did, but many may be browsing, and it's harder to tell |
| Apparel size guides | The category data is too rough to fund a change on |

We also can't see what the cart page showed in 2020. If it already showed shipping costs clearly, this idea is weaker. Check that before building anything.

## The code, piece by piece

- `SCENARIOS` sits at the top of the file, labelled as assumptions, so anyone can change it.
- `average_order_value()` applies the cleaning rules from the audit: no repeats, no missing IDs, no zero revenue.
- The loop does the three-line calculation above for each scenario.

## Mistakes beginners usually make here

- Giving one exact number, which looks more certain than it is.
- Assuming every lost session can be won back.
- Saying the data proves why people left.
- Leaving out the options that were rejected.
