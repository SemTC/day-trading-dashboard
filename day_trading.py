import math
from datetime import date
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
import yfinance as yf


st.markdown("""<style>
.block-container{padding-top:1.4rem}div[data-testid="stMetric"]{background:#f0f4fa;border:1px solid #dbe4ee;border-radius:12px;padding:12px}
.tag{display:inline-block;padding:6px 12px;border-radius:12px;font-weight:700;margin:3px}
.bull{background:#d5f7e7;color:#075c37}.bear{background:#ffe0e0;color:#8e1717}.wait{background:#fff1c7;color:#705000}.none{background:#e6eaf0;color:#344054}
</style>""",unsafe_allow_html=True)
st.header("⚡ Day Trading")
st.caption("One cross-market watchlist • coloured technical checks • paper trading only")
st.warning("Not a live trading platform. Quotes may be delayed, partial or unavailable; colours are observations, NOT instructions to buy or sell. Trading can cause serious losses.")

GROUPS={
 "US Technology & AI":"NVDA AAPL MSFT AMD AVGO MU PLTR TSLA META GOOGL AMZN ORCL CRM SMCI INTC QCOM ARM DELL SNOW NET CRWD PANW DDOG MDB SHOP COIN HOOD UBER ABNB",
 "US Healthcare & Consumer":"LLY UNH JNJ ABBV PFE MRK TMO REGN AMGN GILD ISRG COST WMT TGT NKE MCD SBUX DIS NFLX KO PG",
 "US Financials & ETFs":"JPM BAC GS MS V C MA SQ PYPL SPY QQQ IWM DIA XLK XLF XLE XBI SOXX",
 "UK":"AZN.L SHEL.L HSBA.L BP.L ULVR.L GSK.L RR.L BARC.L LLOY.L DGE.L",
 "EU · Germany":"SAP.DE SIE.DE ALV.DE DTE.DE BMW.DE MBG.DE BAS.DE ADS.DE IFX.DE RWE.DE DB1.DE",
 "EU · France":"MC.PA OR.PA AIR.PA TTE.PA SAN.PA SU.PA BNP.PA ACA.PA CAP.PA DG.PA RMS.PA CS.PA",
 "EU · Netherlands & Belgium":"ASML.AS ADYEN.AS INGA.AS PHIA.AS HEIA.AS WKL.AS ASM.AS BESI.AS UCB.BR ABI.BR KBC.BR",
 "EU · Italy & Spain":"ENI.MI ENEL.MI ISP.MI UCG.MI G.MI LDO.MI STLAM.MI ITX.MC SAN.MC BBVA.MC IBE.MC TEF.MC FER.MC",
 "EU · Nordics":"NOVO-B.CO DSV.CO MAERSK-B.CO VWS.CO ORSTED.CO VOLV-B.ST ERIC-B.ST ATCO-A.ST SAND.ST NOKIA.HE KNEBV.HE",

 "Europe · Switzerland":"NESN.SW NOVN.SW ROG.SW UBSG.SW ZURN.SW ABBN.SW GIVN.SW",
 "Europe · Norway":"EQNR.OL DNB.OL NHY.OL YAR.OL MOWI.OL",
 "Europe · Austria and Poland":"EBS.VI OMV.VI VER.VI PKO.WA PZU.WA",
 "Asia · Japan":"7203.T 6758.T 9984.T 6861.T 8035.T 7974.T",
 "Asia · Hong Kong":"0700.HK 9988.HK 3690.HK 1299.HK",
 "Asia · India":"RELIANCE.NS TCS.NS INFY.NS HDFCBANK.NS",
 "Asia · Singapore":"D05.SI O39.SI U11.SI",
 "Oceania · Australia":"BHP.AX CBA.AX CSL.AX WBC.AX RIO.AX",
 "Americas · Canada and Brazil":"SHOP.TO RY.TO TD.TO ENB.TO PETR4.SA VALE3.SA ITUB4.SA",
 "Africa · South Africa":"NPN.JO SOL.JO AGL.JO",
 "Crypto":"BTC-USD ETH-USD SOL-USD XRP-USD ADA-USD DOGE-USD AVAX-USD LINK-USD"
}
DEFAULTS={name:vals.split() for name,vals in GROUPS.items()}
PERIOD={'1m':'5d','5m':'5d','15m':'5d','30m':'1mo','60m':'1mo'}

