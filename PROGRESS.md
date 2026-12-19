# Progress

**Now:** session 1 is finished (steps 0 to 3). Nothing has been uploaded to GitHub.

**Main result so far:** in the closed funnel for Nov 26 to Jan 31, 26.2% of sessions that looked at products added to cart, and 4.9% bought. See [docs/explained/03_funnel.md](docs/explained/03_funnel.md).

**Next: step 4, the hypothesis**
1. Use only the overall funnel. Don't look at device, source or category results first.
2. Weigh two candidates. View to cart is the biggest drop, but its start point mixes product pages and lists. Cart to checkout is the second biggest and is cleaner to define, but a quarter of purchase sessions have no cart event.
3. Write `docs/hypothesis.md` with the smallest gap that matters, and commit it before step 5.

**Remember**
- Run scripts with `.venv\Scripts\python.exe src\stepNN_name.py`. Saved results are reused.
- Use the clean window for anything with a cart step.
- A script that reads the parquet files without `bq.py` must `import db_dtypes`, or the date columns fail to load. This matters for the dashboard.

| Session | Steps | Status |
|---|---|---|
| 1 | 0 setup, 1 explore, 2 tracking audit, 3 funnel | Done |
| 2 | 4 hypothesis, 5 deep dive, 6 supporting views, 7 recommendation, 8 A/B test plan | Next |
| 3 | 9 dashboard, 10 write-up, 11 GitHub, 12 publish | Not started |

Creating the GitHub repo and every push need Quentin's OK first.
