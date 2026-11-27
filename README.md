# Stock Market Analysis Dashboard

An interactive stock market dashboard built with **Python, Streamlit, Plotly and Yahoo Finance**. Explore historical stock prices, compare SMA 20 and SMA 50 trends, inspect trading volume, and review key performance metrics.

## Features

- Select Apple, Microsoft, Alphabet, Amazon, NVIDIA or Tesla.
- Choose a custom date range.
- Interactive price chart with 20-day and 50-day Simple Moving Averages (SMA).
- Trading-volume chart.
- KPI metrics: latest adjusted close, highest high, lowest low and period return.
- Download the displayed historical data as CSV.
- Friendly handling for invalid dates, unavailable data and network errors.
- Offline demo dataset so the dashboard can be explored without a Yahoo Finance connection.

## Project structure

```
Stock-Market-Analysis-Dashboard/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml
└── data/
    └── sample_stock_data.csv
```

## Run locally

1. Clone this repository:
   ```bash
   git clone https://github.com/subhangi2006/Stock-Market-Analysis-Dashboard.git
   cd Stock-Market-Analysis-Dashboard
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows PowerShell
   .venv\Scripts\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the app:
   ```bash
   streamlit run app.py
   ```

Choose **Demo dataset (offline)** to test the charts without an internet connection. The other tickers retrieve current historical data from Yahoo Finance and therefore require internet access.

## Deploy on Streamlit Community Cloud

1. Sign in at [Streamlit Community Cloud](https://share.streamlit.io/) using GitHub.
2. Select **Create app** and choose this repository.
3. Set the branch to `main` and the main file path to `app.py`.
4. Select **Deploy**. Streamlit installs packages from `requirements.txt`.
5. Once deployment completes, copy your app URL into the section below.

## Live demo

_Not deployed yet. Add your Streamlit Community Cloud URL here after deployment._

## Data and calculations

- Live ticker data is fetched with the `yfinance` Python package. Yahoo Finance data availability and update timing are outside this project's control.
- The bundled CSV is a clearly labelled **synthetic demo dataset** for offline testing; it is not actual market data.
- SMA 20 and SMA 50 are rolling averages of adjusted closing prices over 20 and 50 trading sessions.
- Period return = ((last adjusted close / first adjusted close) - 1) × 100.

## Disclaimer

This project is for learning and educational purposes only. It is not financial advice or a recommendation to buy or sell any security.