def tz_for(sym):
 if '-USD' in sym:return 'UTC',None,None
 if sym.endswith('.L'):return 'Europe/London','08:00','16:30'
 if sym.endswith(('.DE','.PA','.AS','.MI','.BR','.MC')):return 'Europe/Amsterdam','09:00','17:30'
 if sym.endswith('.CO'):return 'Europe/Copenhagen','09:00','17:00'
 if sym.endswith('.ST'):return 'Europe/Stockholm','09:00','17:30'
 if sym.endswith('.HE'):return 'Europe/Helsinki','10:00','18:30'
 if sym.endswith('.SW'):return 'Europe/Zurich','09:00','17:30'
 if sym.endswith('.OL'):return 'Europe/Oslo','09:00','16:30'
 if sym.endswith('.VI'):return 'Europe/Vienna','09:00','17:30'
 if sym.endswith('.WA'):return 'Europe/Warsaw','09:00','17:00'
 if sym.endswith('.T'):return 'Asia/Tokyo','09:00','15:30'
 if sym.endswith('.HK'):return 'Asia/Hong_Kong','09:30','16:00'
 if sym.endswith('.NS'):return 'Asia/Kolkata','09:15','15:30'
 if sym.endswith('.SI'):return 'Asia/Singapore','09:00','17:00'
 if sym.endswith('.AX'):return 'Australia/Sydney','10:00','16:00'
 if sym.endswith('.TO'):return 'America/Toronto','09:30','16:00'
 if sym.endswith('.SA'):return 'America/Sao_Paulo','10:00','17:00'
 if sym.endswith('.JO'):return 'Africa/Johannesburg','09:00','17:00'
 return 'America/New_York','09:30','16:00'

@st.cache_data(ttl=180,show_spinner=False)
def prices(sym,interval):
 d=yf.Ticker(sym).history(period=PERIOD[interval],interval=interval,auto_adjust=False,prepost=False)
 required=['Open','High','Low','Close','Volume']
 if d is None or d.empty or not set(required).issubset(d.columns) or d.index.tz is None:return pd.DataFrame()
 return d[required].dropna(subset=required[:4]).sort_index().loc[lambda a:~a.index.duplicated(keep='last')]

def analyse(raw,sym):
 if raw.empty:return raw,{}
 tz,start,end=tz_for(sym)
 d=raw.copy();d.index=d.index.tz_convert(ZoneInfo(tz))
 if start:d=d.between_time(start,end,inclusive='left')
 if len(d)<25:return d,{}
 d['EMA9']=d.Close.ewm(span=9,adjust=False).mean()
 d['EMA20']=d.Close.ewm(span=20,adjust=False).mean()
 vol=d.Volume.clip(lower=0).fillna(0)
 session=pd.Series(d.index.date,index=d.index)
 total=vol.groupby(session).cumsum();d['VWAP']=((d.High+d.Low+d.Close)/3*vol).groupby(session).cumsum()/total.replace(0,np.nan)
 diff=d.Close.diff();gain=diff.clip(lower=0).ewm(alpha=1/14,adjust=False,min_periods=14).mean();loss=(-diff.clip(upper=0)).ewm(alpha=1/14,adjust=False,min_periods=14).mean()
 rs=gain/loss.replace(0,np.nan);d['RSI']=100-100/(1+rs)
 tr=pd.concat([(d.High-d.Low),(d.High-d.Close.shift()).abs(),(d.Low-d.Close.shift()).abs()],axis=1).max(axis=1)
 d['ATR']=tr.ewm(alpha=1/14,adjust=False,min_periods=14).mean()
 d['RelVol']=vol/vol.shift().rolling(20,min_periods=20).mean().replace(0,np.nan)
 last=d.iloc[-1];close=last.Close
 # Four observable conditions; no empirical win rate or forecast implied.
 above_vwap=pd.notna(last.VWAP) and close>last.VWAP
 below_vwap=pd.notna(last.VWAP) and close<last.VWAP
 ema_up=last.EMA9>last.EMA20;ema_down=last.EMA9<last.EMA20
 rsi_up=pd.notna(last.RSI) and 50<=last.RSI<=70
 rsi_down=pd.notna(last.RSI) and 30<=last.RSI<50
 vol_ok=pd.notna(last.RelVol) and last.RelVol>=1.2
 bull=int(above_vwap)+int(ema_up)+int(rsi_up)+int(vol_ok)
 bear=int(below_vwap)+int(ema_down)+int(rsi_down)+int(vol_ok)
 if bull>=3 and bull>bear:signal='Watch bullish';kind='bull';score=bull
 elif bear>=3 and bear>bull:signal='Watch bearish';kind='bear';score=bear
 elif bull==2 or bear==2:signal='Developing / wait';kind='wait';score=max(bull,bear)
 else:signal='No clear setup';kind='none';score=max(bull,bear)
 current=d.loc[session==session.iloc[-1]]
 opening_high=opening_low=None
 if start and len(current)>=3:
  first=current.iloc[:3];opening_high=float(first.High.max());opening_low=float(first.Low.min())
 # Previous session levels, not estimated if unavailable.
 prior=d.loc[session!=session.iloc[-1]]
 prevday=prior.loc[pd.Series(prior.index.date,index=prior.index)==prior.index[-1].date()] if not prior.empty else pd.DataFrame()
 high=float(prevday.High.max()) if not prevday.empty else None
 low=float(prevday.Low.min()) if not prevday.empty else None
 info=dict(last=float(close),vwap=number(last.VWAP),rsi=number(last.RSI),atr=number(last.ATR),relvol=number(last.RelVol),
 ema9=float(last.EMA9),ema20=float(last.EMA20),signal=signal,kind=kind,score=score,bull=bull,bear=bear,high=high,low=low,
 opening_high=opening_high,opening_low=opening_low,timestamp=str(d.index[-1]),zone=tz,bars=len(d),above_vwap=above_vwap,ema_up=ema_up,volume_ok=vol_ok)
 return d,info

