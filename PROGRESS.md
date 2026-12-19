# Progress

**Now:** session 2 is finished (steps 0 to 8). Nothing has been uploaded to GitHub.

**Main result:** the mobile hypothesis was wrong. Half the sessions that open the Shopping Cart page don't begin checkout, on every device. The recommendation is in [docs/decision_memo.md](docs/decision_memo.md).

**Next:** step 9, the dashboard, then the README and the GitHub file list.

**Remember**
- Run scripts with `.venv\Scripts\python.exe src\stepNN_name.py`. Saved results are reused.
- Use the clean window for anything with a cart step.
- A script that reads the parquet files without `bq.py` must `import db_dtypes`, or the date columns fail to load. This matters for the dashboard.

| Session | Steps | Status |
|---|---|---|
| 1 | 0 setup, 1 explore, 2 tracking audit, 3 funnel | Done |
| 2 | 4 hypothesis, 5 deep dive, 6 supporting views, 7 recommendation, 8 A/B test plan | Done |
| 3 | 9 dashboard, 10 write-up, 11 GitHub, 12 publish | Next |

Creating the GitHub repo and every push need Quentin's OK first.
