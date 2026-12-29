"""Global Market Desk v3. Research-only multi-section Streamlit application."""
import math
import pandas as pd
import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from analytics import indicators, classify, minervini_checks, finite

st.set_page_config(page_title='Global Market Desk',page_icon='📈',layout='wide')
PRIMARY={'NVDA':('NVIDIA','US','USD','AI / Semiconductors'),
'MSFT':('Microsoft','US','USD','AI / Software'),'AAPL':('Apple','US','USD','Consumer'),
'AMD':('AMD','US','USD','Semiconductors'),'PLTR':('Palantir','US','USD','AI'),
'CRWD':('CrowdStrike','US','USD','Cybersecurity'),'PANW':('Palo Alto Networks','US','USD','Cybersecurity'),
'TSLA':('Tesla','US','USD','Consumer'),'AMZN':('Amazon','US','USD','Retail / Cloud'),
'LLY':('Eli Lilly','US','USD','Pharmaceuticals'),'JPM':('JPMorgan','US','USD','Finance'),
'ASML.AS':('ASML','Netherlands','EUR','Semiconductors'),'SAP.DE':('SAP','Germany','EUR','Software'),
'SIE.DE':('Siemens','Germany','EUR','Industrials'),'MC.PA':('LVMH','France','EUR','Consumer'),
'AIR.PA':('Airbus','France','EUR','Industrials'),'ADYEN.AS':('Adyen','Netherlands','EUR','Finance'),
'OR.PA':("L'Oréal",'France','EUR','Consumer'),'ENI.MI':('Eni','Italy','EUR','Energy'),
'ITX.MC':('Inditex','Spain','EUR','Consumer'),'NOVO-B.CO':('Novo Nordisk','Denmark','DKK','Pharmaceuticals'),
'AZN.L':('AstraZeneca','UK','GBp','Pharmaceuticals'),'SHEL.L':('Shell','UK','GBp','Energy'),
'NESN.SW':('Nestlé','Switzerland','CHF','Consumer'),'NOVN.SW':('Novartis','Switzerland','CHF','Pharmaceuticals'),
'7203.T':('Toyota','Japan','JPY','Consumer'),'SHOP.TO':('Shopify','Canada','CAD','Technology'),
'BHP.AX':('BHP','Australia','AUD','Materials'),'BTC-USD':('Bitcoin','Crypto','USD','Crypto'),
'ETH-USD':('Ethereum','Crypto','USD','Crypto')}

@st.cache_data(ttl=900,show_spinner=False)
def fetch(symbol,period,interval):
    data=yf.download(symbol,period=period,interval=interval,auto_adjust=True,progress=False,threads=False)
    return indicators(data,intraday=interval!='1d')

def line(fig,x,y,name,color,dash=None):
    fig.add_trace(go.Scatter(x=x,y=y,name=name,line=dict(color=color,width=1.6,dash=dash or 'solid')),row=1,col=1)

def chart(df,intraday):
    last=df.tail(200 if not intraday else 180)
    fig=make_subplots(rows=3,cols=1,shared_xaxes=True,vertical_spacing=.04,
        row_heights=[.65,.18,.17],subplot_titles=('Price, trend and levels','Volume','RSI and MACD momentum'))
    fig.add_trace(go.Candlestick(x=last.index,open=last.Open,high=last.High,low=last.Low,close=last.Close,name='Candles'),row=1,col=1)
    for k,color in [('EMA9','#05a3a3'),('EMA20','#e89a18'),('SMA50','#387ad0'),('SMA200','#9c62d3')]:
        if k!='SMA200' or not intraday: line(fig,last.index,last[k],k,color)
    su=finite(df.iloc[-1],'Support_20');re=finite(df.iloc[-1],'Resistance_20')
    if su is not None:fig.add_hline(y=su,line_color='#259458',line_dash='dot',annotation_text='Previous 20-bar support',row=1,col=1)
    if re is not None:fig.add_hline(y=re,line_color='#cf4c48',line_dash='dot',annotation_text='Previous 20-bar resistance',row=1,col=1)
    if intraday:line(fig,last.index,last.VWAP,'Session VWAP','#784b9e')
    colors=['#31906c' if c>=o else '#c95656' for o,c in zip(last.Open,last.Close)]
    fig.add_trace(go.Bar(x=last.index,y=last.Volume,marker_color=colors,name='Volume'),row=2,col=1)
    fig.add_trace(go.Scatter(x=last.index,y=last.RSI14,name='RSI 14',line=dict(color='#2258a1')),row=3,col=1)
    fig.add_trace(go.Scatter(x=last.index,y=last.MACD_hist,name='MACD histogram',line=dict(color='#da903e'),visible='legendonly'),row=3,col=1)
    fig.add_hline(y=70,line_dash='dot',line_color='#bc6060',row=3,col=1)
    fig.add_hline(y=30,line_dash='dot',line_color='#5d997f',row=3,col=1)
    fig.update_layout(height=730,template='plotly_white',xaxis_rangeslider_visible=False,
                      legend=dict(orientation='h',y=1.08),margin=dict(l=20,r=20,t=80,b=20))
    return fig