def number(v):return float(v) if pd.notna(v) and np.isfinite(v) else None

def f(v):return 'N/A' if v is None else (f'{v:,.4f}' if abs(v)<1 else f'{v:,.2f}')

def badge(info):
 return f'<span class="tag {info["kind"]}">{info["signal"]} · {info["score"]}/4</span>'

with st.sidebar:
 st.header('Market universe')
 group=st.multiselect('Show these groups',list(GROUPS),default=['US Technology & AI','UK','EU · Germany','EU · France','EU · Netherlands & Belgium','EU · Italy & Spain','EU · Nordics','Crypto'])
 custom=st.text_area('Add your own symbols, separated by commas','',help='Yahoo Finance symbols such as AAPL, SAP.DE, MC.PA, ASML.AS, ENI.MI, ITX.MC, NOVO-B.CO, BTC-USD')
 uploaded=st.file_uploader('Optional ticker CSV (Symbol column)',type='csv')
 extra=[]
 if uploaded:
  try:
   input_df=pd.read_csv(uploaded)
   if 'Symbol' not in input_df.columns:st.error('CSV needs a Symbol column.')
   else:extra=input_df['Symbol'].dropna().astype(str).tolist()[:1000]
  except Exception:st.error('Could not read CSV.')
 symbols=list(dict.fromkeys((s.strip().upper() for s in sum([DEFAULTS[g] for g in group],[])+custom.replace('\n',',').split(',')+extra if s.strip())))
 symbols=[s for s in symbols if len(s)<=25 and all(c.isalnum() or c in '.^=-' for c in s)]
 interval=st.selectbox('Timeframe',list(PERIOD),index=1)
 scan_limit=st.slider('Maximum symbols per scan',5,40,15,5)
 if st.button('🔄 Refresh prices'):
  prices.clear();st.rerun()
 st.caption('Sample venues across regions, not the complete IBKR universe. Exchange hours are approximate; price delay and availability vary. No broker connection.')

