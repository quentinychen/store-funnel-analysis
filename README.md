# Which funnel change should the Google Merchandise Store fund?

**Question:** the store can pay for one change to its shopping funnel before next holiday season. Which one, and how would it know the change worked?

**Answer:** test a rebuilt Shopping Cart page, for all devices. Half the sessions that open that page never begin checkout, and mobile does as well as desktop, so a mobile-only fix would miss the problem. A 9-week A/B test could show whether a bold redesign raises purchases by 10%.

![Bar chart of what happened to 14,559 cart sessions: 4,277 never opened the cart page, 3,725 left it before login, 1,378 left after the login page, and 5,179 began checkout](docs/images/where_carts_stop.png)

The one-page version for a manager is the [decision memo](docs/decision_memo.md).

## The data

[Google's GA4 sample ecommerce dataset](https://developers.google.com/analytics/bigquery/web-ecommerce-demo-dataset), from the BigQuery public datasets: 4.3 million events and 360,129 sessions from Nov 1, 2020 to Jan 31, 2021.

Google altered it for privacy, so some values are hidden and totals may not match the real store. The findings apply to this store and this period, which covers the holidays and January.

## Can the data be trusted?

I checked the tracking before calculating anything. The [tracking audit](docs/tracking_audit.md) changed the analysis:

- **Cart tracking was missing** on 18 of the first 25 days. The funnel uses Nov 26 to Jan 31, when it worked.
- **The shipping step isn't real.** It fires automatically with checkout, so it's left out.
- **"Product view" events mostly come from pages listing many products**, so I describe that step as "looked at products".
- **Repeated purchase events** made up 6.3% of recorded revenue, and were removed.

## What I found

| Step | Sessions | Share of previous step |
|---|---|---|
| Looked at products | 55,498 | |
| Added to cart | 14,559 | 26.2% |
| Began checkout | 5,179 | 35.6% |
| Entered payment details | 3,685 | 71.2% |
| Purchased | 2,738 | 74.3% |

Each step counts only if it followed the one before, in the same session. That gives 4.9% from looking to buying. Counting every session that bought, in any order, gives 6.5%. The gap is mostly purchases with no cart event.

**My hypothesis was wrong.** I [wrote down](docs/hypothesis.md) that mobile carts reach checkout less often than desktop carts, and that a gap of 5 points would matter, before looking at any segment. Mobile was 36.0% and desktop 35.3%. The gap is 0.7 points, with a 95% interval from -0.9 to +2.3. It's also small when counting by user, and no week, traffic source or product category with enough data shows a 5-point gap.

**The cart page is where shoppers stop.** Of 10,282 cart sessions that opened it, 5,103 didn't begin checkout, and 3,725 of those never saw the login page.

## Recommendation

Show the full cost with shipping and a delivery date on the cart page, beside one clear checkout button.

The data shows where shoppers stop, not why. The content of the change comes from [outside survey research](https://baymard.com/lists/cart-abandonment-rate) on why people abandon purchases.

| Estimate for 67 days of similar traffic | Low | Likely | High |
|---|---|---|---|
| Extra orders | 14 | 68 | 274 |
| Extra revenue, USD | 944 | 4,720 | 18,881 |

These come from [stated assumptions](docs/explained/07_recommendation.md), not measurements. The likely gain is small, so the build cost matters.

## How to test it

Split users who open the cart page 50/50 and compare the share who purchase (29.0% today). Detecting a 10% lift needs 3,942 users per group, or about 9 weeks. A 2% lift would take around 4 years, which is why the change should be bold. See the [full plan](docs/explained/08_ab_test.md).

## Dashboard

A one-page Streamlit app with device and source filters.

![Screenshot of the dashboard](docs/images/dashboard.png)

## Run it yourself

The dashboard uses small saved tables, so it needs no Google account. On Windows, with Python 3.13:

```powershell
py -V:3.13 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

To rerun the analysis, you need a free [BigQuery sandbox](https://docs.cloud.google.com/bigquery/docs/sandbox) project and the Google Cloud CLI.

1. Copy `.env.example` to `.env` and add your project ID.
2. Sign in with `gcloud.cmd auth application-default login`.
3. Run the scripts in `src\` in order, from `step00` to `step07`.

Every query does a free dry run first. All of them together read about 32 GB of the 1 TiB monthly allowance.

## What's in here

| Folder | Contents |
|---|---|
| `sql/` | One commented file per query. The core one is [03b_closed_funnel.sql](sql/03b_closed_funnel.sql) |
| `src/` | One Python script per step |
| `data/summary/` | The results behind every number on this page |
| `docs/` | The audit, hypothesis, decisions, and an explanation of every step. Start with the [funnel explanation](docs/explained/03_funnel.md) |

## What I'd do next

- Find out why the checkout rate fell on every device between Dec 21 and Jan 17, then recovered.
- Follow the 4,277 cart sessions that never opened the cart page.
- Match products between cart and purchase more reliably, to check why apparel is added so often but bought less.

## How I built this

I wanted to answer a question a store would really face: with budget for one funnel change, which should it be, and how would it know the change worked? I set up the BigQuery and GitHub side on my own machine and built the analysis with Claude's help, including the code and documentation.

I planned it so the data could prove me wrong: check the tracking first, write down the hypothesis before comparing devices, and only then recommend a change.
