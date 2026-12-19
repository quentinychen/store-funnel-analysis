# Work log

A diary of the project, newest entry last.

## Step 0: Setup (Dec 18, 2026)

**Goal:** get a working project folder and prove that Python can reach BigQuery.

**What was done**
- Checked the PC. Python 3.13 and Git were already installed. The Google Cloud CLI was missing.
- Created the folder, a Git repository and a virtual environment, and installed the packages in [requirements.txt](requirements.txt).
- Wrote [src/bq.py](src/bq.py), the one function that runs every query.
- Wrote the test query, [sql/00_test_connection.sql](sql/00_test_connection.sql), and the script that runs it, [src/step00_test_connection.py](src/step00_test_connection.py).
- Wrote the full explanation: [docs/explained/00_setup.md](docs/explained/00_setup.md).

**Key results**
- All packages installed with no conflicts.
- The query function passed its tests against a pretend BigQuery. The real test query then found 31,272 events on Nov 1, 2020.

**Decisions** (reasons in [docs/DECISIONS.md](docs/DECISIONS.md))
- Python 3.13, exact package versions, a 5 GB limit per query, and a private GitHub email on commits.

**Problems and fixes**
- `python` opens a Microsoft Store placeholder on this PC. Fix: use `py`, or `.venv\Scripts\python.exe` inside the project.
- `gcloud` failed with "running scripts is disabled on this system". PowerShell blocks script files (`.ps1`) by default, and it picked `gcloud.ps1`. Fix: type `gcloud.cmd`, which does the same job. No security setting was changed.
- The first Google sign-in failed because the Google Cloud permission box was not ticked. Fix: sign in again and tick it.

**What changed in the plan**
- Python 3.13 is used, not 3.12, because it was already installed.

## Step 1: Explore (Dec 18, 2026)

**Goal:** learn what the data contains before calculating anything.

**What was done**
- Ran six queries, [sql/01a](sql/01a_event_counts.sql) to [01f](sql/01f_item_categories.sql), with [src/step01_explore.py](src/step01_explore.py).
- Wrote [docs/explained/01_explore.md](docs/explained/01_explore.md).

**Key results**
- 4,295,584 events, 270,154 users and 360,129 sessions, with all 92 days present.
- Using the session number alone would undercount sessions by 10,584. 845 sessions cross midnight.
- Device is never unknown. Session medium is unknown for 35.1% of sessions.
- `add_to_cart` appears on only 74 of 92 days.

**Decisions:** use session medium for the source split, with unknown as its own group.

**Problems:** product category names differ between the cart and the purchase, so step 6 must match products by name.

**What changed in the plan:** nothing yet.

## Step 2: Tracking audit (Dec 18, 2026)

**Goal:** find out if the funnel events can be trusted.

**What was done**
- Ran five queries, [sql/02a](sql/02a_funnel_events_by_day.sql) to [02e](sql/02e_view_item_page_types.sql), with [src/step02_tracking_audit.py](src/step02_tracking_audit.py).
- Wrote the findings in [docs/tracking_audit.md](docs/tracking_audit.md) and the method in [docs/explained/02_tracking_audit.md](docs/explained/02_tracking_audit.md).

**Key results**
- No cart events on 18 of the first 25 days.
- Only 37% of `view_item` events look like a single product page.
- The shipping step fires with checkout, so it isn't a real step.
- 873 of 3,625 purchase sessions in the clean window have no cart event.
- Repeats are 6.3% of recorded revenue. 450 purchase events have zero revenue.

**Decisions:** main window Nov 26 to Jan 31, drop the shipping step, remove repeats from revenue.

**Problems:** the `view_item` problem was noticed only after the funnel was first built, because events listed too many products. The audit was extended and a product-page funnel was added.

**What changed in the plan:** the main funnel covers 67 days, not 92, and has no shipping step.

## Step 3: Funnel (Dec 18, 2026)

**Goal:** measure how many sessions reach each step, and where most are lost.

**What was done**
- Ran five queries, [sql/03a](sql/03a_open_funnel.sql) to [03e](sql/03e_closed_funnel_product_page.sql), with [src/step03_funnel.py](src/step03_funnel.py).
- Wrote [docs/explained/03_funnel.md](docs/explained/03_funnel.md).

**Key results** (closed funnel, Nov 26 to Jan 31)
- 55,498 sessions looked at products, 14,559 added to cart (26.2%), 5,179 began checkout, 3,685 entered payment details and 2,738 purchased (4.9%).
- The open funnel gives 3,625 purchase sessions (6.5%).
- SQL and pandas agree exactly in all 6 comparisons.

**Decisions:** the closed funnel is the main story, with the open one always beside it.

**Problems:** none in the final version.

**What changed in the plan:** step 4 must decide how far to trust the view-to-cart drop, since `view_item` mixes product pages and lists.

**Data used in session 1:** 23.6 GB by dry run, about 2% of the free monthly 1 TiB.

## Step 4: Hypothesis (Dec 18, 2026)

**Goal:** choose one question and write it down before looking at any segment.

**What was done**
- Wrote and committed [docs/hypothesis.md](docs/hypothesis.md), then explained it in [docs/explained/04_hypothesis.md](docs/explained/04_hypothesis.md).

**Key results:** none by design. The hypothesis is that mobile carts reach checkout less often than desktop carts. The smallest gap that matters is 5 points.

**Decisions:** use the cart-to-checkout drop and not the bigger view-to-cart drop, because the bigger one starts from an unclear event.

**Problems:** none.

