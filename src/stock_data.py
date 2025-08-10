import yfinance as yf
import pandas as pd 
import numpy as np
import datetime as dt
from datetime import date, timedelta, timezone


def get_stock_data(tickers, years=15):
    """
    Download daily high, low, and close prices for the given tickers over the past years.
    Returns a pandas DataFrame with columns ['Date', 'Ticker', 'High', 'Low', 'Close'].
    """
    # Calculate date range
    end_date = dt.datetime.now()
    start_date = end_date - timedelta(days=years*365)
    
    # Format dates for yfinance
    start_str = start_date.strftime('%Y-%m-%d')
    end_str = end_date.strftime('%Y-%m-%d')
    
    print(f"Downloading data from {start_str} to {end_str}")
    
    # Download data for all tickers
    data = yf.download(
        tickers=tickers,
        start=start_str,
        end=end_str,
        interval='1d',
        group_by='ticker',
        auto_adjust=True,
        progress=False
    )
    
    # Check if data was downloaded successfully
    if data is None or data.empty:
        raise ValueError("No data was downloaded. Please check your tickers and internet connection.")
    
    if len(tickers) == 1:
        # Single ticker
        df = data[['High', 'Low', 'Close']].copy()
        df['Ticker'] = tickers[0]
        df = df.reset_index()
    else:
        # Multiple tickers
        dfs = []
        for ticker in tickers:
            sub = data.xs(ticker, axis=1, level=0)[['High', 'Low', 'Close']].copy()
            sub['Ticker'] = ticker
            sub = sub.reset_index()
            dfs.append(sub)
        df = pd.concat(dfs, ignore_index=True)
    
    return df


# Tickers Used (20 companies from S&P 500 (5 from each following sectors: Tech, Energy, Biotech, Defense))
if __name__ == "__main__":
    tickers = [
        "LMT", "RTX", "NOC", "GD", "TXT",
        "AAPL", "MSFT", "GOOG", "AMZN", "NVDA",
        "XOM", "CVX", "COP", "SLB", "EOG",
        "AMGN", "GILD", "REGN", "BIIB", "VRTX"
    ]
    
    
 # Get the data
    df = get_stock_data(tickers)
    
    print(f"Data shape: {df.shape}")
    print(f"Date range: {df['Date'].min()} to {df['Date'].max()}")
    print("\nLast 5 trading days:")
    print(df.tail())
    print("\nFirst 5 trading days:")
    print(df.head(10))