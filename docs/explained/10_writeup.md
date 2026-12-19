# Step 10: The write-up

Files: [README.md](../../README.md), [pm_writeup.md](../pm_writeup.md) and [src/step10_readme_chart.py](../../src/step10_readme_chart.py).

## What this step does and why it matters

The README is the first thing someone sees on GitHub, and often the only thing. Many readers stop after the first few lines, so the question and answer come before everything else.

## The concepts

- **README:** the front page of a repository. GitHub shows it automatically.
- **Markdown:** plain text with simple marks for formatting. `#` is a heading, `**bold**` is bold, and `|` makes a table.
- **Answer first:** say the conclusion, then support it. It's how people write for busy managers.
- **Limitations:** saying what the work can't show. It makes the rest more believable.

## How the README is organized

| Part | The reader's question |
|---|---|
| Question, answer, one chart | What did you find? |
| The data, and can it be trusted | Should I believe it? |
| What I found | What's the evidence? |
| Recommendation and test | What should happen next? |
| Run it yourself | Can I check it? |
| How I built this | What did you do yourself? |

## Why it says the hypothesis was wrong

It's a strength. It shows the test was fair, and it saved the store from paying for a mobile fix that this data doesn't support.

## Why there are two documents

The README is for someone looking at your project. The [PM write-up](../pm_writeup.md) is for someone making a decision, so it covers the problem, metric, finding, fix and test on one page.

## The code, piece by piece

`step10_readme_chart.py` makes the chart picture:

- `chart.to_html()` turns the Plotly chart into a web page.
- `subprocess.run([...])` starts another program from Python. Here it's the Edge browser in **headless** mode, which means with no window.
- `--screenshot` tells Edge to save what it drew.
- The loop waits until the file exists.

**A problem and its fix:** the first run said "saved", but there was no picture. Edge had returned before it finished, and its temporary page was then deleted. The script now removes the old picture, waits for the new one, and stops with an error if none appears. The lesson is to check the result and not just the message.

## Mistakes beginners usually make here

- Opening with the tools and not the finding.
- Leaving out what went wrong.
- Writing more than anyone will read.
