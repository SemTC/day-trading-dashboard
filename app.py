import streamlit as st
st.set_page_config(page_title="Semra | Global Market Desk",page_icon="📈",layout="wide",initial_sidebar_state="expanded")
st.markdown("""<style>
.block-container{padding-top:1.4rem;max-width:1450px}
h1{font-weight:850;letter-spacing:-.025em}
section[data-testid="stSidebar"]{background:#f6f8fc}
div[data-testid="stMetric"]{border-radius:12px;border:1px solid #e2e8f0;padding:12px;background:#f7fafc}
</style>""",unsafe_allow_html=True)
st.title("📈 Semra's Global Market Desk")
st.caption("One website • Two research workspaces • Stocks across global exchanges • No brokerage orders")
with st.sidebar:
    st.markdown("### Your workspace")
    page=st.radio("Choose research section",["🏆 Minervini Investing","⚡ Day Trading"],index=1)
    st.divider()
    st.caption("Markets powered by public Yahoo Finance feeds. This application has **no IBKR account connection** or purchased exchange feed.")
if page.startswith("🏆"):
    import minervini_investing
else:
    import day_trading