**What changed in the plan:** the plan said to take the biggest drop. We took the biggest one we could trust.

## Step 5: Deep dive (Dec 18, 2026)

**Goal:** test the hypothesis and find where carts stop.

**What was done**
- Ran five queries, [sql/05a](sql/05a_session_funnel.sql) to [05e](sql/05e_cart_to_checkout_path.sql), with [src/step05_deep_dive.py](src/step05_deep_dive.py).
- Put the statistics in one shared file, [src/rates.py](src/rates.py).
- Wrote [docs/explained/05_deep_dive.md](docs/explained/05_deep_dive.md).

**Key results**
- **The hypothesis was wrong.** Mobile 36.0%, desktop 35.3%, a gap of 0.7 points (95% interval -0.9 to +2.3).
- The result is the same by user, in the open funnel and in all 16 segments checked.
- 10,282 cart sessions opened the Shopping Cart page, and only 50.4% of them began checkout.

**Decisions:** report the result as it is, and look for the loss on all devices.

**Problems:** the devices are so alike that Google's privacy changes may have blurred a real difference. This is stated wherever the result is used.

**What changed in the plan:** the deep dive now follows shoppers through the cart and login pages, which the plan didn't include.

## Step 6: Supporting views (Dec 18, 2026)

**Goal:** short answers on device, source, season and category.

**What was done**
- Ran [src/step06_supporting_views.py](src/step06_supporting_views.py) on saved data, with 11 tests and Holm's correction.
- Wrote [docs/explained/06_supporting_views.md](docs/explained/06_supporting_views.md).

**Key results**
- Device differences are under 2 points at every step.
- Looking-to-cart was 31.8% in the holiday weeks and 19.6% in January.
- The two source fields rank groups in opposite order, so source isn't used.
- Apparel is added most (9,231) and bought in the same session 12.4% of the time, against 16.9% overall.

**Decisions:** drop the source split, as entry 6 in the decisions file said we would if the fields disagreed.

**Problems:** an "unknown" category showed a rate of exactly 0%. It was caused by how categories were looked up. Fixed by leaving those rows out and reporting them.

**What changed in the plan:** nothing.

## Step 7: Recommendation (Dec 18, 2026)

**Goal:** one change, with an honest estimate of its size.

**What was done**
- Ran [src/step07_sizing_and_test.py](src/step07_sizing_and_test.py), and read outside research on why shoppers abandon purchases.
- Wrote [docs/explained/07_recommendation.md](docs/explained/07_recommendation.md) and [docs/decision_memo.md](docs/decision_memo.md).

**Key results:** rebuild the cart page for all devices. Estimated 14, 68 or 274 extra orders (low, likely, high) over 67 days of similar traffic.

**Decisions:** assume extra checkouts buy less often than today's.

**Problems:** the likely case is small, about 4,720 USD. The memo says so.

**What changed in the plan:** the recommendation targets the drop in the hypothesis, but not mobile.

## Step 8: A/B test plan (Dec 18, 2026)

**Goal:** show how the store would prove the change worked.

**What was done**
- Calculated sample sizes in the same script and wrote [docs/explained/08_ab_test.md](docs/explained/08_ab_test.md).

**Key results:** a 10% lift in purchases needs 3,942 users per group, about 9 weeks. A 2% lift would take about 4 years.

**Decisions:** purchases are the primary metric, and users are split, not sessions.

**Problems:** the likely effect is too small for this test to detect. The plan argues for a bold change and warns that the result may be unclear.

**What changed in the plan:** nothing.

**Data used so far:** 31.7 GB by dry run, about 3% of the free monthly 1 TiB.

## Step 9: Dashboard (Dec 18, 2026)

**Goal:** one simple page that shows the answer.

**What was done**
- Built [app.py](app.py) with Streamlit and put the charts in [src/charts.py](src/charts.py).
- Wrote [docs/explained/09_dashboard.md](docs/explained/09_dashboard.md).

**Key results:** all 32 filter combinations work, and the unfiltered numbers match step 3.

**Decisions:** read small saved tables and never BigQuery, so it can be hosted free with no key.

**Problems:** none.

**What changed in the plan:** the source filter stays, as planned, but the page warns that source is unreliable.

## Step 10: Write-up (Dec 18, 2026)

**Goal:** a README that gives the answer first, and a one-page PM summary.

**What was done**
- Wrote [README.md](README.md), [docs/pm_writeup.md](docs/pm_writeup.md) and [docs/explained/10_writeup.md](docs/explained/10_writeup.md).
- Made the README chart with [src/step10_readme_chart.py](src/step10_readme_chart.py).

**Key results:** every number in the README comes from a file in `data/summary/`.

**Decisions:** say clearly that the hypothesis was wrong, and that Claude Code wrote the code.

**Problems:** the chart script said it had saved a picture when it hadn't. It now waits for the file and fails if there isn't one.

**What changed in the plan:** nothing.

**Waiting on Quentin:** the "How I built this" TODO in the README, and an OK before anything goes to GitHub.

## Step 11: Getting ready for GitHub (Dec 19, 2026)

**Goal:** publish the project with only the files Quentin approved.

**What was done**
- Quentin approved a public repository named `store-funnel-analysis`, without the personal study files.
- Took those files out of every earlier commit, because old commits stay visible after a file is deleted. They're still on the PC.

**Problems:** removing files from old commits gives the commits new IDs. Nothing had been uploaded, so nobody was affected.

**Key results:** Quentin signed in to GitHub, and the repository was created and pushed.
