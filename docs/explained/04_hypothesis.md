# Step 4: The hypothesis

The hypothesis itself is in [hypothesis.md](../hypothesis.md). It was committed to Git before any device, source or category result was calculated, and it hasn't been changed since.

## What this step does and why it matters

You write down what you expect, how you'll test it and what each result would mean, **before** you look. Otherwise it's easy to search through 20 splits, find one that looks interesting, and tell a story as if you had expected it.

At work this protects the team from itself. If the decision rule is agreed first, nobody can move the goalposts when the answer is disappointing.

## The concepts

- **Hypothesis:** a statement that data could prove wrong. "Mobile carts reach checkout less often than desktop carts" can be wrong. "Mobile is important" can't.
- **Primary comparison:** the one test that decides the question. Everything else is supporting.
- **Pre-registration:** writing the plan down before seeing results. Git gives proof, because each commit has a date.
- **Smallest gap that matters:** the difference that would change the decision. It's a business choice, not a statistical one.
- **Two-sided test:** checks for a gap in either direction, so a surprise the other way isn't missed.

## How the drop was chosen

| Drop | Share lost | Why it was or wasn't picked |
|---|---|---|
| Looked at products to cart | 74% | Biggest, but `view_item` mixes lists and product pages, and many people are only browsing |
| **Cart to checkout** | **64%** | Second biggest, with clearer events and shoppers who showed interest |
| Checkout to payment | 29% | Smaller |
| Payment to purchase | 26% | Smaller |

The plan said to take the biggest drop. Taking the second one was a judgement call, made because the audit showed the biggest one starts from an unclear event.

## Where 5 points came from

About 35.6% of carts reached checkout. Five points is about one seventh of that (5 / 35.6 = 14%). A smaller gap wouldn't justify spending the store's one change on mobile alone.

It also sets the **minimum segment size** used later. With 350 sessions, a rate near 36% has a 95% margin of about 5 points:

```
margin = 1.96 x sqrt(0.36 x 0.64 / 350) = 0.050
```

Anything smaller than 350 sessions is too uncertain to spot the gap we care about.

## How it was checked

- The commit history shows `hypothesis.md` saved before the first step 5 query. Run `git log --oneline` to see the order.
- The plan listed what a "wrong" result would mean, so there was no need to invent an explanation later.

## Other ways it could have been done

- **Test everything and report what stands out.** This finds chance patterns.
- **Split the data in two**, explore one half and confirm on the other. It's a strong method, but each half would have fewer carts.

## Mistakes beginners usually make here

- Writing the hypothesis after seeing the chart.
- Choosing several "primary" comparisons.
- Setting the smallest gap that matters after seeing the gap.