def fmt(n):return f'{n:,.2f}' if n is not None and math.isfinite(n) else 'Unavailable'

st.title('📈 Global Market Desk')
st.caption('Global scanner first • Minervini Investing • Day Trading • Technical explanations and level-based research')
st.warning('Research only. Quotes may be delayed, missing or misidentified. A bullish/bearish colour explains technical alignment, not future direction or a buy/sell order. No IBKR connection or account trading.')
if 'added' not in st.session_state:st.session_state.added=[]
with st.sidebar:
    page=st.radio('Section',['🌍 Global Overview','🏆 Minervini Investing','⚡ Day Trading','🎯 Risk and Paper Journal'])
    symbol=st.text_input('Add a stock or crypto ticker').upper().strip()
    if st.button('Add ticker'):
        if symbol and all(ch.isalnum() or ch in '-._^=' for ch in symbol) and len(symbol)<22:
            if symbol not in PRIMARY and symbol not in st.session_state.added:st.session_state.added.append(symbol);st.success('Added for this session')
        else:st.error('Enter a valid ticker, for example ASML.AS')
    st.caption('New symbols are only stored during this browser session.')
    if st.button('Refresh available market data'):
        fetch.clear();st.rerun()

universe={**PRIMARY,**{t:(t,'Other','Verify','Custom') for t in st.session_state.added}}
if page=='🌍 Global Overview':
    st.subheader('International watchlist')
    regions=sorted({x[1] for x in universe.values()})
    selected_regions=st.multiselect('Filter market or region',regions,default=regions)
    display=[k for k,v in universe.items() if v[1] in selected_regions]
    st.dataframe(pd.DataFrame([{'Ticker':s,'Company':universe[s][0],'Region':universe[s][1],
                   'Indicative quote currency':universe[s][2],'Theme':universe[s][3]} for s in display]),
            use_container_width=True,hide_index=True)
    st.caption('Full watchlist above does not require an internet price feed. UK quotations can be in pence (GBp), not pounds. Verify each instrument with its market.')
