"""Semra Global Market Desk: single-file, research-only Streamlit app."""
import math
import pandas as pd
import streamlit as st
import yfinance as yf

st.set_page_config(page_title="Semra Global Market Desk", page_icon="📊", layout="wide")

STOCKS = {
    "NVDA": ("NVIDIA", "US", "Technology"),
    "MSFT": ("Microsoft", "US", "Technology"),
    "AAPL": ("Apple", "US", "Consumer / Technology"),
    "AMD": ("AMD", "US", "Semiconductors"),
    "PLTR": ("Palantir", "US", "AI / Software"),
    "CRWD": ("CrowdStrike", "US", "Cybersecurity"),
    "PANW": ("Palo Alto Networks", "US", "Cybersecurity"),
    "TSLA": ("Tesla", "US", "Consumer"),
    "SAP.DE": ("SAP", "Germany", "Software"),
    "ASML.AS": ("ASML", "Netherlands", "Semiconductors"),
    "MC.PA": ("LVMH", "France", "Consumer"),
    "AZN.L": ("AstraZeneca", "UK", "Pharmaceuticals"),
    "SIE.DE": ("Siemens", "Germany", "Industrials"),
    "NESN.SW": ("Nestlé", "Switzerland", "Consumer"),
    "NOVN.SW": ("Novartis", "Switzerland", "Pharmaceuticals"),
    "7203.T": ("Toyota", "Japan", "Consumer"),
    "SHOP.TO": ("Shopify", "Canada", "Technology"),
    "BHP.AX": ("BHP", "Australia", "Materials"),
    "BTC-USD": ("Bitcoin", "Crypto", "Cryptocurrency"),
    "ETH-USD": ("Ethereum", "Crypto", "Cryptocurrency"),
}

st.title("📊 Semra Global Market Desk")
st.caption("Minervini Investing + Day Trading | Research only, no brokerage orders")
st.warning("Prices come from a third-party source and can be delayed, unavailable or inaccurate. Technical labels are research observations, not buy/sell instructions. Confirm figures independently before making decisions.")

if "added_symbols" not in st.session_state:
    st.session_state.added_symbols = []
with st.sidebar:
    st.header("Navigation")
    section = st.radio("Choose your dashboard", ["Global Overview", "Minervini Investing", "Day Trading"], index=0)
    st.divider()
    st.subheader("Add a symbol")
    new_sym = st.text_input("Ticker (for example, SAP.DE)", "").strip().upper()
    if st.button("Add to watchlist"):
        if new_sym and new_sym not in STOCKS and new_sym not in st.session_state.added_symbols:
            st.session_state.added_symbols.append(new_sym)
            st.success(f"Added {new_sym}")
        elif not new_sym:
            st.info("Enter a ticker first.")
        else:
            st.info("Ticker is already listed.")
    st.caption("Custom tickers stay in this browser session; no personal details are stored.")

symbols = list(STOCKS) + st.session_state.added_symbols
regions = sorted(set(v[1] for v in STOCKS.values()) | {"Other"})
if section == "Global Overview":
    chosen_regions = st.multiselect("Filter by market", regions, default=regions)
    candidate = [s for s in symbols if (STOCKS[s][1] if s in STOCKS else "Other") in chosen_regions]
else:
    candidate = symbols
if section == "Global Overview":
    st.markdown("**Full instrument watchlist (visible even if prices cannot be retrieved)**")
    st.dataframe(pd.DataFrame([
        {"Ticker": s, "Company / asset": STOCKS.get(s, (s, "Other", "Other"))[0],
         "Market": STOCKS.get(s, (s, "Other", "Other"))[1],
         "Theme": STOCKS.get(s, (s, "Other", "Other"))[2]}
        for s in candidate
    ]), hide_index=True, use_container_width=True)
    st.caption("Choose a small number of instruments below to retrieve historical prices and technical checks.")
selected = st.multiselect("Assets to research (loads external market data)", candidate,
                          default=candidate[:5] if section == "Global Overview" else candidate[:4])

@st.cache_data(ttl=900, show_spinner=False)
def load_data(symbol, period, interval):
    data = yf.download(symbol, period=period, interval=interval, auto_adjust=True,
                       progress=False, threads=False)
    if data is None or data.empty:
        return pd.DataFrame()
    # yfinance can return a column MultiIndex even for a single ticker.
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    return data.dropna(subset=["Close"]).copy()

