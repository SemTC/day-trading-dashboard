# Semra Global Market Desk

A complete replacement Streamlit app in a single `app.py` with three working sidebar sections: Global Overview, Minervini Investing, and Day Trading. Includes a paper-risk calculator and session-only paper trading journal.

## Upload to GitHub

1. Open your `global-market-desk` repository on GitHub.
2. If you want a backup, download your existing repository first (**Code → Download ZIP**).
3. Open `app.py`, click Edit (pencil), select all current text and replace it with ALL of the new `app.py`. Commit.
4. Do the same for `requirements.txt`. Commit.
5. Upload `README.md`, `.gitignore`, and the optional `.streamlit/config.toml` file preserving its directory structure. GitHub's web uploader may make hidden files awkward; the dashboard runs with `app.py` and `requirements.txt` alone.
6. In Streamlit Community Cloud check **Main file path = `app.py`** and **Branch = `main`**. Reboot the app if necessary.
7. Check Global Overview, Minervini Investing, Day Trading, a chart and the paper risk calculator. If the charts cannot load, inspect **Manage app → Logs**.

**Alternative:** Clone your existing repository locally, copy the five package files to its root (retaining `.streamlit/`), then commit and push. Do not upload the enclosing ZIP itself as the app entrypoint.

## Data and safety

* Prices are fetched from the third-party `yfinance` service only when you load symbols. Access, reliability, market coverage and delays vary. The full watchlist appears without market data.
* The Minervini checks are simplified educational trend checks and not the complete Minervini approach. Day-trading VWAP is an approximate, date-reset calculation, not verified exchange session VWAP.
* **There is no IBKR connection, trading account access, order execution, automatic trading, secret storage, or real-time guarantee.** Never place IBKR credentials in GitHub.
* Colour labels and potential entry or exit research conditions do not constitute financial advice. Always verify instruments, source, quote currency, timestamps, chart levels and risk independently.
* The journal exists only in application session memory: download the CSV before leaving. A public Streamlit app should not be used to record confidential real transactions.
* No third-party book PDFs or their copyrighted content are bundled or needed.

## Local launch (optional)

`python -m pip install -r requirements.txt`

`streamlit run app.py`
