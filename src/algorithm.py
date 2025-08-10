import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta

class PortfolioTracker:
    """
    Tracks the user's current portfolio holdings with enhanced features.
    """
    def __init__(self, initial_capital):
        self.cash = initial_capital
        self.holdings = {}  # {ticker: {'shares': int, 'avg_price': float, 'entry_date': datetime, 'hold_days': int}}
        self.initial_capital = initial_capital
        self.trade_history = []  # Track trade performance for optimization
    
    def get_holdings(self):
        """Get current holdings as a list of tickers."""
        return list(self.holdings.keys())
    
    def can_sell(self, ticker):
        """Check if we can sell a specific ticker."""
        return ticker in self.holdings and self.holdings[ticker]['shares'] > 0
    
    def get_shares_owned(self, ticker):
        """Get number of shares owned for a ticker."""
        return self.holdings.get(ticker, {}).get('shares', 0)
    
    def get_holding_duration(self, ticker):
        """Get how long we've held a position in days."""
        if ticker in self.holdings:
            return self.holdings[ticker].get('hold_days', 0)
        return 0
    
    def execute_buy(self, ticker, shares, price):
        """Execute a buy order."""
        cost = shares * price
        if cost > self.cash:
            return False, f"Insufficient cash. Need ${cost:,.2f}, have ${self.cash:,.2f}"
        
        self.cash -= cost
        
        if ticker in self.holdings:
            # Update existing position
            current_shares = self.holdings[ticker]['shares']
            current_avg_price = self.holdings[ticker]['avg_price']
            total_shares = current_shares + shares
            new_avg_price = ((current_shares * current_avg_price) + cost) / total_shares
            self.holdings[ticker] = {
                'shares': total_shares, 
                'avg_price': new_avg_price,
                'entry_date': self.holdings[ticker].get('entry_date', datetime.now()),
                'hold_days': self.holdings[ticker].get('hold_days', 0)
            }
        else:
            # New position
            self.holdings[ticker] = {
                'shares': shares, 
                'avg_price': price,
                'entry_date': datetime.now(),
                'hold_days': 0
            }
        
        # Record trade
        self.trade_history.append({
            'date': datetime.now(),
            'ticker': ticker,
            'action': 'BUY',
            'shares': shares,
            'price': price,
            'total': cost
        })
        
        return True, f"Bought {shares} shares of {ticker} at ${price:.2f}"
    
    def execute_sell(self, ticker, shares, price):
        """Execute a sell order."""
        if not self.can_sell(ticker):
            return False, f"Cannot sell {ticker} - not owned"
        
        shares_owned = self.holdings[ticker]['shares']
        if shares > shares_owned:
            return False, f"Cannot sell {shares} shares of {ticker} - only own {shares_owned}"
        
        proceeds = shares * price
        self.cash += proceeds
        
        # Calculate profit/loss
        avg_price = self.holdings[ticker]['avg_price']
        pnl = (price - avg_price) * shares
        
        remaining_shares = shares_owned - shares
        if remaining_shares == 0:
            del self.holdings[ticker]
        else:
            self.holdings[ticker]['shares'] = remaining_shares
        
        # Record trade
        self.trade_history.append({
            'date': datetime.now(),
            'ticker': ticker,
            'action': 'SELL',
            'shares': shares,
            'price': price,
            'total': proceeds,
            'pnl': pnl
        })
        
        return True, f"Sold {shares} shares of {ticker} at ${price:.2f} (P&L: ${pnl:+.2f})"
    
    def update_holdings_duration(self):
        """Update the holding duration for all positions."""
        current_date = datetime.now()
        for ticker in self.holdings:
            if 'entry_date' in self.holdings[ticker]:
                days_held = (current_date - self.holdings[ticker]['entry_date']).days
                self.holdings[ticker]['hold_days'] = days_held
    
    def get_portfolio_value(self, current_prices):
        """Calculate total portfolio value."""
        portfolio_value = self.cash
        for ticker, holding in self.holdings.items():
            if ticker in current_prices:
                portfolio_value += holding['shares'] * current_prices[ticker]
        return portfolio_value
    
    def get_portfolio_metrics(self, current_prices):
        """Get comprehensive portfolio metrics."""
        total_value = self.get_portfolio_value(current_prices)
        total_return = ((total_value - self.initial_capital) / self.initial_capital * 100)
        
        # Calculate position-level metrics
        positions = []
        for ticker, holding in self.holdings.items():
            if ticker in current_prices:
                current_price = current_prices[ticker]
                position_value = holding['shares'] * current_price
                position_return = ((current_price - holding['avg_price']) / holding['avg_price'] * 100)
                positions.append({
                    'ticker': ticker,
                    'shares': holding['shares'],
                    'avg_price': holding['avg_price'],
                    'current_price': current_price,
                    'position_value': position_value,
                    'return': position_return,
                    'hold_days': holding.get('hold_days', 0)
                })
        
        return {
            'total_value': total_value,
            'total_return': total_return,
            'cash': self.cash,
            'positions': positions,
            'num_positions': len(positions)
        }
    
    def print_status(self, current_prices=None):
        """Print current portfolio status."""
        print(f"\n=== PORTFOLIO STATUS ===")
        print(f"Cash: ${self.cash:,.2f}")
        print(f"Holdings: {len(self.holdings)} positions")
        
        if self.holdings:
            print("\nCurrent Positions:")
            for ticker, holding in self.holdings.items():
                current_price = current_prices.get(ticker, 0) if current_prices else 0
                position_value = holding['shares'] * current_price
                hold_days = holding.get('hold_days', 0)
                print(f"  {ticker}: {holding['shares']} shares @ ${holding['avg_price']:.2f} avg (Held: {hold_days} days)")
                if current_price > 0:
                    position_return = ((current_price - holding['avg_price']) / holding['avg_price'] * 100)
                    print(f"    Current Value: ${position_value:,.2f} | Return: {position_return:+.2f}%")
        
        if current_prices:
            metrics = self.get_portfolio_metrics(current_prices)
            print(f"\nTotal Portfolio Value: ${metrics['total_value']:,.2f}")
            print(f"Total Return: {metrics['total_return']:+.2f}%")

