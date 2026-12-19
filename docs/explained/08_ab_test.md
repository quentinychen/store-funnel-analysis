# Step 8: The A/B test plan

File: [src/step07_sizing_and_test.py](../../src/step07_sizing_and_test.py). All sample sizes are in [08_test_plan.csv](../../data/summary/08_test_plan.csv).

## The plan

| | |
|---|---|
| **Hypothesis** | Showing full cost, a delivery date and one clear checkout button on the cart page makes more users buy |
| **Who is in the test** | Every user who opens the Shopping Cart page, on any device |
| **How they are split** | 50/50 at random, by user, at their first cart page view. They see the same version every time |
| **Primary metric** | Share of these users who purchase (today: 29.0%) |
| **Secondary metric** | Share who begin checkout (today: 52.3%) |
| **Guardrails** | Average order value, cart page load time and errors |
| **Smallest lift to detect** | 10% relative, which is 29.0% to 32.0% |
| **Sample size** | 3,942 users per group |
| **Duration** | 9 weeks, at about 928 users a week |
| **Settings** | 5% significance level, two-sided, 80% power |

**Decision rule, agreed before the start:**

| Result after 9 weeks | Decision |
|---|---|
| Purchases are up, the 95% interval is above zero, and guardrails are fine | Launch |
| The interval includes zero | Don't claim a win. Keep the current page unless the new one is cheaper to run |
| Checkouts are up but purchases aren't | The problem moved to a later step. Look there next |
| Purchases are down, or a guardrail gets clearly worse | Stop, and keep the current page |

## What this means for a store this size

| Lift to detect | Weeks, purchases | Weeks, checkouts |
|---|---|---|
| 2% | 208 | 77 |
| 5% | 34 | 12 |
| 10% | 8.5 | 3.1 |
| 20% | 2.2 | 0.8 |

**The store can't detect a small improvement.** The likely case in step 7 is a 5% lift in checkouts with half the usual buying rate, so about 2.5% more purchases. Detecting that would take years.

So test something bold. Changing the colour of a button would probably teach the store nothing. Rebuilding the page gives a real chance of an effect big enough to see. The store should also know that a 9-week test may well end with "we can't tell", even if the change helps a little.

## What this step does and why it matters

Our findings are patterns. An A/B test is how you find out whether a change **causes** more purchases. Splitting users at random makes the two groups alike in every way except the change, so a difference in results comes from the change or from chance.

## The concepts

- **Control and variant:** the current page and the new page.
- **Unit of randomization:** what gets assigned to a group. We use the user, because a person who sees a different page on each visit would be confused, and their results would be mixed.
- **Primary metric:** the one number that decides. We use purchases, because checkouts alone don't earn money.
- **Guardrail:** something that must not get worse.
- **Significance level (5%):** the chance of seeing an effect when there isn't one.
- **Power (80%):** the chance of seeing an effect when it's really there. The other 20% of the time it's missed.
- **Minimum detectable effect:** the smallest change the test is built to find.
- **Relative and absolute:** 10% more than 29.0% is 32.0%. That's 10% relative, and 2.9 points absolute. Mixing these up is a classic mistake.

## The code, piece by piece

```python
effect = proportion_effectsize(baseline * (1 + relative_lift), baseline)
n = NormalIndPower().solve_power(effect, alpha=0.05, power=0.80)
```

- `proportion_effectsize` turns two rates into one standard measure of their distance.
- `solve_power` is given three of four things (effect, alpha, power, sample size) and finds the missing one.
- `path.groupby("user_pseudo_id").max()` gives one row per user, because the test counts users.
- `weeks = 2 x users per group / users per week`, since there are two groups.

**Why halving the lift takes four times the users:** random noise shrinks with the square root of the sample size. To see something half as big, you need four times the data. In the table, 10% takes 8.5 weeks and 5% takes 34.

## Practical points

- **Timing:** run it before the holiday season, for example starting in September. Step 6 showed that behaviour shifts a lot between December and January.
- **Don't stop early.** Checking every day and stopping at the first good result produces false wins.
- **Run whole weeks**, because weekdays and weekends differ.
- **Users are browsers here.** Someone on two devices could see both versions.
- **Fix the tracking first.** A quarter of purchase sessions have no cart event. Entry to this test uses the cart page view, which every checkout passed through, so it's safer.

## How it was checked

- Multiplying the lift by half multiplies the sample by about four, as theory says it should.
- The baselines are per user and higher than the session rates, which makes sense because a user can have several sessions.

## Other ways it could have been done

- **Checkout starts as the primary metric.** It's faster (3 weeks for a 10% lift), but a page could push more people into checkout who then leave.
- **Before-and-after comparison.** No random split, so season and promotions would confuse the result.

## Mistakes beginners usually make here

- Choosing the sample size after the test.
- Confusing "not significant" with "doesn't work".
- Splitting by session, so one person sees both versions.