else:display=list(universe)
section_day=page=='⚡ Day Trading'
if page!='🎯 Risk and Paper Journal':
    if section_day:
        interval=st.selectbox('Intraday interval',['5m','15m','30m','60m'],index=0)
        period='5d' if interval=='5m' else '1mo'
        st.info('Intraday prices and VWAP derive from third-party candles. Session VWAP groups by the source timestamp date and may include extended hours; it is not an exchange-verified trading feed.')
    else:interval='1d';period='2y'
    initial=display[:5] if page=='🌍 Global Overview' else display[:4]
    names=st.multiselect('Choose symbols to assess (limit 12 at once)',display,default=initial,max_selections=12)
    rows=[];data={}
    for s in names:
        try:
            df=fetch(s,period,interval); data[s]=df
            cur=df.iloc[-1];assessment=classify(df,intraday=section_day)
            if (pd.Timestamp.now(tz='UTC')-pd.Timestamp(df.index[-1]).tz_convert('UTC') if df.index.tz is not None else pd.Timestamp.now(tz='UTC')-pd.Timestamp(df.index[-1]).tz_localize('UTC')).days>8:
                assessment={'label':'⚪ Stale data','score':None,'reasons':['Quote timestamp is old'],'risks':[]}
            row={'Ticker':s,'Source time':str(df.index[-1]),'Close':fmt(finite(cur,'Close')),
                 'Trend':assessment['label'],'Bullish checks / 6':assessment['score'],
                 'Prior support 20':fmt(finite(cur,'Support_20')),'Prior resistance 20':fmt(finite(cur,'Resistance_20')),
                 'MA50 / EMA50':fmt(finite(cur,'EMA50')),'RSI14':fmt(finite(cur,'RSI14')),
                 'MACD histogram':fmt(finite(cur,'MACD_hist')),'ATR14':fmt(finite(cur,'ATR14')),
                 'Relative volume':fmt(finite(cur,'Relative_volume'))}
            if page=='🏆 Minervini Investing':
                checks=minervini_checks(df);row['Minervini checks / 8']=sum(checks.values()) if checks else 'Not enough history'
            rows.append(row)
        except Exception as e:
            rows.append({'Ticker':s,'Trend':'⚪ No assessment','Data note':str(e)[:130]})
    if rows:
        st.subheader('📊 Combined technical screener')
        rows_df=pd.DataFrame(rows)
        def colour_trend(v):
            t=str(v)
            if 'Bullish' in t:return 'background-color: #d4f5dc; color: #155d32; font-weight: bold'
            if 'Bearish' in t:return 'background-color: #ffd8d5; color: #85211c; font-weight: bold'
            if 'Mixed' in t:return 'background-color: #fff0be; color: #775200; font-weight: bold'
            return 'background-color: #e5e7eb; color: #344054'
        styled=rows_df.style.map(colour_trend,subset=['Trend'])
        st.dataframe(styled,hide_index=True,use_container_width=True)
        st.caption('Support and resistance use the previous 20 completed candles; MA50 refers to EMA50 in the overview. Indicators only describe historical price and volume behaviour.')
    if data:
        selected=st.selectbox('Select an asset for detailed analysis',list(data))
        df=data[selected];last=df.iloc[-1];a=classify(df,intraday=section_day)
        st.subheader(f'{selected} | {a["label"]}')
        k1,k2,k3,k4=st.columns(4)
        k1.metric('Last bar close',fmt(finite(last,'Close')))
        k2.metric('Support • previous 20 bars',fmt(finite(last,'Support_20')))
        k3.metric('Resistance • previous 20 bars',fmt(finite(last,'Resistance_20')))
        k4.metric('ATR 14 • typical price range',fmt(finite(last,'ATR14')))
        st.plotly_chart(chart(df,section_day),use_container_width=True)
        col1,col2=st.columns(2)
        with col1:
            st.markdown('**🟢 Evidence of upward pressure**')
            for reason in a.get('reasons',[]):st.write('✓',reason)
            st.markdown('**🟠 Entry conditions to monitor, not orders**')
            st.write('A sustained move above prior resistance with higher volume and supportive longer-term trend can strengthen a bullish interpretation.')
            st.write('A measured pullback holding a moving average or prior support may suggest buyers are defending that area.')
        with col2:
            st.markdown('**🔴 Evidence of downward pressure**')
            for reason in a.get('bear',[]):st.write('•',reason)
            st.markdown('**🔴 Exit-risk / avoid-entry considerations**')
            st.write('A failed breakout or close below prior support may suggest the prior trend is weakening. Define a risk threshold before paper testing.')
            for reason in a.get('risks',[]):st.write('•',reason)
        st.markdown('**Additional context**')
        indicators_shown={
          'EMA9 / EMA20 / EMA50': 'Short-term direction and whether faster averages lead slower averages.',
          'SMA50 / SMA150 / SMA200': 'Longer-term trend alignment and possible trend deterioration.',
          'RSI14': 'Momentum relative to recent gains and losses; 70/30 are caution zones, not timing guarantees.',
          'MACD histogram': 'Difference between MACD and its signal line; momentum changes can be noisy.',
          'ATR14': 'Volatility estimate, useful for comparing how far levels are from recent typical movement.',
          'Bollinger Bands': '20-bar mean and two standard deviations; band touches are not predictions.',
          'Volume and relative volume': 'Whether an observed move is accompanied by more or less activity than average.',
          'Previous 20 / 50-bar support and resistance': 'Retrospective price zones, not precise future turning points.'}
        if section_day:indicators_shown['VWAP']='Price compared with an approximate volume-weighted average for the source-defined date.'
        with st.expander('How every indicator is interpreted'):
            for k,v in indicators_shown.items():st.write(f'**{k}:** {v}')
            st.write('Bollinger upper:',fmt(finite(last,'BB_upper')),'| Lower:',fmt(finite(last,'BB_lower')))
            st.write('Previous 50-bar support:',fmt(finite(last,'Support_50')),'| resistance:',fmt(finite(last,'Resistance_50')))
        if page=='🏆 Minervini Investing':
            checks=minervini_checks(df)
            st.subheader('Minervini-inspired longer-term trend checklist')
            if checks:
                for name,passed in checks.items():st.write(('🟢' if passed else '🔴'),name)
                st.caption('This is an eight-condition price trend checklist, not the entire investing method. Fundamentals, liquidity and relative strength against the index are not automatically evaluated.')
            else:st.info('Need at least 252 daily bars for the longer-term checklist.')
    else:st.info('Choose a ticker, and check your network or the app logs if quotes do not load.')