def simple_rsi(close, window=14):
    diffs = close.diff()
    up = diffs.clip(lower=0).ewm(alpha=1/window, adjust=False).mean()
    down = (-diffs.clip(upper=0)).ewm(alpha=1/window, adjust=False).mean()
    rs = up / down.replace(0, float("nan"))
    return 100 - 100 / (1 + rs)

def money(value):
    return round(float(value), 3) if pd.notna(value) and math.isfinite(float(value)) else None

if section in ("Global Overview", "Minervini Investing"):
    st.subheader("🏆 Daily trend research")
    st.caption("Daily candles; averages represent trading sessions, not calendar days. A complete Minervini analysis also requires other checks, including relative strength and fundamentals.")
    entries = []
    for sym in selected:
        try:
            df = load_data(sym, "2y", "1d")
            if len(df) < 220:
                entries.append({"Ticker": sym, "Company": STOCKS.get(sym,(sym,"",""))[0], "Status": "Insufficient history"})
                continue
            close = df["Close"].astype(float)
            ma50, ma150, ma200 = (close.rolling(n).mean().iloc[-1] for n in [50, 150, 200])
            last=float(close.iloc[-1]); high=float(df["High"].tail(252).max()); low=float(df["Low"].tail(252).min())
            # Seven explicitly stated checks; no universal buy/sell conclusions.
            tests = [last>ma50, last>ma150, last>ma200, ma50>ma150, ma150>ma200,
                     ma200>float(close.rolling(200).mean().iloc[-21]), last>=0.75*high]
            score=sum(tests)
            status = "Strong trend watch" if score==7 else ("Mixed trend" if score>=4 else "Weak trend watch")
            entries.append({"Ticker":sym,"Company":STOCKS.get(sym,(sym,"",""))[0],
                "Market":STOCKS.get(sym,("","Other",""))[1],"Date":str(df.index[-1].date()),
                "Close":money(last),"MA50":money(ma50),"MA150":money(ma150),"MA200":money(ma200),
                "52w high":money(high),"52w low":money(low),"Checks / 7":score,"Status":status})
        except Exception:
            entries.append({"Ticker":sym,"Company":STOCKS.get(sym,(sym,"",""))[0],"Status":"Data unavailable"})
    if entries:
        table=pd.DataFrame(entries)
        st.dataframe(table, use_container_width=True, hide_index=True)
        st.caption("Entry research: look for a confirmed breakout or constructive pullback with volume. Exit-risk research: failed breakout, break of support or weakening trend. These are scenarios, not orders.")
    else:
        st.info("Select at least one symbol.")
    if selected:
        detail=st.selectbox("Inspect asset chart", selected)
        try:
            hist=load_data(detail,"2y","1d")
            if not hist.empty:
                view=pd.DataFrame({"Close":hist["Close"],"MA50":hist["Close"].rolling(50).mean(),"MA200":hist["Close"].rolling(200).mean()})
                st.line_chart(view.tail(252))
                st.caption(f"Last daily candle: {hist.index[-1]}. Check your exchange's trading hours and quoted currency.")
            else: st.info("No chart data returned for this symbol.")
        except Exception: st.error("Chart unavailable. Try another ticker or again later.")

else:
    st.subheader("⚡ Day Trading research")
    st.info("Intraday feeds can be delayed and may lack full exchange coverage. Nothing here places trades or connects to IBKR.")
    span=st.selectbox("Chart interval", ["5m", "15m", "30m", "60m"], index=0)
    period="5d" if span=="5m" else "1mo"
    records=[]
    intraday={}
    for sym in selected:
        try:
            df=load_data(sym,period,span)
            if len(df)<35:
                records.append({"Ticker":sym,"Status":"Insufficient intraday data"}); continue
            intraday[sym]=df
            cl=df["Close"].astype(float); last=float(cl.iloc[-1]);e9=float(cl.ewm(span=9,adjust=False).mean().iloc[-1]);e20=float(cl.ewm(span=20,adjust=False).mean().iloc[-1])
            rsi=float(simple_rsi(cl).iloc[-1]);
            # The typical-price cumulative VWAP here is an approximation for the latest UTC date,
            # not an exchange-session-adjusted VWAP or a validated execution benchmark.
            latest_day=df.index[-1].date()
            today_bars=df[["High","Low","Close","Volume"]][[x.date()==latest_day for x in df.index]]
            vol=today_bars["Volume"].astype(float);typ=(today_bars["High"]+today_bars["Low"]+today_bars["Close"])/3
            vwap=float((typ*vol).sum()/vol.sum()) if vol.sum()>0 else float("nan")
            bullish=last>e9>e20 and pd.notna(vwap) and last>vwap and 50<=rsi<70
            bearish=last<e9<e20 and pd.notna(vwap) and last<vwap and rsi<50
            status="Bullish watch" if bullish else ("Bearish watch" if bearish else "Mixed / wait")
            records.append({"Ticker":sym,"Last bar":str(df.index[-1]),"Close":money(last),"EMA9":money(e9),"EMA20":money(e20),"Approx. VWAP":money(vwap),"RSI14":money(rsi),"Status":status})
        except Exception:
            records.append({"Ticker":sym,"Status":"Data unavailable"})
    if records: st.dataframe(pd.DataFrame(records),hide_index=True,use_container_width=True)
    if intraday:
        detail=st.selectbox("Inspect intraday chart",list(intraday))
        df=intraday[detail]
        st.line_chart(pd.DataFrame({"Close":df["Close"],"EMA9":df["Close"].ewm(span=9,adjust=False).mean(),"EMA20":df["Close"].ewm(span=20,adjust=False).mean()}))
    st.caption("Entry research: consider confirmation above current levels and the spread. Exit-risk research: failure beneath EMA20 or support. VWAP is approximate and resets by data-source date, not independently verified session boundaries.")

