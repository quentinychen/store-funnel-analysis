# Step 6: Supporting views

File: [src/step06_supporting_views.py](../../src/step06_supporting_views.py). No new queries. **Everything here is exploratory:** it gives context and ideas, and isn't used as proof.

## The answers

| View | What it shows | Use it? |
|---|---|---|
| Device | Mobile and desktop are within about 2 points at every step | Yes, it supports step 5 |
| Season | Looking-to-cart was 31.8% in the holiday weeks and 19.6% in January | As seasonal context only |
| Source | The two ways of recording source disagree | No |
| Category | Apparel is added most, and bought less often than average | As a lead to follow up |

## What this step does and why it matters

Stakeholders will ask "what about mobile, what about Google traffic?" These short views answer that, without letting side questions take over the project.

## The concepts

### Multiple comparisons

At the 5% level, a test on two identical groups gives a false alarm 1 time in 20. Run 11 such tests, and the chance of at least one false alarm is about 43% (1 - 0.95^11).

### Holm's correction

It raises p-values to allow for the number of tests. The smallest is multiplied by 11, the next by 10, and so on. A result has to be stronger to count. We ran 11 exploratory tests, and the corrected values are in the `p_holm` column of [06_exploratory_tests.csv](../../data/summary/06_exploratory_tests.csv).

### Significant and important are different

With thousands of sessions, even small gaps pass a test. So the gap and its interval always come first.

## Device

| Step | Mobile | Desktop | Gap | Holm p-value |
|---|---|---|---|---|
| Looked at products to cart | 26.6% | 26.0% | +0.5 points | 0.63 |
| Checkout to payment | 71.5% | 70.7% | +0.9 points | 0.63 |
| Payment to purchase | 75.3% | 73.7% | +1.6 points | 0.63 |

## Season

Holiday is Nov 26 to Dec 24, and January is the whole month.

| Step | Holiday | January | Gap | Holm p-value |
|---|---|---|---|---|
| Looked at products to cart | 31.8% | 19.6% | +12.2 points | <0.001 |
| Cart to checkout | 37.0% | 33.9% | +3.2 points | 0.002 |
| Checkout to payment | 69.4% | 74.0% | -4.6 points | 0.005 |
| Payment to purchase | 75.3% | 73.2% | +2.1 points | 0.63 |

Gift buying, promotions and delivery deadlines all differ between these periods. This is background for planning when to run a test, not something to fix.

## Source

Cart to checkout, by each way of recording how people arrived:

| Medium | Session source | First-touch source |
|---|---|---|
| organic (unpaid search) | 39.4% | 33.6% |
| referral (a link elsewhere) | 37.9% | 37.0% |
| (none), meaning direct | 30.0% | 35.4% |
| unknown | 23.7% | 37.7% |

Organic is the best known group in one column and the worst in the other. [DECISIONS.md](../DECISIONS.md) entry 6 said in advance that if the two disagreed, the split wasn't reliable enough to use. So there's no conclusion about source, even though four of the tests have very small p-values. This is a good example of a significant result that shouldn't be trusted.

## Category

This counts each product really added to a cart, and whether it was bought in the same session. Across all categories the rate is 16.9%.

| Category | Products added | Bought in the same session |
|---|---|---|
| Apparel | 9,231 | 12.4% |
| Shop by Brand | 2,215 | 11.7% |
| New | 2,022 | 23.7% |
| Campus Collection | 1,850 | 26.2% |
| Accessories | 1,686 | 24.5% |

Categories with fewer than 350 adds are marked `enough_data = False` in [06_categories.csv](../../data/summary/06_categories.csv). "Uncategorized Items" is lower still (10.4%), but that label tells the store nothing.

**Apparel is the one to notice:** it has by far the most adds and one of the lowest rates. Size and fit are possible reasons, but nothing here shows that.

**Treat the rates as rough:**
- Only about half to 70% of bought products can be matched to an add under the same name, so the true rates are higher. Apparel's match rate (53%) is close to the others, so names alone don't explain its low rate.
- 9.5% of adds have no category, because categories come from purchases and nobody bought those products. They're left out, which makes the remaining rates look a little better.

## The code, piece by piece

- `add_test()` skips any group smaller than 350, so the rule can't be forgotten.
- `multipletests(p_values, method="holm")[1]` returns the corrected p-values.
- `product_categories()` gives each product its most common category in purchases. `mode()` is the most common value. This avoids the mismatch found in step 1, where the same product has different categories at different steps.
- `bought_items_seen_added` measures how well names match, so the weakness is a number and not a guess.

## How it was checked

- Device results agree with the primary comparison.
- The first version showed an "unknown" category with a rate of exactly 0%. Nothing real is exactly zero in 2,683 tries. It was zero by definition, because categories were taken from purchases. Those rows are now left out and reported.

## Other ways it could have been done

- **Bonferroni** multiplies every p-value by the number of tests. It's simpler, but stricter than needed.
- **False discovery rate** methods suit hundreds of tests.

## Mistakes beginners usually make here

- Presenting an exploratory result as if it had been the plan.
- Trusting a tiny p-value from a badly measured column.
- Saying "the holidays convert better, so do what we did in December".