def get_recent_stock_data(tickers, days=200):
    """
    Download recent stock data for faster processing.
    """
    print(f"Downloading last {days} days of data for {len(tickers)} stocks...")
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    data = yf.download(
        tickers=tickers,
        start=start_date.strftime('%Y-%m-%d'),
        end=end_date.strftime('%Y-%m-%d'),
        interval='1d',
        group_by='ticker',
        auto_adjust=True,
        progress=False
    )
    
    if data is None or data.empty:
        raise ValueError("No data downloaded. Check internet connection.")
    
    dfs = []
    for ticker in tickers:
        try:
            if len(tickers) == 1:
                sub = data[['High', 'Low', 'Close', 'Volume']].copy()
            else:
                sub = data.xs(ticker, axis=1, level=0)[['High', 'Low', 'Close', 'Volume']].copy()
            sub['Ticker'] = ticker
            sub = sub.reset_index()
            dfs.append(sub)
        except KeyError:
            print(f"Warning: No data for {ticker}")
            continue
    
    if not dfs:
        raise ValueError("No valid data found for any ticker")
    
    df = pd.concat(dfs, ignore_index=True)
    return df

def calculate_indicators(df):
    """
    Calculate enhanced technical indicators for recent data.
    """
    # Simple Moving Averages
    df['SMA_20'] = df.groupby('Ticker')['Close'].transform(lambda x: x.rolling(20).mean())
    df['SMA_50'] = df.groupby('Ticker')['Close'].transform(lambda x: x.rolling(50).mean())
    df['SMA_200'] = df.groupby('Ticker')['Close'].transform(lambda x: x.rolling(200).mean())
    
    # Exponential Moving Averages for trend strength
    df['EMA_12'] = df.groupby('Ticker')['Close'].transform(lambda x: x.ewm(span=12, adjust=False).mean())
    df['EMA_26'] = df.groupby('Ticker')['Close'].transform(lambda x: x.ewm(span=26, adjust=False).mean())
    
    # RSI
    def calc_rsi(series):
        delta = series.diff()
        gain = delta.where(delta > 0, 0.0)
        loss = -delta.where(delta < 0, 0.0)
        avg_gain = gain.ewm(alpha=1/14, min_periods=14, adjust=False).mean()
        avg_loss = loss.ewm(alpha=1/14, min_periods=14, adjust=False).mean()
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    df['RSI_14'] = df.groupby('Ticker')['Close'].transform(calc_rsi)
    
    # MACD
    df['MACD'] = df['EMA_12'] - df['EMA_26']
    df['MACD_Signal'] = df.groupby('Ticker')['MACD'].transform(lambda x: x.ewm(span=9, adjust=False).mean())
    df['MACD_Histogram'] = df['MACD'] - df['MACD_Signal']
    
    # Bollinger Bands
    df['BB_Middle'] = df.groupby('Ticker')['Close'].transform(lambda x: x.rolling(20).mean())
    df['BB_Upper'] = df.groupby('Ticker')['Close'].transform(lambda x: x.rolling(20).mean() + 2 * x.rolling(20).std())
    df['BB_Lower'] = df.groupby('Ticker')['Close'].transform(lambda x: x.rolling(20).mean() - 2 * x.rolling(20).std())
    df['BB_Width'] = (df['BB_Upper'] - df['BB_Lower']) / df['BB_Middle']
    
    # Volatility indicators - fixed to avoid index issues
    df['ATR'] = df.groupby('Ticker')['Close'].transform(lambda x: calculate_atr_simple(x))
    df['Volatility_20'] = df.groupby('Ticker')['Close'].transform(lambda x: x.rolling(20).std() / x.rolling(20).mean())
    
    # Volume indicators
    df['Volume_SMA_20'] = df.groupby('Ticker')['Volume'].transform(lambda x: x.rolling(20).mean())
    df['Volume_Ratio'] = df['Volume'] / df['Volume_SMA_20']
    
    # Trend strength indicators - fixed to avoid index issues
    df['ADX'] = df.groupby('Ticker')['Close'].transform(lambda x: calculate_adx_simple(x))
    
    return df

