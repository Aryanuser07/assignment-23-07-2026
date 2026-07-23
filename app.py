import os
import json
import streamlit as st
from pathlib import Path

from trading_bot.config import Config
from trading_bot.client import BinanceFuturesClient
from trading_bot.orders import OrderManager
from trading_bot.validators import ValidationError

st.set_page_config(
    page_title="Binance Futures Testnet Bot",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling for Dark Mode Trading Dashboard
st.markdown("""
<style>
    .stApp {
        background-color: #0d1117;
        color: #c9d1d9;
    }
    .metric-card {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 12px;
    }
    .status-badge-success {
        background-color: #238636;
        color: white;
        padding: 4px 12px;
        border-radius: 12px;
        font-weight: bold;
    }
    .status-badge-dryrun {
        background-color: #9e6a03;
        color: white;
        padding: 4px 12px;
        border-radius: 12px;
        font-weight: bold;
    }
    .status-badge-error {
        background-color: #da3633;
        color: white;
        padding: 4px 12px;
        border-radius: 12px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State
if "order_history" not in st.session_state:
    st.session_state["order_history"] = []

# Header
st.title("⚡ Binance Futures Testnet Trading Bot")
st.caption("Place Market, Limit, and Stop-Limit orders on Binance Futures (USDT-M) Testnet.")

# Sidebar Configuration & Status
with st.sidebar:
    st.header("⚙️ Configuration & Connection")
    
    api_key_input = st.text_input("API Key", value=Config.BINANCE_API_KEY, type="password")
    api_secret_input = st.text_input("API Secret", value=Config.BINANCE_API_SECRET, type="password")
    base_url_input = st.text_input("Base URL", value=Config.BINANCE_BASE_URL)

    client = BinanceFuturesClient(
        api_key=api_key_input,
        api_secret=api_secret_input,
        base_url=base_url_input
    )
    
    # Connection Check
    st.subheader("📡 Connection Status")
    if st.button("Ping Binance Testnet"):
        is_connected = client.ping()
        if is_connected:
            st.success("Connected to Binance Futures Testnet (HTTP 200 OK)")
        else:
            st.error("Failed to ping Binance Futures Testnet")

    has_credentials = bool(api_key_input and api_secret_input)
    if has_credentials:
        st.info("🔑 API Credentials loaded.")
    else:
        st.warning("⚠️ No API Keys provided. Orders will execute in Dry-Run mode.")

# Main Layout Tabs
tab_trade, tab_history, tab_logs = st.tabs(["📝 Place Order", "📜 Order History", "📑 Log Viewer"])

with tab_trade:
    col_form, col_summary = st.columns([1, 1])

    with col_form:
        st.subheader("Order Placement Form")
        with st.form("order_form"):
            symbol_select = st.selectbox(
                "Symbol",
                ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "ADAUSDT", "Custom..."]
            )
            if symbol_select == "Custom...":
                symbol = st.text_input("Enter Custom Symbol", value="BTCUSDT").upper()
            else:
                symbol = symbol_select

            side = st.radio("Order Side", ["BUY", "SELL"], horizontal=True)
            order_type = st.selectbox("Order Type", ["MARKET", "LIMIT", "STOP_LIMIT"])
            quantity = st.number_input("Quantity", min_value=0.0001, value=0.001, step=0.001, format="%.4f")

            price = None
            stop_price = None

            if order_type in ["LIMIT", "STOP_LIMIT"]:
                price = st.number_input("Limit Price (USDT)", min_value=0.01, value=95000.0, step=10.0)

            if order_type == "STOP_LIMIT":
                stop_price = st.number_input("Stop Price (USDT)", min_value=0.01, value=94500.0, step=10.0)

            dry_run = st.checkbox("Simulate in Dry-Run Mode", value=not has_credentials)

            submit = st.form_submit_button("🚀 Submit Order", use_container_width=True)

        if submit:
            order_mgr = OrderManager(client=client)
            with st.spinner("Processing Order..."):
                result = order_mgr.create_order(
                    symbol=symbol,
                    side=side,
                    order_type=order_type,
                    quantity=quantity,
                    price=price,
                    stop_price=stop_price,
                    dry_run=dry_run
                )
                st.session_state["order_history"].insert(0, result)
                st.session_state["latest_result"] = result

    with col_summary:
        st.subheader("Latest Execution Result")
        latest = st.session_state.get("latest_result")

        if latest:
            req = latest["request_summary"]
            if latest["success"]:
                resp = latest["response_details"]
                st.markdown('<span class="status-badge-success">ORDER PLACED SUCCESSFULLY</span>', unsafe_allow_html=True)
                
                if req.get("dry_run"):
                    st.markdown(' <span class="status-badge-dryrun">DRY-RUN MODE</span>', unsafe_allow_html=True)

                st.write("")
                m1, m2, m3 = st.columns(3)
                m1.metric("Order ID", resp.get("orderId"))
                m2.metric("Status", resp.get("status"))
                m3.metric("Executed Qty", resp.get("executedQty"))

                m4, m5, m6 = st.columns(3)
                m4.metric("Symbol", resp.get("symbol"))
                m5.metric("Side", resp.get("side"))
                m6.metric("Avg Price", resp.get("avgPrice"))

                st.subheader("Response Data")
                st.json(resp)
            else:
                st.markdown('<span class="status-badge-error">ORDER EXECUTION FAILED</span>', unsafe_allow_html=True)
                st.error(f"**{latest['error_type']}**: {latest['error']}")
                
            with st.expander("🔍 Request Summary"):
                st.json(req)
        else:
            st.info("No orders placed in this session yet. Use the form to submit an order.")

with tab_history:
    st.subheader("Session Order History")
    history = st.session_state.get("order_history", [])
    if history:
        for idx, item in enumerate(history):
            req = item["request_summary"]
            success = item["success"]
            with st.expander(f"Order #{len(history)-idx}: {req.get('side')} {req.get('quantity')} {req.get('symbol')} ({req.get('type')}) - {'SUCCESS' if success else 'FAILED'}"):
                st.json(item)
    else:
        st.info("No order history available.")

with tab_logs:
    st.subheader("📑 Application Log File (`logs/trading_bot.log`)")
    log_file = Config.LOG_FILE
    if log_file.exists():
        if st.button("🔄 Refresh Logs"):
            st.rerun()
        
        with open(log_file, "r", encoding="utf-8") as f:
            log_lines = f.readlines()
        
        st.text_area("Recent Logs (Last 100 lines)", value="".join(log_lines[-100:]), height=400)
    else:
        st.info("Log file has not been created yet.")
