"""Step 10: save the README chart as a picture, using the Edge browser on Windows."""

import subprocess
import tempfile
import time
from pathlib import Path

import pandas as pd

from bq import ROOT, SUMMARY_DIR
from charts import FONT, horizontal_bars

EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
OUTPUT = ROOT / "docs" / "images" / "where_carts_stop.png"

PARTS = {
    "Never opened the cart page": "never_opened_cart_page",
    "Left the cart page before login": "left_without_login_page",
    "Left after the login page": "left_after_login_page",
    "Began checkout": "began_checkout",
}


def main() -> None:
    path = pd.read_csv(SUMMARY_DIR / "05_cart_to_checkout_path.csv").set_index("device").loc["all"]
    values = [int(path[column]) for column in PARTS.values()]
    chart = horizontal_bars(list(PARTS), values, [""] * len(values))
    page = f"""<meta charset="utf-8"><body style="margin:24px;font-family:{FONT.replace('"', "'")};color:#191919">
<h2 style="margin:0 0 4px;font-size:20px">Half the sessions that open the cart page never begin checkout</h2>
<p style="margin:0 0 8px;color:#666;font-size:14px">What happened to {int(path['carts']):,} sessions that added to cart, Nov 26, 2020 to Jan 31, 2021</p>
{chart.to_html(full_html=False, include_plotlyjs=True, config={"staticPlot": True})}</body>"""

    OUTPUT.unlink(missing_ok=True)  # so an old picture can't pass for a new one
    # A browser draws the page off screen and saves what it sees.
    # ignore_cleanup_errors: Edge can hold its own temporary files for a moment.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        html = Path(folder) / "chart.html"
        html.write_text(page, encoding="utf-8")
        subprocess.run(
            [str(EDGE), "--headless=new", "--disable-gpu", "--hide-scrollbars",
             f"--user-data-dir={folder}/profile", "--force-device-scale-factor=2",
             "--window-size=820,340", "--virtual-time-budget=5000",
             f"--screenshot={OUTPUT}", html.as_uri()],
            check=True, capture_output=True, timeout=60,
        )
        # Edge can return before it has saved the picture, so wait for the file.
        for _ in range(40):
            if OUTPUT.exists():
                break
            time.sleep(0.5)
        else:
            raise RuntimeError("Edge did not save the chart")
    print(f"saved {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