def calculate_atr_simple(series):
    """Calculate Average True Range for volatility measurement using transform approach."""
    # For simplicity, use rolling standard deviation as volatility proxy
    # This avoids the complex ATR calculation that was causing index issues
    return series.rolling(14).std()

def calculate_adx_simple(series):
    """Calculate simplified trend strength indicator using transform approach."""
    # For simplicity, use price momentum as trend strength proxy
    # This avoids the complex ADX calculation that was causing index issues
    return series.pct_change(14).rolling(14).mean()

def detect_market_conditions(df):
    """
    Detect current market conditions based on the analysis findings.
    Returns: 'bull_market', 'bear_market', 'recovery', 'volatile', 'stable'
    """
    # Get market-wide indicators (using S&P 500 as proxy)
    sp500_data = yf.download('^GSPC', start=(datetime.now() - timedelta(days=100)).strftime('%Y-%m-%d'), 
                             end=datetime.now().strftime('%Y-%m-%d'), progress=False, auto_adjust=True)
    
    if sp500_data.empty:
        return 'stable'  # Default if can't get market data
    
    # Calculate market indicators
    sp500_data['SMA_20'] = sp500_data['Close'].rolling(20).mean()
    sp500_data['SMA_200'] = sp500_data['Close'].rolling(200).mean()
    sp500_data['Volatility'] = sp500_data['Close'].rolling(20).std() / sp500_data['Close'].rolling(20).mean()
    
    # Get the last valid values, handling NaN cases
    try:
        current_price = sp500_data['Close'].iloc[-1].item()
        sma_20 = sp500_data['SMA_20'].iloc[-1].item()
        sma_200 = sp500_data['SMA_200'].iloc[-1].item()
        volatility = sp500_data['Volatility'].iloc[-1].item()
    except (ValueError, TypeError):
        return 'stable'  # Default if data conversion fails
    
    # Check if we have valid data (not NaN or infinite)
    if (np.isnan(current_price) or np.isnan(sma_20) or np.isnan(sma_200) or np.isnan(volatility) or
        np.isinf(current_price) or np.isinf(sma_20) or np.isinf(sma_200) or np.isinf(volatility)):
        return 'stable'  # Default if data is incomplete
    
    # Market condition detection logic based on analysis findings
    if current_price > sma_20 and sma_20 > sma_200:
        if volatility > 0.03:  # High volatility
            return 'volatile'
        else:
            return 'bull_market'
    elif current_price < sma_20 and sma_20 < sma_200:
        # Check if this is a recovery from recent lows
        try:
            recent_low = sp500_data['Close'].rolling(20).min().iloc[-1].item()
            if not np.isnan(recent_low) and not np.isinf(recent_low) and current_price > recent_low * 1.1:  # 10% above recent low
                return 'recovery'
            else:
                return 'bear_market'
        except (ValueError, TypeError):
            return 'bear_market'
    elif volatility > 0.04:  # Very high volatility
        return 'volatile'
    else:
        return 'stable'