scanner,chart,planner,journal,learn,exchanges=st.tabs(['🟢 Market scanner','📈 Detailed chart','🛡️ Trade plan','📓 Practice journal','📚 How to use','🌍 Exchange browser'])
with scanner:
 st.subheader('Compare your stocks in one place')
 st.write('Select groups on the left, add companies or import a CSV. Click a row to choose an instrument for detailed analysis; use the coloured labels to prioritise further research.')
 st.caption(f'{len(symbols)} unique symbols selected; next scan processes up to {scan_limit}. Scanning many symbols can be slow or throttled.')
 if 'scan' not in st.session_state:st.session_state.scan=None
 if st.button('🔍 Scan selected instruments',type='primary'):
  records=[]
  progress=st.progress(0)
  for i,s in enumerate(symbols[:scan_limit]):
   try:
    data,info=analyse(prices(s,interval),s)
    records.append({'Symbol':s,'Condition':info.get('signal','Data unavailable'), 'Strength':info.get('score'), 'Last price':info.get('last'),
     'VWAP':info.get('vwap'),'RSI':info.get('rsi'),'Relative volume':info.get('relvol'), 'Previous high':info.get('high'), 'Previous low':info.get('low'),
     'Latest candle':info.get('timestamp'),'Class':info.get('kind','none')})
   except Exception:records.append({'Symbol':s,'Condition':'Provider error','Strength':None,'Class':'none'})
   progress.progress((i+1)/len(symbols[:scan_limit]))
  st.session_state.scan=pd.DataFrame(records)
 result=st.session_state.scan
 if result is not None and not result.empty:
  colors={'bull':'🟢','bear':'🔴','wait':'🟠','none':'⚪'}
  result=result.copy();result['Condition']=[colors.get(k,'⚪')+' '+v for k,v in zip(result['Class'],result['Condition'])]
  result=result.sort_values('Strength',ascending=False,na_position='last')
  st.dataframe(result.drop(columns='Class'),use_container_width=True,hide_index=True,column_config={'Last price':st.column_config.NumberColumn(format='%.2f'),'VWAP':st.column_config.NumberColumn(format='%.2f'),'RSI':st.column_config.NumberColumn(format='%.1f'),'Relative volume':st.column_config.NumberColumn(format='%.2fx')})
  st.download_button('Download scanner CSV',result.drop(columns='Class').to_csv(index=False),'day_trading_scan.csv','text/csv')
  pick=st.selectbox('Open a detailed chart for',result.Symbol.tolist(),key='scanpick')
  if st.button('📈 Open selected chart'):st.session_state.selected=pick;st.success(f'{pick} selected. Open the Detailed chart tab.')
 else:st.info('Press Scan selected instruments to populate the market table. No invented prices are shown.')
 st.caption('The EU selection covers Germany, France, Netherlands, Belgium, Italy, Spain, Denmark, Sweden and Finland. The starter list is curated, not every listed company. Add tickers or upload a bigger universe to explore more; a complete live market scanner requires licensed data.')

with chart:
 selected=st.session_state.get('selected')
 options=symbols.copy()
 if selected and selected not in options:options.insert(0,selected)
 if not options:st.info('Select at least one symbol in the sidebar.')
 else:
  ticker=st.selectbox('Instrument',options,index=options.index(selected) if selected in options else 0)
  try:
   d,info=analyse(prices(ticker,interval),ticker)
   if not info:st.error('Not enough recent provider data to calculate indicators. No signal is shown.')
   else:
    st.markdown(badge(info),unsafe_allow_html=True)
    st.caption(f'Last bar: {info["timestamp"]} ({info["zone"]}); may be incomplete or delayed.')
    a,b,c,dcol,e=st.columns(5)
    a.metric('Last close',f(info['last']));b.metric('Session VWAP',f(info['vwap']));c.metric('RSI (14)',f(info['rsi']));dcol.metric('Relative volume',f(info['relvol']));e.metric('ATR (14)',f(info['atr']))
    tail=d.tail(180)
    fig=make_subplots(rows=3,cols=1,shared_xaxes=True,vertical_spacing=.035,row_heights=[.65,.18,.17])
    fig.add_trace(go.Candlestick(x=tail.index,open=tail.Open,high=tail.High,low=tail.Low,close=tail.Close,name='Candles'),row=1,col=1)
    for col,color in [('EMA9','#e6a32f'),('EMA20','#945cd6'),('VWAP','#0099ba')]:
     fig.add_trace(go.Scatter(x=tail.index,y=tail[col],mode='lines',name=col,line=dict(color=color,width=1.8)),row=1,col=1)
    for key,label,color in [('high','Previous high','#369f4e'),('low','Previous low','#c73d3d'),('opening_high','Opening high','#3f9bb8'),('opening_low','Opening low','#d5a337')]:
     if info[key] is not None:fig.add_hline(y=info[key],line_color=color,line_dash='dot',annotation_text=label,annotation_position='top left',row=1,col=1)
    fig.add_trace(go.Bar(x=tail.index,y=tail.Volume,name='Volume',marker_color=np.where(tail.Close>=tail.Open,'#1ba67d','#e16a6a')),row=2,col=1)
    fig.add_trace(go.Scatter(x=tail.index,y=tail.RSI,name='RSI 14',line_color='#725da4'),row=3,col=1)
    fig.add_hline(y=70,line_dash='dash',line_color='#d25858',row=3,col=1);fig.add_hline(y=30,line_dash='dash',line_color='#2a9f71',row=3,col=1)
    fig.update_layout(height=750,template='plotly_white',xaxis_rangeslider_visible=False,margin=dict(t=25,l=10,r=10,b=10),legend=dict(orientation='h'))
    st.plotly_chart(fig,use_container_width=True)
    st.subheader('What the colours mean')
    st.markdown('🟢 **Bullish watch:** three or more conditions align. 🔴 **Bearish watch:** three or more bearish conditions align. 🟠 **Developing:** only two conditions align. ⚪ **No clear setup:** insufficient alignment. None predicts the next price move.')
    st.write('Conditions: price relative to VWAP, 9 period versus 20 period moving average, RSI in a moderate directional band, and recent volume exceeding 1.2 times the prior 20 bars. All thresholds are configurable only by editing app.py and have **not** been validated for profitability.')
    st.info('Possible levels to review: previous session high '+f(info['high'])+'; previous session low '+f(info['low'])+'; opening range high '+f(info['opening_high'])+'; opening range low '+f(info['opening_low'])+'. These are not confirmed supports or resistances.')
  except Exception as ex:st.error('Market-data request failed; retry later. No data have been substituted.')

