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

## Still to decide

Session source field (step 1), handling of bad records (step 2), open or closed funnel (step 3), primary hypothesis and smallest gap that matters (step 4), minimum segment size and statistical test (step 5).