def analyze_portfolio(portfolio_tracker, risk_level: str = 'moderate'):
    """
    Enhanced portfolio analysis with market condition awareness and optimization.
    """
    
    # Stock tickers - diversified across sectors based on analysis
    tickers = [
        # Defense (performs well in various conditions)
        "LMT", "RTX", "NOC", "GD", "TXT",
        # Technology (strong in recoveries, mixed in volatility)
        "AAPL", "MSFT", "GOOG", "AMZN", "NVDA",
        # Energy (defensive, good in bear markets)
        "XOM", "CVX", "COP", "SLB", "EOG",
        # Healthcare (defensive, consistent)
        "AMGN", "GILD", "REGN", "BIIB", "VRTX"
    ]
    
    # Get recent data (more history for reliable SMA_200 and indicators)
    df = get_recent_stock_data(tickers, days=500)
    df = calculate_indicators(df)
    
    # Detect market conditions
    market_condition = detect_market_conditions(df)
    print(f"\n=== MARKET CONDITION DETECTED: {market_condition.upper()} ===")
    
    # Dynamic risk adjustment based on market conditions and analysis findings
    risk_allocation = get_dynamic_allocation(risk_level, market_condition)
    
    # Enhanced thresholds based on market conditions
    thresholds = get_dynamic_thresholds(risk_level, market_condition)
    
    # Update holdings duration
    portfolio_tracker.update_holdings_duration()
    
    # Only use the most recent day for each ticker
    df_recent = df.groupby('Ticker').tail(1).reset_index(drop=True)
    available_tickers = df_recent['Ticker'].unique().tolist()
    
    print(f"\n=== PORTFOLIO RECOMMENDATION FOR NEXT DAY ===")
    print(f"Risk Level: {risk_level.upper()}")
    print(f"Market Condition: {market_condition.upper()}")
    print(f"Available Stocks: {len(available_tickers)}")
    print("=" * 60)
    
    buy_recommendations = []
    sell_recommendations = []
    hold_recommendations = []
    current_prices = {}
    
    # Analyze each stock with enhanced scoring
    for _, latest in df_recent.iterrows():
        ticker = latest['Ticker']
        current_prices[ticker] = float(latest['Close'])
        
        # Enhanced scoring system based on market analysis findings
        score = calculate_enhanced_score(latest, market_condition, portfolio_tracker)
        
        # Determine action with market condition awareness
        action = determine_action(score, thresholds, portfolio_tracker, ticker, market_condition)
        
        # Calculate position size with market condition optimization
        position_size = calculate_position_size(portfolio_tracker, risk_allocation, score, 
                                             latest, market_condition, risk_level)
        
        recommendation = {
            'ticker': ticker,
            'action': action,
            'score': score,
            'price': float(latest['Close']),
            'shares': position_size['shares'],
            'dollar_amount': position_size['dollar_amount'],
            'rsi': float(latest['RSI_14']) if not np.isnan(latest['RSI_14']) else 50,
            'market_condition': market_condition,
            'confidence': position_size['confidence']
        }
        
        if action == 'BUY':
            buy_recommendations.append(recommendation)
        elif action == 'SELL':
            sell_recommendations.append(recommendation)
        else:
            hold_recommendations.append(recommendation)
    
    # Print recommendations with market context
    print_recommendations_with_context(buy_recommendations, sell_recommendations, 
                                     hold_recommendations, market_condition)
    
    return buy_recommendations, sell_recommendations, hold_recommendations, current_prices

