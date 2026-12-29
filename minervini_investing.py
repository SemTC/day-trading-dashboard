import math
import pandas as pd
import numpy as np
import streamlit as st
import yfinance as yf
import plotly.graph_objects as go

st.header("🏆 Minervini Investing")
st.caption("Position and swing trading research. Inspired by trend-template concepts, not an authorised or exact recreation of any author's method.")
st.warning("Educational screening only. A score does not predict investment returns. Verify quotes, corporate actions and company fundamentals independently.")

MIN = {
"US growth and technology":"NVDA AAPL MSFT META AMZN GOOGL AMD AVGO PLTR CRWD PANW NOW ANET UBER TSLA",
"US healthcare and consumer":"LLY ISRG VRTX REGN NFLX COST WMT AMGN UNH SBUX",
"UK":"AZN.L SHEL.L HSBA.L ULVR.L GSK.L RR.L",
"EU Germany and France":"SAP.DE SIE.DE IFX.DE ALV.DE MC.PA OR.PA AIR.PA RMS.PA SAN.PA",
"EU Netherlands, Italy and Spain":"ASML.AS ASM.AS ADYEN.AS ENI.MI ENEL.MI UCG.MI ITX.MC IBE.MC",
"Nordics and Switzerland":"NOVO-B.CO VOLV-B.ST ERIC-B.ST NOKIA.HE NOVN.SW ROG.SW UBSG.SW"
}
@st.cache_data(ttl=3600,show_spinner=False)
def daily_price(sym):
    data=yf.Ticker(sym).history(period="2y",interval="1d",auto_adjust=True)
    if data is None or data.empty or not {"Close","High","Low","Volume"}.issubset(data.columns):
        return pd.DataFrame()
    d=data[["Close","High","Low","Volume"]].dropna(subset=["Close","High","Low"]).sort_index()
    return d.loc[~d.index.duplicated(keep="last")]

def trend_template(data):
    d=data.copy()
    if len(d)<260:return d,{},[]
    s=d.Close
    d["MA50"]=s.rolling(50).mean()
    d["MA150"]=s.rolling(150).mean()
    d["MA200"]=s.rolling(200).mean()
    current=s.iloc[-1];ma50=d.MA50.iloc[-1];ma150=d.MA150.iloc[-1];ma200=d.MA200.iloc[-1]
    high52=float(d.High.tail(252).max());low52=float(d.Low.tail(252).min())
    # Price above 50/150/200; 150 above 200; 200 rising; 50 above 150/200;
    # price 30% above 52-week low; within 25% of 52-week high.
    items=[("Price > MA150 and MA200",bool(current>ma150 and current>ma200)),
           ("MA150 > MA200",bool(ma150>ma200)),
           ("MA200 rising versus 20 sessions ago",bool(ma200>d.MA200.iloc[-21])),
           ("MA50 > MA150 and MA200",bool(ma50>ma150 and ma50>ma200)),
           ("Price > MA50",bool(current>ma50)),
           ("Price ≥ 30% above 52-week low",bool(current>=1.3*low52)),
           ("Price within 25% of 52-week high",bool(current>=0.75*high52))]
    score=sum(v for _,v in items)
    return d,dict(close=float(current),score=score,high52=high52,low52=low52,ma50=float(ma50),ma150=float(ma150),ma200=float(ma200),timestamp=str(d.index[-1]),distance_high_pct=float((high52-current)/high52*100) if high52 else None),items

with st.sidebar:
    st.subheader("Investing universe")
    groups=st.multiselect("Choose investing groups",list(MIN),default=["US growth and technology","EU Germany and France"],key="m_groups")
    custom=st.text_area("Add investing tickers",key="m_custom",help="Use provider tickers such as ASML.AS, NOVN.SW or AAPL")
    manual=[v.strip().upper() for v in custom.replace("\n",",").split(",") if v.strip()]
    tickers=list(dict.fromkeys(sum([MIN[g].split() for g in groups],[])+manual))
    tickers=[x for x in tickers if len(x)<=25 and all(c.isalnum() or c in ".-=^" for c in x)]
    max_scan=st.slider("Investing scan size",5,30,10,key="m_limit")