st.divider()
with st.expander("Paper trade risk calculator (long positions only)"):
    a,b,c=st.columns(3)
    capital=a.number_input("Hypothetical capital",min_value=0.0,value=0.0,step=100.0)
    risk_pct=b.number_input("Maximum risk (%)",min_value=0.0,max_value=100.0,value=0.5,step=0.1)
    entry=c.number_input("Hypothetical entry price",min_value=0.0,value=0.0)
    d,e,f=st.columns(3)
    stop=d.number_input("Hypothetical stop price",min_value=0.0,value=0.0)
    target=e.number_input("Hypothetical target price",min_value=0.0,value=0.0)
    fee=f.number_input("Estimated round-trip fee + slippage per share",min_value=0.0,value=0.0)
    if capital>0 and entry>stop>0 and target>entry and risk_pct>0:
        per_share=entry-stop+fee
        units=max(0,min(math.floor(capital/entry),math.floor(capital*risk_pct/100/per_share)))
        expected_gain=units*(target-entry-fee)
        st.write(f"Risk budget: {capital*risk_pct/100:,.2f} | Whole shares: {units} | Estimated planned loss: {units*per_share:,.2f} | Estimated outcome at target: {expected_gain:,.2f} (all figures in the entered quote currency)")
        st.caption("Gap losses, currency conversion, taxes and unexpected costs are not modelled.")
    else:
        st.info("Enter capital, entry, stop below entry, and target above entry to calculate a hypothetical trade.")

with st.expander("Paper trading journal (session only)"):
    if "paper_trades" not in st.session_state:
        st.session_state.paper_trades = []
    with st.form("journal_entry", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        ticker = c1.text_input("Symbol").strip().upper()
        side = c2.selectbox("Practice side", ["Long", "Short"])
        traded_on = c3.date_input("Practice date")
        c4, c5, c6 = st.columns(3)
        entry_price = c4.number_input("Entry", min_value=0.0, value=0.0, key="journal_entry_price")
        exit_price = c5.number_input("Exit", min_value=0.0, value=0.0, key="journal_exit_price")
        quantity = c6.number_input("Units", min_value=0, value=0, step=1)
        fee_total = st.number_input("Total practice costs", min_value=0.0, value=0.0)
        reason = st.text_input("Why did you consider this trade?")
        save = st.form_submit_button("Add paper trade")
    if save:
        if ticker and entry_price > 0 and exit_price > 0 and quantity > 0:
            gross = (exit_price - entry_price) * quantity * (1 if side == "Long" else -1)
            st.session_state.paper_trades.append({
                "Date": str(traded_on), "Symbol": ticker, "Side": side, "Entry": entry_price,
                "Exit": exit_price, "Units": quantity, "Costs": fee_total,
                "Result in quote currency": round(gross - fee_total, 2), "Reason": reason
            })
            st.success("Practice trade added. Download the CSV to keep a permanent copy.")
        else:
            st.warning("Enter a symbol, positive entry and exit prices, and at least one unit.")
    if st.session_state.paper_trades:
        journal_df = pd.DataFrame(st.session_state.paper_trades)
        st.dataframe(journal_df, hide_index=True, use_container_width=True)
        st.download_button("Download practice journal CSV", journal_df.to_csv(index=False).encode("utf-8"),
                           "semra_paper_trading_journal.csv", "text/csv")
    else:
        st.caption("There are no practice trades yet. Entries are not saved when your session ends unless you download the CSV.")