def get_dynamic_allocation(risk_level, market_condition):
    """
    Dynamic allocation based on market conditions and analysis findings.
    """
    base_allocation = {
        'low': 0.03,
        'moderate': 0.05,
        'high': 0.08
    }
    
    # Market condition adjustments based on analysis
    condition_multipliers = {
        'bull_market': 1.1,      # Normal to slightly increased allocation in bull markets
        'bear_market': 1.2,      # Increase allocation in bear markets (excels)
        'recovery': 1.3,         # Increase allocation in recoveries (excels)
        'volatile': 0.6,         # Reduce allocation in volatility (struggles)
        'stable': 1.0            # Normal allocation in stable conditions
    }
    
    adjusted_allocation = {}
    for level in base_allocation:
        adjusted_allocation[level] = base_allocation[level] * condition_multipliers[market_condition]
    
    return adjusted_allocation

def get_dynamic_thresholds(risk_level, market_condition):
    """
    Dynamic thresholds based on market conditions and analysis findings.
    """
    base_thresholds = {
        'low': {'rsi_buy': 40, 'rsi_sell': 60, 'score_threshold': 0.18},
        'moderate': {'rsi_buy': 35, 'rsi_sell': 65, 'score_threshold': 0.12},
        'high': {'rsi_buy': 30, 'rsi_sell': 70, 'score_threshold': 0.08}
    }
    
    thresholds = base_thresholds[risk_level].copy()
    
    # Adjust thresholds based on market conditions
    if market_condition == 'bull_market':
        # More conservative in bull markets (tend to underperform)
        thresholds['rsi_buy'] += 5
        thresholds['rsi_sell'] -= 5
        thresholds['score_threshold'] += 0.00  # removed bull add-on
    elif market_condition == 'bear_market':
        # More aggressive in bear markets (excel)
        thresholds['rsi_buy'] -= 5
        thresholds['rsi_sell'] += 5
        thresholds['score_threshold'] -= 0.05
    elif market_condition == 'recovery':
        # Optimized for recovery periods (excel)
        thresholds['rsi_buy'] -= 3
        thresholds['rsi_sell'] += 3
        thresholds['score_threshold'] -= 0.05
    elif market_condition == 'volatile':
        # More conservative in volatile periods (struggle)
        thresholds['rsi_buy'] += 8
        thresholds['rsi_sell'] -= 8
        thresholds['score_threshold'] += 0.08
    
    return thresholds