one,two,three=st.tabs(["📋 Trend-template scanner","📈 Company deep dive","📖 Method and checklist"])
with one:
    st.write("Compare selected shares against seven transparent price-trend checks. Rank by checks passed, not by expected return.")
    if st.button("Screen investing universe",type="primary"):
        records=[]
        for sym in tickers[:max_scan]:
            try:
                _,info,_=trend_template(daily_price(sym))
                records.append({"Symbol":sym,"Checks (of 7)":info.get("score"),"Last close":info.get("close"),"52-week high":info.get("high52"),"52-week low":info.get("low52"),"Distance from high (%)":info.get("distance_high_pct"),"Last bar":info.get("timestamp"),"Status":"🟢 Trend aligned" if info.get("score")==7 else "🟠 Mixed trend" if info.get("score",0)>=4 else "⚪ Not aligned" if info else "Data unavailable"})
            except Exception:
                records.append({"Symbol":sym,"Checks (of 7)":None,"Status":"Feed error"})
        st.session_state['minervini_scan']=pd.DataFrame(records)
    result=st.session_state.get('minervini_scan')
    if result is not None and not result.empty:
        st.dataframe(result.sort_values('Checks (of 7)',ascending=False,na_position='last'),hide_index=True,use_container_width=True)
        st.download_button("Download investing screen",result.to_csv(index=False).encode(),"investing_screen.csv","text/csv")
    st.caption("Not an exchange-wide screener. Data free-feed restrictions apply. Screening omits fundamentals, relative strength versus a benchmark and discretionary VCP pattern judgement.")
with two:
    if not tickers:st.info("Select at least one group or enter a ticker.")
    else:
        sym=st.selectbox("Company to inspect",tickers,key="m_selected")
        if st.button("Refresh investing quotes"):
            daily_price.clear();st.rerun()
        try:
            d,info,checks=trend_template(daily_price(sym))
            if not info:st.info("Insufficient daily history (at least 260 sessions required) or provider data unavailable.")
            else:
                a,b,c,dcol=st.columns(4)
                a.metric("Latest daily close",f"{info['close']:,.2f}")
                b.metric("Trend checks",f"{info['score']}/7")
                c.metric("52-week high",f"{info['high52']:,.2f}")
                dcol.metric("% below high",f"{info['distance_high_pct']:.1f}%")
                plot=go.Figure()
                for column,color in [("Close","#253858"),("MA50","#f0a230"),("MA150","#9171cf"),("MA200","#1a9abc")]:
                    plot.add_trace(go.Scatter(x=d.index,y=d[column],name=column,mode="lines",line=dict(color=color,width=2)))
                plot.update_layout(template="plotly_white",height=460,title=f"{sym}: daily price and moving averages")
                st.plotly_chart(plot,use_container_width=True)
                st.caption(f"Latest provider bar: {info['timestamp']}; adjusted historical price. Market data may be delayed.")
                for label,passed in checks:
                    st.write(("🟢 " if passed else "⚪ ")+label)
                st.info("A textbook-style trend template is only one screen. Relative-strength ranking, earnings, sales, liquidity, institutional demand, base quality and event risks need independent review.")
        except Exception:st.error("Market data unavailable. No results were invented.")
with three:
    st.subheader("Before considering a position")
    st.markdown("""1. Confirm the trend on daily and weekly charts and review the price base and breakout quality.  
2. Check earnings and sales growth, upcoming announcements, volatility and sector strength.  
3. Compare relative strength against an appropriate benchmark; this dashboard does not calculate an authoritative Minervini relative-strength score.  
4. Write a trade thesis, invalidation level and maximum risk before buying.  
5. Review position sizing and protect capital; there is no assurance of profitability.""")
    st.caption("The seven checks are a simplified implementation for educational review and are not the full Minervini eight-point specification.")
