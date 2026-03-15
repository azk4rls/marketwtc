import streamlit as st
import yfinance as yf
import pandas as pd
import pandas_ta as ta
import plotly.graph_objects as go
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# --- 1. SETTING REFRESH 10 DETIK ---
st_autorefresh(interval=10 * 1000, key="supreme_v4_refresh")

st.set_page_config(page_title="SUPREME TRADING TERMINAL", layout="wide")

# --- 2. ULTIMATE UI STYLING ---
st.markdown("""
    <style>
    .stApp { background-color: #0b0e11; color: #eaecef; }
    /* Dashboard Cards */
    .metric-card {
        border-radius: 12px;
        padding: 20px;
        background-color: #1e2329;
        border: 1px solid #30363d;
        margin-bottom: 15px;
    }
    .up-card { border-top: 5px solid #00ff88; }
    .down-card { border-top: 5px solid #ff4b4b; }
    
    /* VIP Contekan Styling */
    .vip-container {
        background: linear-gradient(145deg, #1e2329, #0b0e11);
        border: 2px solid #30363d;
        border-radius: 20px;
        padding: 25px;
        box-shadow: 0 8px 32px rgba(0,0,0,0.5);
    }
    .signal-tag {
        font-size: 28px;
        font-weight: bold;
        padding: 10px;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 20px;
    }
    .buy-tag { background-color: rgba(0, 255, 136, 0.2); color: #00ff88; border: 1px solid #00ff88; }
    .sell-tag { background-color: rgba(255, 75, 75, 0.2); color: #ff4b4b; border: 1px solid #ff4b4b; }
    </style>
    """, unsafe_allow_html=True)

# --- 3. STABLE DATA ENGINE ---
@st.cache_data(ttl=5)
def get_supreme_data(symbol):
    try:
        # Menambah period menjadi 7d agar data lebih stabil saat ditarik
        df = yf.download(symbol, period="7d", interval="15m", progress=False, timeout=10)
        if df.empty: return None
        if isinstance(df.columns, pd.MultiIndex): df.columns = df.columns.get_level_values(0)
        df = df.copy()
        df['EMA9'] = ta.ema(df['Close'], length=9)
        df['EMA21'] = ta.ema(df['Close'], length=21)
        df['RSI'] = ta.rsi(df['Close'], length=14)
        df['ATR'] = ta.atr(df['High'], df['Low'], df['Close'], length=14)
        return df.dropna()
    except: return None

# --- 4. SIDEBAR: PERSISTENT TIPS & SELECTION ---
with st.sidebar:
    st.title("Market Watchlist TRMNL")
    st.markdown("---")
    
    default_list = ["BTC-USD", "ETH-USD", "XAUUSD=X", "BBCA.JK", "GOTO.JK", "NVDA", "TSLA"]
    watchlist = st.multiselect("Pantau Aset:", options=default_list + ["AAPL", "MSFT", "EURUSD=X"], default=default_list)
    
    manual = st.text_input("Tambah Kode Lain (Koma):")
    if manual:
        watchlist.extend([x.strip().upper() for x in manual.split(",")])

    st.markdown("---")
    st.subheader("📌 TIPS KODE ASET:")
    st.code("Crypto: BTC-USD\nSaham Indo: BBRI.JK\nEmas: XAUUSD=X\nForex: EURUSD=X")

# --- 5. LIVE DASHBOARD ---
st.markdown(f"### 📡 Market Pulse | {datetime.now().strftime('%H:%M:%S')}")

rows = [watchlist[i:i + 4] for i in range(0, len(watchlist), 4)]
for row in rows:
    cols = st.columns(4)
    for i, sym in enumerate(row):
        data = get_supreme_data(sym)
        with cols[i]:
            if data is not None:
                curr, prev = data['Close'].iloc[-1], data['Close'].iloc[-2]
                diff = curr - prev
                card_type = "up-card" if diff >= 0 else "down-card"
                color = "#00ff88" if diff >= 0 else "#ff4b4b"
                
                st.markdown(f"""
                <div class="metric-card {card_type}">
                    <p style="color:gray; margin:0;">{sym}</p>
                    <h2 style="margin:0;">{curr:,.2f}</h2>
                    <p style="color:{color}; margin:0;">{'▲' if diff >=0 else '▼'} {diff:,.2f}</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='metric-card'><b>{sym}</b><br><span style='color:orange;'>Connecting...</span></div>", unsafe_allow_html=True)

st.divider()

# --- 6. VIP ANALYSIS & DYNAMIC CONTEKAN ---
target = st.selectbox("🎯 FOKUS ANALISA:", watchlist)
m_df = get_supreme_data(target)

if m_df is not None:
    c1, c2 = st.columns([2.5, 1])
    with c1:
        fig = go.Figure(data=[go.Candlestick(x=m_df.index, open=m_df['Open'], high=m_df['High'], low=m_df['Low'], close=m_df['Close'])])
        fig.add_trace(go.Scatter(x=m_df.index, y=m_df['EMA9'], name="EMA 9", line=dict(color='#00ff88')))
        fig.add_trace(go.Scatter(x=m_df.index, y=m_df['EMA21'], name="EMA 21", line=dict(color='#ff4b4b')))
        fig.update_layout(template="plotly_dark", height=500, xaxis_rangeslider_visible=False, margin=dict(l=0,r=0,t=0,b=0))
        st.plotly_chart(fig, use_container_width=True)
            
    with c2:
        last = m_df.iloc[-1]
        p, rsi, atr = last['Close'], last['RSI'], last['ATR']
        ema_buy = last['EMA9'] > last['EMA21']
        
        # Logika Sinyal
        tag_class = "buy-tag" if ema_buy else "sell-tag"
        sig_text = "STRONG BUY 🚀" if ema_buy else "STRONG SELL 📉"
        
        st.markdown(f"""
        <div class="vip-container">
            <div class="signal-tag {tag_class}">{sig_text}</div>
            <h1 style="text-align:center; margin:0;">{p:,.2f}</h1>
            <p style="text-align:center; color:gray;">Harga Saat Ini ({target})</p>
            <hr style="opacity:0.2">
            <p>📊 <b>RSI Momentum:</b> {rsi:.1f}</p>
            <p>📉 <b>Volatilitas (ATR):</b> {atr:.2f}</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.write("")
        st.success(f"**🎯 Take Profit:** {p + (atr * 2.5):,.2f}")
        st.error(f"**🛑 Stop Loss:** {p - (atr * 1.5):,.2f}")