def calculate_enhanced_score(row, market_condition, portfolio_tracker):
    """
    Enhanced scoring system incorporating market analysis findings.
    """
    # RSI Analysis with market condition awareness
    rsi = float(row['RSI_14']) if not np.isnan(row['RSI_14']) else 50
    
    if market_condition == 'bull_market':
        # More conservative RSI interpretation in bull markets
        if rsi < 30:
            rsi_signal = 0.8
        elif rsi < 40:
            rsi_signal = 0.4
        elif rsi > 80:
            rsi_signal = -0.8
        elif rsi > 70:
            rsi_signal = -0.4
        else:
            rsi_signal = 0
    elif market_condition == 'bear_market':
        # More aggressive RSI interpretation in bear markets
        if rsi < 25:
            rsi_signal = 1.0
        elif rsi < 35:
            rsi_signal = 0.6
        elif rsi > 75:
            rsi_signal = -1.0
        elif rsi > 65:
            rsi_signal = -0.6
        else:
            rsi_signal = 0
    else:
        # Standard RSI interpretation
        if rsi < 30:
            rsi_signal = 1.0
        elif rsi < 40:
            rsi_signal = 0.5
        elif rsi > 70:
            rsi_signal = -1.0
        elif rsi > 60:
            rsi_signal = -0.5
        else:
            rsi_signal = 0
    
    # Enhanced Moving Average Analysis
    price = float(row['Close'])
    sma_20 = float(row['SMA_20'])
    sma_50 = float(row['SMA_50'])
    sma_200 = float(row['SMA_200'])
    
    if not (np.isnan(sma_20) or np.isnan(sma_50) or np.isnan(sma_200)):
        # Trend strength scoring
        if price > sma_20 > sma_50 > sma_200:
            ma_signal = 1.0  # Strong uptrend
        elif price > sma_20 > sma_50 and sma_50 > sma_200:
            ma_signal = 0.7  # Moderate uptrend
        elif price > sma_20 and sma_20 > sma_200:
            ma_signal = 0.4  # Weak uptrend
        elif price < sma_20 < sma_50 < sma_200:
            ma_signal = -1.0  # Strong downtrend
        elif price < sma_20 < sma_50 and sma_50 < sma_200:
            ma_signal = -0.7  # Moderate downtrend
        elif price < sma_20 and sma_20 < sma_200:
            ma_signal = -0.4  # Weak downtrend
        else:
            ma_signal = 0  # Mixed signals
    else:
        ma_signal = 0
    
    # Enhanced MACD Analysis
    macd = float(row['MACD'])
    macd_signal = float(row['MACD_Signal'])
    macd_hist = float(row['MACD_Histogram'])
    
    if not (np.isnan(macd) or np.isnan(macd_signal)):
        if macd > macd_signal and macd_hist > 0:
            macd_signal_value = 1.0  # Strong bullish momentum
        elif macd > macd_signal:
            macd_signal_value = 0.5  # Weak bullish momentum
        elif macd < macd_signal and macd_hist < 0:
            macd_signal_value = -1.0  # Strong bearish momentum
        elif macd < macd_signal:
            macd_signal_value = -0.5  # Weak bearish momentum
        else:
            macd_signal_value = 0
    else:
        macd_signal_value = 0
    
    # Enhanced Bollinger Bands Analysis
    bb_upper = float(row['BB_Upper'])
    bb_lower = float(row['BB_Lower'])
    bb_width = float(row['BB_Width'])
    
    if not (np.isnan(bb_upper) or np.isnan(bb_lower)):
        if price <= bb_lower:
            bb_signal = 1.0  # Oversold
        elif price >= bb_upper:
            bb_signal = -1.0  # Overbought
        else:
            # Consider BB width for volatility context
            if bb_width > 0.1:  # High volatility
                bb_signal = 0  # Neutral in high volatility
            else:
                bb_signal = 0  # Neutral
    else:
        bb_signal = 0
    
    # Volatility adjustment
    volatility = float(row['Volatility_20']) if not np.isnan(row['Volatility_20']) else 0.02
    volatility_multiplier = 1.0
    if market_condition == 'volatile' and volatility > 0.04:
        volatility_multiplier = 0.7  # Reduce signal strength in high volatility
    
    # Volume confirmation
    volume_ratio = float(row['Volume_Ratio']) if not np.isnan(row['Volume_Ratio']) else 1.0
    # Center around 1.0 (neutral), cap to [0.5, 1.5], then normalize to ~[0.5, 1.5]
    volume_ratio_capped = max(0.5, min(volume_ratio, 1.5))
    volume_multiplier = volume_ratio_capped  # 1.0 when volume ~ average
    
    # Trend strength confirmation
    adx = float(row['ADX']) if not np.isnan(row['ADX']) else 0.25
    # Rescale simplified ADX proxy (pct_change rolling mean) into [0,1] with a baseline
    # Typical daily pct_change rolling mean is near 0; use absolute value and scale up
    trend_strength = max(0.0, min(abs(adx) * 20.0, 1.0))  # 0.05 -> 1.0 cap
    
    # Calculate composite score with market condition weighting
    base_score = (rsi_signal * 0.25 + ma_signal * 0.30 + macd_signal_value * 0.20 + bb_signal * 0.15)
    
    # Apply market condition adjustments
    adjusted_score = base_score * volatility_multiplier * volume_multiplier * trend_strength
    
    return adjusted_score

