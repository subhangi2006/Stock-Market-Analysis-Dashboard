from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
import yfinance as yf

st.set_page_config(page_title="Stock Market Dashboard", page_icon="📈", layout="wide")

BASE_DIR = Path(__file__).resolve().parent
SAMPLE_FILE = BASE_DIR / "data" / "sample_stock_data.csv"

TICKERS = {
    "Apple (AAPL)": "AAPL",
    "Microsoft (MSFT)": "MSFT",
    "Alphabet (GOOGL)": "GOOGL",
    "Amazon (AMZN)": "AMZN",
    "NVIDIA (NVDA)": "NVDA",
    "Tesla (TSLA)": "TSLA",
    "Demo dataset (offline)": "DEMO",
}


def clean_history(frame: pd.DataFrame) -> pd.DataFrame:
    """Normalize yfinance history into a simple OHLCV DataFrame."""
    if frame is None or frame.empty:
        return pd.DataFrame()
    frame = frame.copy()
    if isinstance(frame.columns, pd.MultiIndex):
        frame.columns = frame.columns.get_level_values(0)
    frame.columns = [str(col).strip().title() for col in frame.columns]
    required = ["Open", "High", "Low", "Close", "Volume"]
    if not all(col in frame.columns for col in required):
        return pd.DataFrame()
    frame = frame[required].apply(pd.to_numeric, errors="coerce")
    frame = frame.dropna(subset=["High", "Low", "Close"])
    frame.index = pd.to_datetime(frame.index)
    if frame.index.tz is not None:
        frame.index = frame.index.tz_localize(None)
    return frame.sort_index()


@st.cache_data(ttl=900, show_spinner=False)
def load_market_data(ticker: str, start: date, end: date) -> pd.DataFrame:
    """Fetch adjusted historical prices; DEMO uses the bundled offline CSV."""
    if ticker == "DEMO":
        if not SAMPLE_FILE.exists():
            return pd.DataFrame()
        data = pd.read_csv(SAMPLE_FILE, parse_dates=["Date"], index_col="Date")
        data = clean_history(data)
        return data.loc[(data.index.date >= start) & (data.index.date <= end)]

    # yfinance treats end as exclusive, so add one day to include the chosen date.
    history = yf.Ticker(ticker).history(
        start=start.isoformat(),
        end=(end + timedelta(days=1)).isoformat(),
        auto_adjust=True,
        actions=False,
    )
    return clean_history(history)


st.title("📈 Stock Market Analysis Dashboard")
st.caption("Explore historical prices, moving averages, trading volume and key performance metrics.")

with st.sidebar:
    st.header("Dashboard controls")
    selected_label = st.selectbox("Choose a stock", list(TICKERS.keys()), index=0)
    ticker = TICKERS[selected_label]
    today = date.today()
    default_start = today - timedelta(days=365)
    date_range = st.date_input(
        "Date range",
        value=(default_start, today),
        max_value=today,
    )
    st.caption("Market data is provided by Yahoo Finance. Prices are adjusted for splits and dividends.")

if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
    st.info("Please select both a start date and an end date.")
    st.stop()

start_date, end_date = date_range
if start_date > end_date:
    st.error("Start date must be earlier than or equal to end date.")
    st.stop()
if (end_date - start_date).days < 1:
    st.warning("Choose a date range of at least two calendar days.")
    st.stop()

try:
    with st.spinner("Loading stock market data..."):
        data = load_market_data(ticker, start_date, end_date)
except Exception as exc:
    st.error("We couldn't retrieve market data right now. Please check your connection or try again later.")
    with st.expander("Technical details"):
        st.code(str(exc))
    st.stop()

if data.empty:
    st.warning("No data available for this stock and date range. Try a different stock or a wider date range.")
    st.stop()

data = data.copy()
data["SMA 20"] = data["Close"].rolling(window=20, min_periods=20).mean()
data["SMA 50"] = data["Close"].rolling(window=50, min_periods=50).mean()

first_close = float(data["Close"].iloc[0])
last_close = float(data["Close"].iloc[-1])
period_return = ((last_close / first_close) - 1) * 100 if first_close else 0.0
highest_high = float(data["High"].max())
lowest_low = float(data["Low"].min())

k1, k2, k3, k4 = st.columns(4)
k1.metric("Latest close", f"${last_close:,.2f}", f"{period_return:+.2f}% over period")
k2.metric("Highest high", f"${highest_high:,.2f}")
k3.metric("Lowest low", f"${lowest_low:,.2f}")
k4.metric("Period return", f"{period_return:+.2f}%", delta=f"{period_return:+.2f}%")

st.subheader(f"{ticker} — price and moving averages")
fig = make_subplots(
    rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08,
    row_heights=[0.72, 0.28], subplot_titles=("Adjusted closing price", "Trading volume")
)
fig.add_trace(go.Scatter(x=data.index, y=data["Close"], name="Close", line=dict(width=2)), row=1, col=1)
fig.add_trace(go.Scatter(x=data.index, y=data["SMA 20"], name="SMA 20", line=dict(width=1.6)), row=1, col=1)
fig.add_trace(go.Scatter(x=data.index, y=data["SMA 50"], name="SMA 50", line=dict(width=1.6)), row=1, col=1)
fig.add_trace(go.Bar(x=data.index, y=data["Volume"], name="Volume", marker_opacity=0.65), row=2, col=1)
fig.update_layout(
    height=650, template="plotly_white", hovermode="x unified",
    legend=dict(orientation="h", y=1.08, x=0),
    margin=dict(l=15, r=15, t=65, b=15),
)
fig.update_yaxes(title_text="Price (USD)", row=1, col=1)
fig.update_yaxes(title_text="Shares", row=2, col=1)
fig.update_xaxes(title_text="Date", row=2, col=1)
st.plotly_chart(fig, use_container_width=True)

with st.expander("View historical data"):
    display_data = data.rename_axis("Date").reset_index()
    st.dataframe(display_data, use_container_width=True, hide_index=True)
    csv_bytes = display_data.to_csv(index=False).encode("utf-8")
    st.download_button("Download data as CSV", csv_bytes, file_name=f"{ticker.lower()}_stock_data.csv", mime="text/csv")

st.caption("Note: This dashboard is for educational purposes only and is not investment advice.")
