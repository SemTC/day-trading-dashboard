# Semra Global Market Desk

**One Streamlit website with two sections:** 🏆 Minervini Investing and ⚡ Day Trading.

This is a NEW combined reconstruction. It does not automatically import the code, custom settings or previous trading records from your older `minervini-stock-dashboard` repository. Existing separate websites can be kept until you verify this one.

## Deploy using your existing GitHub + Streamlit account

1. On GitHub, account **SemTC**, create a new **private** repository named `global-market-desk`. Using a new repository keeps your current investing dashboard safely unchanged.
2. Extract `Semra_Global_Market_Desk_Combined.zip` on your computer.
3. Upload the **five files** to the root of the new GitHub repository: `app.py`, `day_trading.py`, `minervini_investing.py`, `requirements.txt`, `README.md`. Commit changes. Do **not** upload the ZIP without extracting it.
4. At https://share.streamlit.io/ sign in with GitHub and select **Create app** → **Yup, I have an app**.
5. Enter repository: `SemTC/global-market-desk`; branch: `main`; main file path: `app.py`.
6. Choose an available app URL, for example `semra-global-market-desk`, and click **Deploy**.
7. In app settings, verify sharing restrictions. A **private GitHub repository does not guarantee a private web app**; only use a private app setting if your Streamlit plan offers it. Test access from a signed-out browser. Do not publish account credentials or sensitive information.
8. If Streamlit reports repository not found, confirm the repo exists, correct case, branch and permission for Streamlit to see private repositories. If deployment fails, review app logs.

## Features

### Day Trading

* Combined scanner for stock examples across US, UK, EU, Switzerland, Norway, Austria, Poland, Japan, Hong Kong, India, Singapore, Australia, Canada, Brazil and South Africa, plus ETFs and crypto.
* Scan a selection of up to 40 symbols on demand to avoid excessive requests. Additional tickers can be entered or imported in a CSV with a `Symbol` header. Table can be saved as CSV.
* Explore regional lists in **Exchange browser** (sample tickers, not every stock).
* Colour labels based on transparent alignment rules: green shows several bullish conditions; red several bearish; amber partial or mixed; grey no usable or strong alignment. They are not buy or sell orders.
* Charts for 1, 5, 15, 30 and 60 minute candles with session VWAP, EMA9/20, RSI14, average true range, volume, previous highs/lows and estimated opening range if available.
* Sample risk calculator for planned entry, stop, target, fees, slippage, capital allocation and daily loss limit. Values are placeholders, not recommendations.
* Paper trading journal with CSV import / export. Session-only storage unless you export.

### Minervini Investing

* Selected daily price histories; educational **7-check trend-template approximation**, 50/150/200-day moving averages and 52-week range.
* Long-horizon market screen, chart and investing checklist.
* Does not replicate all of the prior Minervini project, does not calculate authoritative relative-strength rankings or examine profitability/fundamentals. A full faithful implementation needs the original project and robust fundamentals/price data.

## Important: IBKR and all exchanges

**IBKR means Interactive Brokers.** Its trading venue access is far broader than this dashboard's sample tickers. We cannot list **all** stocks on **all** IBKR-supported exchanges or provide an accurate tradability indicator from public Yahoo Finance data. Exchange lists change constantly. In the app, 'Exchange browser' means a **curated sample universe**, not a complete catalogue.

For comprehensive coverage and real-time intraday information, you would need a licensed **security master / symbol directory**, verified per-exchange market data and a legitimate **IBKR contract search** through an authorised IBKR integration (for example, Client Portal API or TWS API), with necessary account permissions. IBKR identifiers are not universally identical to Yahoo Finance tickers. **There is no broker integration or order placement here.** Do not paste usernames, passwords, API tokens or account details into this app.

The current data source is `yfinance`, which is an unofficial Yahoo Finance interface. Prices **may be delayed, missing, throttled or incorrect**. Stock exchange hours and time zones inside the example are approximations, not reliable market calendars. Market-data subscriptions and listing currency handling are not implemented. Symbols may have changed/delisted. This is not suitable for reliable live execution.

## Risk

Day trading has a high risk of substantial and rapid losses, particularly when borrowing on margin. Do not rely on it as income or trade with money required for living expenses. Paper trade first. This product has **not been backtested or proven to generate profits**. Colours are heuristic observations and can be misleading. No trading strategy or programme makes someone a capable or profitable trader by itself.

FINRA warning: https://www.finra.org/rules-guidance/rulebooks/finra-rules/2270