def determine_action(score, thresholds, portfolio_tracker, ticker, market_condition):
    """
    Determine action with market condition awareness and holding duration consideration.
    """
    threshold = thresholds['score_threshold']
    
    # Check if we should hold longer based on market analysis findings
    if ticker in portfolio_tracker.holdings:
        hold_days = portfolio_tracker.get_holding_duration(ticker)
        
        # Long-term holding strategy based on analysis (strategy excels in long-term)
        if hold_days < 30 and market_condition in ['recovery', 'stable']:
            # Hold longer in favorable conditions
            if abs(score) < threshold * 1.5:
                return 'HOLD'
        elif hold_days < 60 and market_condition == 'bear_market':
            # Hold longer in bear markets (strategy excels)
            if abs(score) < threshold * 2.0:
                return 'HOLD'
    
    # Standard action determination
    if score >= threshold:
        return 'BUY'
    elif score <= -threshold and portfolio_tracker.can_sell(ticker):
        return 'SELL'
    else:
        return 'HOLD'

def calculate_position_size(portfolio_tracker, risk_allocation, score, row, market_condition, risk_level):
    """
    Calculate position size with market condition optimization.
    """
    base_allocation = portfolio_tracker.cash * risk_allocation[risk_level]
    signal_strength = abs(score)
    
    # Market condition adjustments
    if market_condition == 'bull_market':
        # Reduce position sizes in bull markets (tend to underperform)
        base_allocation *= 0.7
    elif market_condition == 'bear_market':
        # Increase position sizes in bear markets (excel)
        base_allocation *= 1.3
    elif market_condition == 'recovery':
        # Increase position sizes in recoveries (excel)
        base_allocation *= 1.4
    elif market_condition == 'volatile':
        # Reduce position sizes in volatile periods (struggle)
        base_allocation *= 0.5
    
    # Signal strength multiplier
    if signal_strength >= 0.7:
        multiplier = 1.5  # Strong signal
    elif signal_strength >= 0.4:
        multiplier = 1.0  # Moderate signal
    else:
        multiplier = 0.5  # Weak signal
    
    price = float(row['Close'])
    dollar_amount = base_allocation * multiplier * signal_strength
    shares = int(dollar_amount / price) if price > 0 else 0
    actual_dollars = shares * price
    
    # Confidence level based on signal strength and market condition
    confidence = min(signal_strength * 100, 100)
    
    return {
        'shares': shares,
        'dollar_amount': actual_dollars,
        'confidence': confidence
    }