with planner:
 st.subheader('Risk plan before any trade')
 a,b,c=st.columns(3)
 with a:
  capital=st.number_input('Available capital',min_value=0.0,value=5000.0,step=100.0)
  max_pct=st.number_input('Maximum account risk per trade (%)',min_value=0.01,max_value=100.,value=0.5,step=0.1)
  daily_pct=st.number_input('Maximum daily loss (%)',min_value=0.01,max_value=100.,value=1.,step=0.1)
 with b:
  direction=st.selectbox('Trade direction',['Long','Short']);entry=st.number_input('Planned entry',min_value=0.0,value=100.0,step=0.1)
  stop=st.number_input('Stop price',min_value=0.0,value=99.0,step=0.1);target=st.number_input('Target price',min_value=0.0,value=102.0,step=0.1)
 with c:
  fees=st.number_input('Estimated total fees',min_value=0.0,value=0.0,step=0.5)
  slippage=st.number_input('Estimated adverse price slippage per unit',min_value=0.0,value=0.0,step=0.05)
  cap_pct=st.slider('Maximum capital allocation (%)',1,100,20)
 ok=(capital>0 and entry>0 and (stop<entry<target if direction=='Long' else target<entry<stop))
 if not ok:st.error('Use valid positive amounts. Long needs stop < entry < target. Short needs target < entry < stop.')
 else:
  max_loss=capital*max_pct/100;unit_risk=abs(entry-stop)+slippage
  size=min(math.floor(max(0,max_loss-fees)/unit_risk),math.floor(capital*cap_pct/100/entry))
  risk=size*unit_risk+fees if size else 0
  profit=size*abs(target-entry)-size*slippage-fees if size else 0
  cols=st.columns(4)
  cols[0].metric('Whole units',size);cols[1].metric('Estimated loss at stop',f(risk));cols[2].metric('Estimated gain at target',f(profit));cols[3].metric('Gain / loss',f(profit/risk) if risk else 'N/A')
  st.info('Suggested daily loss ceiling: '+f(capital*daily_pct/100)+'. Stop trading for the day if you reach your own loss limit. A stop order is not guaranteed to execute at its price.')
  if size==0:st.warning('No whole unit fits your risk and capital limits.')
  if direction=='Short':st.warning('Short selling may involve borrowing costs and theoretically unlimited losses. This calculator does not model margin rules.')
 st.caption('The starting prices above are ONLY calculator placeholders; they are not sourced stock prices or trade recommendations. Excludes taxes, spread, financing and unexpected price gaps.')

