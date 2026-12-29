# Global Market Desk V3: technical trend research

## Deployment: replace the old GitHub dashboard, no code merging

1. Back up your GitHub repository first (Code > Download ZIP).
2. Extract the downloaded V3 ZIP on your computer. **Do not upload the ZIP as your app!**
3. In your GitHub `SemTC/global-market-desk` repository, replace `app.py` and `requirements.txt`. Upload the new file `analytics.py` to the same top-level folder as `app.py`. Upload `README.md` if you wish. GitHub may require you to edit existing files with the pencil icon rather than uploading duplicates.
4. In Streamlit Community Cloud, confirm the app entrypoint path is `app.py` and the branch is `main` (or your actual default branch). Reboot the app.
5. Open Global Overview; select 2 to 5 tickers to fetch prices; check Minervini Investing, Day Trading and Risk and Paper Journal. If the display is empty, open **Manage app > Logs** and inspect any errors.

## What the colours mean

* Green: **5 or 6 of 6** observed criteria bullish.
* Amber: **2 to 4 of 6** observed criteria bullish.
* Red: **0 or 1 of 6** observed criteria bullish.
* Grey: not enough reliable history, stale data or provider error.

Six criteria (daily): last close > EMA20; EMA9 > EMA20; close > 200-day simple moving average; close > EMA50; MACD histogram positive; RSI14 >= 50.

Six criteria (intraday): as above except close > source-date VWAP instead of close > 200-day simple moving average. These are *alignment counts, not forecasts, confidence percentages, or buy/sell calls*. Colour can change quickly. RSI extremes, volume and proximity to support/resistance appear separately as caution notes.

Support is the minimum low of the **previous 20 completed candles**, resistance the maximum high of the previous 20 completed candles (not including the latest candle). Both are historical reference zones, not reliable future stopping prices. Additional 50-bar zones appear in the detail panel. Candlestick charts show moving averages, volume and RSI. Bollinger Bands and MACD are calculated; summary details expose Bollinger levels and MACD momentum. VWAP is approximate and grouped by the source timestamp date. It may differ from the official regular exchange session calculation.

## Limitations and privacy

Quotes come from third-party `yfinance`; coverage, latency, market hours and reliability vary. No verified current prices are bundled. Exchange/currency metadata are illustrative and must be checked. The app covers a curated watchlist and supports manual additions, **not every IBKR contract**. IBKR is **not connected**, there is **no order execution**, no portfolio linking, and no market subscription guarantee. No trading strategy can guarantee returns. The workbook or app should be used for research and paper testing only until data and calculations are independently verified.

Paper journal entries only last for the active browser session; export CSV to save them. Do not enter live trades or sensitive brokerage details into a public site.

Python syntax and indicator functions were tested using synthetic data solely as a unit-test input; no simulated prices are shown to dashboard users. Deployed live provider behaviour still needs testing.
