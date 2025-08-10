import pandas as pd
import numpy as np
from .stock_data import get_stock_data
import matplotlib.pyplot as plt

tickers = [
    "LMT", "RTX", "NOC", "GD", "TXT",
    "AAPL", "MSFT", "GOOG", "AMZN", "NVDA",
    "XOM", "CVX", "COP", "SLB", "EOG",
    "AMGN", "GILD", "REGN", "BIIB", "VRTX"
]

df = get_stock_data(tickers)

def add_sma(df, window=14):
    """
    Adds Simple Moving Average (SMA) to the DataFrame for each ticker.
    Args:
        df (pd.DataFrame): DataFrame with columns ['Ticker', 'Date', 'Close']
        window (int): Number of periods for SMA
    Returns:
        pd.DataFrame: DataFrame with new 'SMA_{window}' column
    """
    df[f'SMA_{window}'] = df.groupby('Ticker')['Close'].transform(lambda x: x.rolling(window).mean())
    return df


def add_ema(df, window=14):
    """
    Adds Exponential Moving Average (EMA) to the DataFrame for each ticker.
    Args:
        df (pd.DataFrame): DataFrame with columns ['Ticker', 'Date', 'Close']
        window (int): Number of periods for EMA
    Returns:
        pd.DataFrame: DataFrame with new 'EMA_{window}' column
    """
    df[f'EMA_{window}'] = df.groupby('Ticker')['Close'].transform(lambda x: x.ewm(span=window, adjust=False).mean())
    return df


def add_macd(df, short_window=12, long_window=26, signal_window=9):
    """
    Adds MACD line and MACD Signal line to the DataFrame for each ticker.
    Args:
        df (pd.DataFrame): DataFrame with columns ['Ticker', 'Date', 'Close']
        short_window (int): Short EMA period (default 12)
        long_window (int): Long EMA period (default 26)
        signal_window (int): Signal line EMA period (default 9)
    Returns:
        pd.DataFrame: DataFrame with new 'MACD' and 'MACD_Signal' columns
    """
    ema_short = df.groupby('Ticker')['Close'].transform(lambda x: x.ewm(span=short_window, adjust=False).mean())
    ema_long = df.groupby('Ticker')['Close'].transform(lambda x: x.ewm(span=long_window, adjust=False).mean())
    df['MACD'] = ema_short - ema_long
    df['MACD_Signal'] = df.groupby('Ticker')['MACD'].transform(lambda x: x.ewm(span=signal_window, adjust=False).mean())
    return df


def add_rsi(df, window=14):
    """
    Adds Relative Strength Index (RSI) to the DataFrame for each ticker.
    Args:
        df (pd.DataFrame): DataFrame with columns ['Ticker', 'Date', 'Close']
        window (int): Number of periods for RSI (default 14)
    Returns:
        pd.DataFrame: DataFrame with new 'RSI_{window}' column
    """
    def calc_rsi(series):
        delta = series.diff()
        gain = delta.where(delta > 0, 0.0)
        loss = -delta.where(delta < 0, 0.0)
        avg_gain = gain.ewm(alpha=1/window, min_periods=window, adjust=False).mean()
        avg_loss = loss.ewm(alpha=1/window, min_periods=window, adjust=False).mean()
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    df[f'RSI_{window}'] = df.groupby('Ticker')['Close'].transform(calc_rsi)
    return df


def add_bollinger_bands(df, window=20, num_std=2):
    """
    Adds Bollinger Bands (upper and lower) to the DataFrame for each ticker.
    Args:
        df (pd.DataFrame): DataFrame with columns ['Ticker', 'Date', 'Close']
        window (int): Number of periods for the moving average (default 20)
        num_std (int): Number of standard deviations for the bands (default 2)
    Returns:
        pd.DataFrame: DataFrame with new 'BB_Middle', 'BB_Upper', 'BB_Lower' columns
    """
    df['BB_Middle'] = df.groupby('Ticker')['Close'].transform(lambda x: x.rolling(window).mean())
    df['BB_Upper'] = df.groupby('Ticker')['Close'].transform(lambda x: x.rolling(window).mean() + num_std * x.rolling(window).std())
    df['BB_Lower'] = df.groupby('Ticker')['Close'].transform(lambda x: x.rolling(window).mean() - num_std * x.rolling(window).std())
    return df


def add_atr(df, window=14):
    """
    Adds Average True Range (ATR) to the DataFrame for each ticker.
    Args:
        df (pd.DataFrame): DataFrame with columns ['Ticker', 'Date', 'Close', 'High', 'Low']
        window (int): Number of periods for ATR (default 14)
    Returns:
        pd.DataFrame: DataFrame with new 'ATR_{window}' column
    """
    def calc_atr(group):
        high = group['High']
        low = group['Low']
        close = group['Close']
        prev_close = close.shift(1)
        tr = pd.concat([
            (high - low),
            (high - prev_close).abs(),
            (low - prev_close).abs()
        ], axis=1).max(axis=1)
        atr = tr.rolling(window=window, min_periods=window).mean()
        return atr
    df[f'ATR_{window}'] = df.groupby('Ticker', group_keys=False).apply(calc_atr).reset_index(level=0, drop=True)
    return df

df = add_sma(df, window=14)
df = add_ema(df, window=14)
df = add_macd(df)  # uses default windows: 12, 26, 9
df = add_rsi(df, window=14)
df = add_bollinger_bands(df, window=20)
df = add_atr(df, window=14)

for ticker in df['Ticker'].unique():
    print(f"\n{ticker} last row:")
    print(df[df['Ticker'] == ticker].tail(1))

for ticker in df['Ticker'].unique():
    subset = df[df['Ticker'] == ticker]
    plt.plot(subset['Date'], subset['ATR_14'], label=ticker)

plt.legend()
plt.xlabel('Date')
plt.ylabel('ATR_14')
plt.title('ATR_14 Over Time')
plt.show()