def print_recommendations_with_context(buy_recs, sell_recs, hold_recs, market_condition):
    """
    Print recommendations with market condition context and analysis insights.
    """
    market_insights = {
        'bull_market': "Strategy tends to underperform in strong bull markets - consider reduced allocations",
        'bear_market': "Strategy excels in bear markets - aggressive positioning recommended",
        'recovery': "Strategy shows excellent performance in recovery periods - optimal for current conditions",
        'volatile': "Strategy struggles in volatile periods - conservative approach recommended",
        'stable': "Strategy performs well in stable conditions - standard allocations appropriate"
    }
    
    print(f"\n=== MARKET INSIGHT ===")
    print(market_insights[market_condition])
    
    for action, recommendations in [('BUY', buy_recs), ('SELL', sell_recs), ('HOLD', hold_recs)]:
        if recommendations:
            print(f"\n{action} RECOMMENDATIONS:")
            print("-" * 40)
            
            # Sort by score
            recommendations.sort(key=lambda x: abs(x['score']), reverse=True)
            
            for rec in recommendations:
                if rec['shares'] > 0:
                    print(f"{rec['ticker']:6} | Score: {rec['score']:6.3f} | "
                          f"Shares: {rec['shares']:4d} | "
                          f"Amount: ${rec['dollar_amount']:8,.0f} | "
                          f"Price: ${rec['price']:8.2f} | "
                          f"Confidence: {rec['confidence']:5.1f}%")
                else:
                    print(f"{rec['ticker']:6} | Score: {rec['score']:6.3f} | "
                          f"No position | Price: ${rec['price']:8.2f} | "
                          f"Confidence: {rec['confidence']:5.1f}%")

def execute_recommendations(portfolio_tracker, buy_recs, sell_recs, current_prices):
    """
    Execute the buy and sell recommendations.
    """
    print(f"\n=== EXECUTING TRADES ===")
    
    # Execute sells first (to free up cash)
    for rec in sell_recs:
        if rec['shares'] > 0:
            success, message = portfolio_tracker.execute_sell(
                rec['ticker'], rec['shares'], rec['price']
            )
            if success:
                print(f"✓ {message}")
            else:
                print(f"✗ {message}")
    
    # Execute buys
    for rec in buy_recs:
        if rec['shares'] > 0:
            success, message = portfolio_tracker.execute_buy(
                rec['ticker'], rec['shares'], rec['price']
            )
            if success:
                print(f"✓ {message}")
            else:
                print(f"✗ {message}")
    
    # Print portfolio status after trades
    portfolio_tracker.print_status(current_prices)

# Example usage
def test_run():
    # Initialize portfolio with $100,000
    portfolio = PortfolioTracker(100000)
    risk_level = 'moderate'
    
    print("=== DAY 1 ===")
    buy_recs, sell_recs, hold_recs, current_prices = analyze_portfolio(portfolio, risk_level)
    execute_recommendations(portfolio, buy_recs, sell_recs, current_prices)
    
    print("\n" + "="*60)
    print("=== DAY 2 ===")
    buy_recs, sell_recs, hold_recs, current_prices = analyze_portfolio(portfolio, risk_level)
    execute_recommendations(portfolio, buy_recs, sell_recs, current_prices)

if __name__ == "__main__":
    # For testing
    #test_run()
    
    # For interactive use
    while True:
        try:
            capital = float(input("Enter the capital you want to invest (e.g. 100000): "))
            break
        except ValueError:
            print("Please enter a valid number.")
    
    risk_level = ''
    while risk_level not in ['low', 'moderate', 'high']:
        risk_level = input("Enter your risk level (low, moderate, high): ").strip().lower()
        if risk_level not in ['low', 'moderate', 'high']:
            print("Please enter 'low', 'moderate', or 'high'.")
    
    portfolio = PortfolioTracker(capital)
    buy_recs, sell_recs, hold_recs, current_prices = analyze_portfolio(portfolio, risk_level)
    execute_recommendations(portfolio, buy_recs, sell_recs, current_prices)
