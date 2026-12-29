"""Transparent educational market metrics. No price prediction or trade execution."""
import numpy as np
import pandas as pd

def normalise(frame):
    """Validate OHLCV returned by a provider, retaining its original timestamps."""
    if frame is None or frame.empty:
        raise ValueError('No market data returned')
    x=frame.copy()
    if isinstance(x.columns,pd.MultiIndex):
        x.columns=x.columns.get_level_values(0)
    for col in ['Open','High','Low','Close','Volume']:
        if col not in x: raise ValueError(f'Missing {col}')
        x[col]=pd.to_numeric(x[col],errors='coerce')
    x=x.dropna(subset=['Open','High','Low','Close']).sort_index()
    x=x[~x.index.duplicated(keep='last')]
    x=x[(x['High']>=x['Low'])&(x['Close']>0)&(x['High']>0)&(x['Low']>0)]
    if len(x)<30: raise ValueError('Fewer than 30 valid bars')
    x['Volume']=x['Volume'].clip(lower=0).fillna(0)
    return x

def indicators(frame,intraday=False):
    df=normalise(frame)
    c=df['Close']; hi=df['High']; lo=df['Low']; vol=df['Volume'].astype(float)
    for n in [9,20,50,150,200]:
        df[f'EMA{n}']=c.ewm(span=n,adjust=False,min_periods=n).mean()
        df[f'SMA{n}']=c.rolling(n,min_periods=n).mean()
    delta=c.diff();up=delta.clip(lower=0);down=(-delta).clip(lower=0)
    avg_up=up.ewm(alpha=1/14,adjust=False,min_periods=14).mean()
    avg_down=down.ewm(alpha=1/14,adjust=False,min_periods=14).mean()
    rs=avg_up/avg_down.replace(0,np.nan)
    df['RSI14']=100-100/(1+rs)
    df.loc[(avg_down==0)&(avg_up>0),'RSI14']=100
    df.loc[(avg_down==0)&(avg_up==0),'RSI14']=50
    ema12=c.ewm(span=12,adjust=False,min_periods=12).mean()
    ema26=c.ewm(span=26,adjust=False,min_periods=26).mean()
    df['MACD']=ema12-ema26
    df['MACD_signal']=df['MACD'].ewm(span=9,adjust=False,min_periods=9).mean()
    df['MACD_hist']=df['MACD']-df['MACD_signal']
    prior=c.shift(1)
    tr=pd.concat([(hi-lo),(hi-prior).abs(),(lo-prior).abs()],axis=1).max(axis=1)
    df['ATR14']=tr.ewm(alpha=1/14,adjust=False,min_periods=14).mean()
    df['BB_mid']=c.rolling(20).mean()
    sd=c.rolling(20).std()
    df['BB_upper']=df['BB_mid']+2*sd
    df['BB_lower']=df['BB_mid']-2*sd
    df['BB_width%']=100*(df['BB_upper']-df['BB_lower'])/df['BB_mid']
    df['Relative_volume']=vol/vol.rolling(20,min_periods=20).mean().replace(0,np.nan)
    # Completed intervals only: rolling historical levels exclude the current candle.
    df['Support_20']=lo.shift(1).rolling(20,min_periods=20).min()
    df['Resistance_20']=hi.shift(1).rolling(20,min_periods=20).max()
    df['Support_50']=lo.shift(1).rolling(50,min_periods=50).min()
    df['Resistance_50']=hi.shift(1).rolling(50,min_periods=50).max()
    if intraday:
        # Index from provider is exchange-time-zone aware when supported.
        sessions=pd.Series(df.index.date,index=df.index)
        typical=(hi+lo+c)/3
        pv=(typical*vol).groupby(sessions).cumsum()
        cv=vol.groupby(sessions).cumsum()
        df['VWAP']=pv/cv.replace(0,np.nan)
    return df

def finite(row,key):
    v=row.get(key,np.nan)
    try: return float(v) if pd.notna(v) and np.isfinite(float(v)) else None
    except (ValueError,TypeError): return None

def classify(df,intraday=False):
    row=df.iloc[-1];p=finite(row,'Close')
    keys=['EMA9','EMA20','EMA50','RSI14','MACD_hist','Support_20','Resistance_20']
    if intraday:keys.append('VWAP')
    else:keys.extend(['SMA50','SMA150','SMA200'])
    if p is None or any(finite(row,k) is None for k in keys):
        return {'label':'⚪ Insufficient data','score':None,'reasons':['Enough history, valid volume and indicators are required.'],'risks':[]}
    bull=[];bear=[]
    def check(cond, why_bull,why_bear):
        (bull if cond else bear).append(why_bull if cond else why_bear)
    check(p>row.EMA20,'Price above EMA20','Price at or below EMA20')
    check(row.EMA9>row.EMA20,'EMA9 above EMA20','EMA9 at or below EMA20')
    if intraday:
        check(p>row.VWAP,'Price above session VWAP','Price at or below VWAP')
    else:
        check(p>row.SMA200,'Price above 200-day average','Price at or below 200-day average')
    check(p>row.EMA50,'Price above EMA50','Price at or below EMA50')
    check(row.MACD_hist>0,'MACD momentum positive','MACD momentum non-positive')
    check(row.RSI14>=50,'RSI at least 50','RSI below 50')
    n=len(bull);lab='🟢 Bullish alignment' if n>=5 else '🔴 Bearish alignment' if n<=1 else '🟠 Mixed / developing'
    risks=[]
    if row.RSI14>70:risks.append('RSI above 70: possible overextension; not automatically a sell.')
    if row.RSI14<30:risks.append('RSI below 30: oversold can remain oversold.')
    if finite(row,'Relative_volume') and row.Relative_volume<0.8:risks.append('Volume below 80% of recent 20-bar mean; breakout confirmation may be weak.')
    sr=finite(row,'Resistance_20');su=finite(row,'Support_20');atr=finite(row,'ATR14')
    if sr and atr and sr>=p and sr-p<=atr:risks.append('Price within one ATR of prior 20-bar resistance.')
    if su and p<su:risks.append('Price has fallen below the previous 20-bar support area.')
    return {'label':lab,'score':n,'reasons':bull,'bear':bear,'risks':risks}

def minervini_checks(df):
    if len(df)<252: return None
    r=df.iloc[-1];p=finite(r,'Close');required=['SMA50','SMA150','SMA200']
    if p is None or any(finite(r,k) is None for k in required):return None
    old=df['SMA200'].iloc[-21]
    high=df['High'].tail(252).max();low=df['Low'].tail(252).min()
    checks={
       'Price above 150-day and 200-day averages':p>r.SMA150 and p>r.SMA200,
       '150-day average above 200-day average':r.SMA150>r.SMA200,
       '200-day average rising versus 20 sessions ago':pd.notna(old) and r.SMA200>old,
       'Price above 50-day average':p>r.SMA50,
       'Price 30% or more above 52-week low':low>0 and p>=1.3*low,
       'Price within 25% of 52-week high':p>=.75*high,
       '50-day average above 150-day average':r.SMA50>r.SMA150,
       'Price above 200-day average':p>r.SMA200,
    }
    return checks