with journal:
 st.subheader('Paper trade journal')
 columns=['Date','Symbol','Side','Entry','Exit','Units','Fees','Net result','Notes']
 if 'journal' not in st.session_state:st.session_state.journal=[]
 with st.form('new_trade'):
  a,b,c=st.columns(3)
  with a:
   jd=st.date_input('Trade date',date.today());js=st.text_input('Symbol','NVDA');side=st.selectbox('Direction',['Long','Short'])
  with b:
   je=st.number_input('Actual entry',min_value=0.0,value=100.0);jx=st.number_input('Actual exit',min_value=0.0,value=101.0)
  with c:
   jqty=st.number_input('Units',min_value=1,value=1);jfees=st.number_input('Fees',min_value=0.0,value=0.0);notes=st.text_input('What did you learn?',max_chars=240)
  submit=st.form_submit_button('Add practice trade')
  if submit:
   if not js.strip() or je<=0 or jx<=0:st.error('Enter a symbol and valid prices.')
   else:
    net=round((jx-je)*jqty*(1 if side=='Long' else -1)-jfees,2)
    st.session_state.journal.append(dict(zip(columns,[str(jd),js.strip().upper(),side,je,jx,jqty,jfees,net,notes])))
    st.success('Practice trade saved in this browser session.')
 import_file=st.file_uploader('Import previous journal CSV',type='csv',key='journal_upload')
 if import_file and st.button('Load imported journal'):
  try:
   uploaded_df=pd.read_csv(import_file)
   if list(uploaded_df.columns)!=columns or len(uploaded_df)>1000:raise ValueError('Expected the exported journal columns and at most 1,000 rows.')
   st.session_state.journal=uploaded_df.to_dict('records');st.success('Journal imported. Review figures for accuracy.')
  except Exception as ex:st.error('Invalid journal: '+str(ex))
 frame=pd.DataFrame(st.session_state.journal,columns=columns)
 if not frame.empty:
  pnl=pd.to_numeric(frame['Net result'],errors='coerce')
  a,b,c=st.columns(3);a.metric('Recorded trades',len(frame));b.metric('Paper net P/L',f(pnl.sum()));c.metric('Positive outcomes',f((pnl>0).sum()/len(pnl)*100)+'%')
  st.dataframe(frame,hide_index=True,use_container_width=True)
 st.download_button('Download journal CSV',frame.to_csv(index=False).encode(),'semra_paper_trades.csv','text/csv')
 if st.button('Clear journal'):st.session_state.journal=[];st.rerun()
 st.caption('Journal exists only during the Streamlit session unless exported. Do not enter private financial account details.')

with learn:
 st.subheader('Routine for a trading session')
 st.checkbox('Confirm whether the relevant exchange is open and the quote timestamp is current')
 st.checkbox('Review market, company and economic news on a trusted separate source')
 st.checkbox('Check liquidity, spread, earnings events and unusual market volatility')
 st.checkbox('Compare the scanner with higher timeframe context and manually validate chart levels')
 st.checkbox('Choose planned entry, stop, target and a strict loss ceiling before trading')
 st.checkbox('Practise in a simulated account; journal both good and poor decisions')
 st.write('**Limitations:** Yahoo Finance is not a licensed professional live trading feed. No guaranteed all-market coverage, no live news, no broker connection or order execution, no alerts, no backtested edge and no automatic buy/sell. Market opening ranges are simplified and can be incomplete during partial sessions or holidays.')
 st.markdown('Read the [FINRA day trading risk disclosure](https://www.finra.org/rules-guidance/rulebooks/finra-rules/2270). Do not use money needed for household expenses.')

with exchanges:
 st.subheader("Browse example exchanges and their listed instruments")
 st.info("This local catalogue contains examples of stocks from multiple regions. It is not the full list of shares available on Interactive Brokers (IBKR), and a Yahoo Finance ticker is not necessarily an IBKR contract identifier.")
 chosen=st.multiselect("Choose markets or groups",list(GROUPS),default=["EU · Germany","EU · France","Europe · Switzerland"],key="universe_groups")
 catalogue=pd.DataFrame([{"Group / market":group,"Yahoo Finance ticker":ticker} for group in chosen for ticker in DEFAULTS[group]])
 search=st.text_input("Search ticker",key="universe_search").strip().upper()
 if search and not catalogue.empty:catalogue=catalogue[catalogue["Yahoo Finance ticker"].str.contains(search,regex=False)]
 st.metric("Matching example listings",len(catalogue))
 st.dataframe(catalogue,use_container_width=True,hide_index=True)
 st.download_button("Export sample symbols CSV",catalogue.rename(columns={"Yahoo Finance ticker":"Symbol"}).to_csv(index=False),"example_market_universe.csv","text/csv")
 st.markdown("**For comprehensive IBKR access:** you would need a properly authenticated IBKR account or API connection, access to its contract search and reference data, and relevant market-data subscriptions. The available products depend on your account, permissions, exchange rules and jurisdiction. This application does not access your brokerage account or trade on your behalf.")
 st.caption("Exchange suffixes are provider conventions, not an exchange coverage guarantee. Delistings, secondary listings, holiday schedules and data permissions may cause errors. Use the optional CSV uploader to bring your own exported symbol list; no private account credentials are required.")