st.divider()
with st.expander('🎯 Practice-only risk calculator and journal',expanded=page=='🎯 Risk and Paper Journal'):
    a,b,c=st.columns(3)
    capital=a.number_input('Hypothetical capital',min_value=0.,value=0.,step=100.,format='%.2f')
    pct=b.number_input('Trade risk (%)',min_value=0.,max_value=100.,value=.5,step=.1)
    entry=c.number_input('Hypothetical long entry price',min_value=0.,value=0.,format='%.2f')
    d,e,f=st.columns(3)
    stop=d.number_input('Long stop below entry',min_value=0.,value=0.,format='%.2f')
    target=e.number_input('Target above entry',min_value=0.,value=0.,format='%.2f')
    costs=f.number_input('Estimated fee and slippage per unit',min_value=0.,value=0.,format='%.2f')
    if capital>0 and pct>0 and 0<stop<entry<target:
        unitrisk=entry-stop+costs
        qty=max(0,min(int(capital/entry),int(capital*pct/100/unitrisk)))
        st.info(f'Paper position: {qty:,} whole shares | Estimated stop loss including costs: {qty*unitrisk:,.2f} | Estimated target outcome: {qty*(target-entry-costs):,.2f} (quote currency units)')
    else:st.caption('Enter valid hypothetical prices and capital to assess position size. Gaps and unexpected slippage may exceed the modelled loss.')
    if 'paper' not in st.session_state:st.session_state.paper=[]
    with st.form('paper_journal',clear_on_submit=True):
        j1,j2,j3=st.columns(3)
        jt=j1.text_input('Paper symbol').strip().upper()
        je=j2.number_input('Paper entry',min_value=0.,value=0.,key='je')
        jx=j3.number_input('Paper exit',min_value=0.,value=0.,key='jx')
        j4,j5,j6=st.columns(3)
        jq=j4.number_input('Paper units',min_value=0,value=0,step=1)
        jf=j5.number_input('Total fees',min_value=0.,value=0.)
        side=j6.selectbox('Side',['Long','Short'])
        reason=st.text_input('Research note')
        submit=st.form_submit_button('Add paper trade')
    if submit:
        if jt and je>0 and jx>0 and jq>0:
            net=((jx-je) if side=='Long' else (je-jx))*jq-jf
            st.session_state.paper.append({'Symbol':jt,'Side':side,'Entry':je,'Exit':jx,'Units':jq,'Fees':jf,'Net, quote currency':round(net,2),'Note':reason})
        else:st.warning('Provide symbol, positive entry/exit and units.')
    if st.session_state.paper:
        paper=pd.DataFrame(st.session_state.paper)
        st.dataframe(paper,use_container_width=True,hide_index=True)
        st.download_button('Download journal CSV',paper.to_csv(index=False).encode('utf-8'),'paper_journal.csv','text/csv')
    st.caption('Practice journal is session-only; export before leaving. Do not enter confidential brokerage information on a public site.')
