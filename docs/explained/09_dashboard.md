# Step 9: The dashboard

Files: [app.py](../../app.py), [src/charts.py](../../src/charts.py) and `.streamlit/config.toml`.

To open it, run this in the project folder, then press Ctrl+C in PowerShell when you're done:

```powershell
.venv\Scripts\python.exe -m streamlit run app.py
```

## What this step does and why it matters

A dashboard lets someone explore the result without reading code. An employer will look for under a minute, so the answer comes first and the page stays short.

## The concepts

- **Streamlit** turns a Python script into a web page. `st.title` writes a title, and `st.selectbox` draws a dropdown.
- **It reruns from top to bottom** every time someone changes a filter. That's the main idea to remember.
- **Caching** keeps a loaded table in memory, so a rerun doesn't read the file again. `@st.cache_data` above a function switches it on.
- **Small saved tables:** the page reads CSV files from `data/summary/`. It never contacts BigQuery, so it's fast, free and needs no sign-in.

## The code, piece by piece

- `load(name)` reads one CSV and caches it.
- `st.columns(2)` puts the two filters side by side.
- `funnel[funnel["device"] == device]` keeps the chosen rows. The counts are then added up with `sum()`.
- `if counts[0] else None` avoids dividing by zero when a combination has no sessions.
- `st.warning(...)` appears when a selection has fewer than 350 carts, using the same rule as the analysis.
- `st.expander("Show the numbers")` holds the table, for anyone who wants exact values or can't read the chart.

In `charts.py`:

- `horizontal_bars()` draws the two bar charts. Plotly starts from the bottom, so the axis is reversed to read downwards.
- `rates_with_intervals()` draws a dot for each rate and a line for its 95% interval. The overlap shows how alike the devices are.

## What happens when you pick "mobile"

1. The browser tells Streamlit the dropdown changed.
2. `app.py` runs again from the first line.
3. `load()` returns the table from memory.
4. pandas keeps the mobile rows and adds them up.
5. The new chart replaces the old one.

## Design choices

- **Horizontal bars**, because step names are long and easier to read that way.
- **One colour for the funnel**, because the bars are steps of one thing. Orange and blue appear only where mobile and desktop are compared.
- **No gridlines on the bars**, because each one shows its number.
- **The comparison axis starts at 30%.** That's fine for dots and would be misleading for bars, where length shows the size. The caption says so.

## How it was checked

- An automated test tried all 32 filter combinations with no errors.
- With no filters, it shows the same five numbers as step 3.
- The page was opened in a browser and checked by eye.

## Other ways it could have been done

- **Tableau or Power BI.** These are common at work and worth learning, but the code wouldn't be visible on GitHub.
- **Querying BigQuery live.** It would need a key on a public website and would use up the free allowance.

## Mistakes beginners usually make here

- Adding a chart for everything.
- Forgetting the page reruns, then wondering why a variable was reset.
- Putting a password or key in the code.
