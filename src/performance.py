import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
try:
    from .algorithm import PortfolioTracker  # package context
except Exception:
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
    from src.algorithm import PortfolioTracker  # script context

class PerformanceTester:
    """
    Ultra-fast backtesting framework optimized for speed.
    """
    
    def __init__(self, initial_capital=100000, tickers=None):
        self.initial_capital = initial_capital
        self.tickers = tickers or [
            "LMT", "RTX", "NOC", "GD", "TXT",
            "AAPL", "MSFT", "GOOG", "AMZN", "NVDA",
            "XOM", "CVX", "COP", "SLB", "EOG",
            "AMGN", "GILD", "REGN", "BIIB", "VRTX"
        ]
    
    def get_data(self, start_date, end_date):
        """Download and prepare all data at once."""
        print(f"Downloading data from {start_date} to {end_date}")
        
        # Download all data
        data = yf.download(
            tickers=self.tickers,
            start=start_date,
            end=end_date,
            interval='1d',
            group_by='ticker',
            auto_adjust=True,
            progress=False
        )
        
        if data is None or data.empty:
            raise ValueError("No data downloaded")
        
        # Process into long format
        dfs = []
        for ticker in self.tickers:
            try:
                if len(self.tickers) == 1:
                    sub = data[['High', 'Low', 'Close']].copy()
                else:
                    sub = data.xs(ticker, axis=1, level=0)[['High', 'Low', 'Close']].copy()
                sub['Ticker'] = ticker
                sub = sub.reset_index()
                dfs.append(sub)
            except (KeyError, AttributeError):
                continue
        
        df = pd.concat(dfs, ignore_index=True)
        
        # Calculate indicators vectorized
        print("Calculating indicators...")
        grp = df.groupby('Ticker')
        
        # Basic indicators only
        df['SMA_20'] = grp['Close'].transform(lambda x: x.rolling(20).mean())
        df['SMA_200'] = grp['Close'].transform(lambda x: x.rolling(200).mean())
        df['RSI_14'] = grp['Close'].transform(self._calc_rsi)
        
        return df
    
    def get_sp500_data(self, start_date, end_date):
        """Download S&P 500 data for benchmark comparison."""
        print("Downloading S&P 500 benchmark data...")
        
        try:
            sp500_data = yf.download(
                tickers='^GSPC',
                start=start_date,
                end=end_date,
                interval='1d',
                auto_adjust=True,
                progress=False
            )
            
            if sp500_data is None or sp500_data.empty:
                print("Warning: Could not download S&P 500 data")
                return None
            
            # Handle multi-level columns
            close_prices = sp500_data['Close']
            if isinstance(close_prices, pd.DataFrame):
                close_prices = close_prices.iloc[:, 0]  # Take first column if multi-level
            
            # Remove any NaN values
            sp500_data = sp500_data.dropna()
            
            if len(sp500_data) == 0:
                print("Warning: No valid S&P 500 data after cleaning")
                return None
            
            print(f"S&P 500 data downloaded: {len(sp500_data)} days from {sp500_data.index[0]} to {sp500_data.index[-1]}")
            
            # Calculate daily returns
            sp500_data['Daily_Return'] = close_prices.pct_change()
            return sp500_data
            
        except Exception as e:
            print(f"Error downloading S&P 500 data: {e}")
            return None
    
    def _calc_rsi(self, series):
        """Calculate RSI vectorized."""
        delta = series.diff()
        gain = delta.where(delta > 0, 0.0)
        loss = -delta.where(delta < 0, 0.0)
        avg_gain = gain.ewm(alpha=1/14, min_periods=14, adjust=False).mean()
        avg_loss = loss.ewm(alpha=1/14, min_periods=14, adjust=False).mean()
        rs = avg_gain / avg_loss
        return 100 - (100 / (1 + rs))
    
    def backtest(self, start_date, end_date, risk_level='moderate', show_progress=True):
        """Ultra-fast backtest."""
        print(f"Starting backtest: {start_date} to {end_date}")
        
        # Get data
        df = self.get_data(start_date, end_date)
        sp500_data = self.get_sp500_data(start_date, end_date)
        
        # Create wide price table
        price_wide = df.pivot(index='Date', columns='Ticker', values='Close')
        
        # Pre-calculate all signals
        print("Calculating signals...")
        df = self._calculate_signals(df, risk_level)
        
        # Initialize portfolio
        portfolio = PortfolioTracker(self.initial_capital)
        
        # Get dates
        dates = sorted(df['Date'].unique())
        
        # Track results
        portfolio_values = []
        daily_returns = []
        trade_count = 0
        winning_days = 0
        
        # Risk parameters
        allocation = {'low': 0.03, 'moderate': 0.05, 'high': 0.08}[risk_level]
        threshold = {'low': 0.3, 'moderate': 0.2, 'high': 0.15}[risk_level]
        min_hold_days = 2  # minimum days to hold before selling
        position_entry_index = {}  # track entry index per ticker
        
        # Main backtest loop
        total_dates = len(dates)
        for i, date in enumerate(dates):
            if show_progress and i % 100 == 0:
                print(f"Progress: {i/total_dates*100:.1f}%")
            
            # Get current data
            current_data = df[df['Date'] == date]
            if current_data.empty:
                continue
            
            # Get current prices
            current_prices = price_wide.loc[date].to_dict()
            
            # Check for trades (simplified logic)
            for _, row in current_data.iterrows():
                ticker = row['Ticker']
                score = row['score']
                price = row['Close']
                
                if score >= threshold and portfolio.cash > 1000:
                    # Buy if not already holding; record entry index
                    if portfolio.get_shares_owned(ticker) == 0:
                        shares = int((portfolio.cash * allocation * abs(score)) / price)
                        if shares > 0:
                            portfolio.execute_buy(ticker, shares, price)
                            position_entry_index[ticker] = i
                            trade_count += 1
                
                elif score <= -threshold and portfolio.can_sell(ticker):
                    # Sell only if min_hold_days satisfied; allow full exit
                    entry_idx = position_entry_index.get(ticker, None)
                    if entry_idx is None or (i - entry_idx) >= min_hold_days:
                        shares_owned = portfolio.get_shares_owned(ticker)
                        shares = shares_owned  # allow full sell
                        if shares > 0:
                            portfolio.execute_sell(ticker, shares, price)
                            trade_count += 1
                            position_entry_index.pop(ticker, None)
            
            # Calculate portfolio value
            portfolio_value = portfolio.get_portfolio_value(current_prices)
            portfolio_values.append(portfolio_value)
            
            # Calculate daily return
            if i > 0:
                daily_return = (portfolio_value - portfolio_values[-2]) / portfolio_values[-2]
                daily_returns.append(daily_return)
                
                # Count winning days
                if daily_return > 0:
                    winning_days += 1
            else:
                daily_returns.append(0.0)
        
        # Calculate metrics
        final_value = portfolio_values[-1]
        total_return = (final_value - self.initial_capital) / self.initial_capital
        
        # Calculate annualized return (only for periods >= 1 year)
        days_in_period = len(daily_returns)
        min_days_for_annualized = 252  # 1 year of trading days
        
        if days_in_period >= min_days_for_annualized:
            # Use geometric mean for proper annualization
            annualized_return = (final_value / self.initial_capital) ** (252 / days_in_period) - 1
            annualized_reliable = True
        else:
            annualized_return = 0
            annualized_reliable = False
        
        # Calculate volatility using logarithmic returns for better statistical properties
        if len(daily_returns) > 1:
            # Convert simple returns to log returns for volatility calculation
            log_returns = np.log(np.array(daily_returns) + 1)
            volatility = np.std(log_returns) * np.sqrt(252)
        else:
            volatility = 0
        
        # Calculate Sharpe ratio with proper risk-free rate
        # Use 3-month Treasury yield as proxy for risk-free rate (simplified)
        risk_free_rate = 0.05  # 5% annual rate as approximation
        
        # Determine if we have enough data for reliable Sharpe ratio
        min_days_for_sharpe = 252  # At least 1 year of data
        days_available = len(daily_returns)
        
        if days_available >= min_days_for_sharpe and volatility > 0:
            sharpe = (annualized_return - risk_free_rate) / volatility
            sharpe_reliable = True
        else:
            sharpe = 0.0
            sharpe_reliable = False
            if days_available < min_days_for_sharpe:
                print(f"Warning: Sharpe ratio not calculated - only {days_available} trading days available (minimum 252 days required)")
            elif volatility == 0:
                print("Warning: Sharpe ratio not calculated - zero volatility detected")
        
        # Calculate win ratio based on actual trades, not daily returns
        # For now, use daily returns as proxy since we don't track individual trades
        win_ratio = winning_days / len(daily_returns) if daily_returns else 0
        
        # Calculate maximum drawdown
        peak = portfolio_values[0]
        max_drawdown = 0
        for value in portfolio_values:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        
        # Calculate excess returns vs S&P 500
        excess_return = 0
        sp500_total_return = 0
        if sp500_data is not None and not sp500_data.empty and len(sp500_data) > 1:
            try:
                # Calculate S&P 500 total return for the period
                close_prices = sp500_data['Close']
                if isinstance(close_prices, pd.DataFrame):
                    close_prices = close_prices.iloc[:, 0]  # Take first column if multi-level
                
                sp500_start = close_prices.iloc[0]
                sp500_end = close_prices.iloc[-1]
                
                if sp500_start > 0 and sp500_end > 0:
                    sp500_total_return = (sp500_end - sp500_start) / sp500_start
                    excess_return = total_return - sp500_total_return
                    print(f"S&P 500: {sp500_start:.2f} -> {sp500_end:.2f} = {sp500_total_return:.2%}")
                else:
                    print("Warning: Invalid S&P 500 price data")
            except Exception as e:
                print(f"Error calculating S&P 500 returns: {e}")
        else:
            print("Warning: No valid S&P 500 data available for comparison")
        
        return {
            'total_return': total_return,
            'annualized_return': annualized_return,
            'annualized_reliable': annualized_reliable,
            'volatility': volatility,
            'sharpe_ratio': sharpe,
            'sharpe_reliable': sharpe_reliable,
            'final_value': final_value,
            'trade_count': trade_count,
            'portfolio_values': portfolio_values,
            'daily_returns': daily_returns,
            'win_ratio': win_ratio,
            'excess_return': excess_return,
            'sp500_return': sp500_total_return,
            'max_drawdown': max_drawdown
        }
    
    def _calculate_signals(self, df, risk_level):
        """Calculate all signals vectorized."""
        # RSI signals
        rsi_buy = {'low': 35, 'moderate': 30, 'high': 25}[risk_level]
        rsi_sell = {'low': 65, 'moderate': 70, 'high': 75}[risk_level]
        
        df['rsi_signal'] = np.where(df['RSI_14'] < rsi_buy, 1,
                                   np.where(df['RSI_14'] > rsi_sell, -1, 0))
        
        # Moving average signals
        bullish_ma = (df['Close'] > df['SMA_20']) & (df['SMA_20'] > df['SMA_200'])
        bearish_ma = (df['Close'] < df['SMA_20']) & (df['SMA_20'] < df['SMA_200'])
        df['ma_signal'] = np.where(bullish_ma, 1, np.where(bearish_ma, -1, 0))
        
        # Composite score
        df['score'] = df['rsi_signal'] * 0.6 + df['ma_signal'] * 0.4
        
        return df
    
    def test_market_conditions(self, risk_level='moderate'):
        """Test performance across different market conditions and time periods."""
        print(f"\n{'='*60}")
        print("COMPREHENSIVE MARKET CONDITION TESTING")
        print(f"{'='*60}")
        
        # Define different market periods
        market_periods = {
            # Long-term periods
            'Long-term (10 years)': ('2014-01-01', '2024-01-01'),
            'Long-term (5 years)': ('2019-01-01', '2024-01-01'),
            
            # Bull market periods
            'Bull Market 2017-2019': ('2017-01-01', '2019-12-31'),
            'Bull Market 2020-2021': ('2020-04-01', '2021-12-31'),
            'Bull Market 2023': ('2023-01-01', '2023-12-31'),
            
            # Bear market periods
            'Bear Market 2018': ('2018-01-01', '2018-12-31'),
            'Bear Market 2020 Crash': ('2020-02-01', '2020-03-31'),
            'Bear Market 2022': ('2022-01-01', '2022-12-31'),
            
            # Recovery periods
            'Recovery 2009-2010': ('2009-03-01', '2010-12-31'),
            'Recovery 2020-2021': ('2020-04-01', '2021-06-30'),
            
            # Volatile periods
            'Volatile 2015-2016': ('2015-08-01', '2016-02-29'),
            'Volatile 2018-2019': ('2018-10-01', '2019-06-30'),
            'Volatile 2020': ('2020-01-01', '2020-12-31'),
            
            # Recent periods
            'Recent 2 years': ('2022-01-01', '2024-01-01'),
            'Recent 1 year': ('2023-01-01', '2024-01-01'),
            'Recent 6 months': ('2023-07-01', '2024-01-01'),
        }
        
        results_summary = []
        
        for period_name, (start_date, end_date) in market_periods.items():
            print(f"\n{'='*50}")
            print(f"Testing: {period_name}")
            print(f"Period: {start_date} to {end_date}")
            print(f"{'='*50}")
            
            try:
                results = self.backtest(start_date, end_date, risk_level, show_progress=False)
                results['period_name'] = period_name
                results['start_date'] = start_date
                results['end_date'] = end_date
                results['risk_level'] = risk_level
                
                # Calculate additional metrics
                days_in_period = len(results['daily_returns'])
                results['days_in_period'] = days_in_period
                
                # Calculate Calmar ratio (annualized return / max drawdown)
                if results['annualized_reliable'] and results['max_drawdown'] > 0:
                    results['calmar_ratio'] = results['annualized_return'] / results['max_drawdown']
                else:
                    results['calmar_ratio'] = 0
                
                # Calculate Sortino ratio (using downside deviation)
                if len(results['daily_returns']) > 1:
                    returns_array = np.array(results['daily_returns'])
                    downside_returns = returns_array[returns_array < 0]
                    if len(downside_returns) > 0:
                        downside_deviation = np.std(downside_returns) * np.sqrt(252)
                        if downside_deviation > 0 and results['annualized_reliable']:
                            results['sortino_ratio'] = (results['annualized_return'] - 0.05) / downside_deviation
                        else:
                            results['sortino_ratio'] = 0
                    else:
                        results['sortino_ratio'] = 0
                else:
                    results['sortino_ratio'] = 0
                
                results_summary.append(results)
                
                # Print results for this period
                self.print_detailed_results(results)
                
            except Exception as e:
                print(f"Error testing {period_name}: {e}")
                continue
        
        # Print comprehensive summary
        self.print_comprehensive_summary(results_summary)
        
        return results_summary
    
    def print_detailed_results(self, results):
        """Print detailed results for a single period."""
        print(f"\nResults for {results['period_name']}:")
        print(f"Period: {results['start_date']} to {results['end_date']} ({results['days_in_period']} days)")
        print(f"Risk Level: {results['risk_level']}")
        print(f"Total Return: {results['total_return']:.2%}")
        
        if results['annualized_reliable']:
            print(f"Annualized Return: {results['annualized_return']:.2%}")
        else:
            print(f"Annualized Return: N/A (period < 1 year)")
        
        print(f"Volatility: {results['volatility']:.2%}")
        print(f"Max Drawdown: {results['max_drawdown']:.2%}")
        
        if results['sharpe_reliable']:
            print(f"Sharpe Ratio: {results['sharpe_ratio']:.2f}")
        else:
            print(f"Sharpe Ratio: N/A")
        
        if results['calmar_ratio'] > 0:
            print(f"Calmar Ratio: {results['calmar_ratio']:.2f}")
        
        if results['sortino_ratio'] > 0:
            print(f"Sortino Ratio: {results['sortino_ratio']:.2f}")
        
        print(f"Win Ratio: {results['win_ratio']:.2%}")
        print(f"Total Trades: {results['trade_count']}")
        print(f"Final Value: ${results['final_value']:,.0f}")
        
        if results['sp500_return'] != 0:
            print(f"S&P 500 Return: {results['sp500_return']:.2%}")
            print(f"Excess Return: {results['excess_return']:+.2%}")
    
    def print_comprehensive_summary(self, results_summary):
        """Print comprehensive summary across all periods."""
        print(f"\n{'='*80}")
        print("COMPREHENSIVE PERFORMANCE SUMMARY")
        print(f"{'='*80}")
        
        if not results_summary:
            print("No results to summarize.")
            return
        
        # Calculate averages for different categories
        categories = {
            'Long-term': [r for r in results_summary if 'Long-term' in r['period_name']],
            'Bull Markets': [r for r in results_summary if 'Bull Market' in r['period_name']],
            'Bear Markets': [r for r in results_summary if 'Bear Market' in r['period_name']],
            'Recovery': [r for r in results_summary if 'Recovery' in r['period_name']],
            'Volatile': [r for r in results_summary if 'Volatile' in r['period_name']],
            'Recent': [r for r in results_summary if 'Recent' in r['period_name']]
        }
        
        for category, periods in categories.items():
            if periods:
                print(f"\n{category.upper()} PERIODS:")
                print("-" * 40)
                
                avg_return = np.mean([r['total_return'] for r in periods])
                avg_annualized = np.mean([r['annualized_return'] for r in periods if r['annualized_reliable']])
                avg_volatility = np.mean([r['volatility'] for r in periods])
                avg_drawdown = np.mean([r['max_drawdown'] for r in periods])
                avg_sharpe = np.mean([r['sharpe_ratio'] for r in periods if r['sharpe_reliable']])
                avg_excess = np.mean([r['excess_return'] for r in periods if r['excess_return'] != 0])
                
                print(f"Average Total Return: {avg_return:.2%}")
                if avg_annualized != 0:
                    print(f"Average Annualized Return: {avg_annualized:.2%}")
                print(f"Average Volatility: {avg_volatility:.2%}")
                print(f"Average Max Drawdown: {avg_drawdown:.2%}")
                if avg_sharpe != 0:
                    print(f"Average Sharpe Ratio: {avg_sharpe:.2f}")
                if avg_excess != 0:
                    print(f"Average Excess Return: {avg_excess:+.2%}")
                
                print(f"Number of periods: {len(periods)}")
        
        # Overall statistics
        print(f"\n{'='*80}")
        print("OVERALL STATISTICS")
        print(f"{'='*80}")
        
        all_returns = [r['total_return'] for r in results_summary]
        all_annualized = [r['annualized_return'] for r in results_summary if r['annualized_reliable']]
        all_excess = [r['excess_return'] for r in results_summary if r['excess_return'] != 0]
        
        print(f"Total periods tested: {len(results_summary)}")
        print(f"Average Total Return: {np.mean(all_returns):.2%}")
        print(f"Best Total Return: {max(all_returns):.2%}")
        print(f"Worst Total Return: {min(all_returns):.2%}")
        
        if all_annualized:
            print(f"Average Annualized Return: {np.mean(all_annualized):.2%}")
            print(f"Best Annualized Return: {max(all_annualized):.2%}")
            print(f"Worst Annualized Return: {min(all_annualized):.2%}")
        
        if all_excess:
            print(f"Average Excess Return: {np.mean(all_excess):+.2%}")
            print(f"Best Excess Return: {max(all_excess):+.2%}")
            print(f"Worst Excess Return: {min(all_excess):+.2%}")
        
        # Count positive vs negative returns
        positive_returns = sum(1 for r in all_returns if r > 0)
        print(f"Positive Return Periods: {positive_returns}/{len(all_returns)} ({positive_returns/len(all_returns)*100:.1f}%)")
        
        if all_excess:
            positive_excess = sum(1 for r in all_excess if r > 0)
            print(f"Outperforming S&P 500: {positive_excess}/{len(all_excess)} ({positive_excess/len(all_excess)*100:.1f}%)")
    
    def print_results(self, results):
        """Print concise results."""
        print(f"\n{'='*40}")
        print("BACKTEST RESULTS")
        print(f"{'='*40}")
        print(f"Total Return: {results['total_return']:.2%}")
        
        # Handle annualized return display based on reliability
        if results['annualized_reliable']:
            print(f"Annualized Return: {results['annualized_return']:.2%}")
        else:
            print(f"Annualized Return: N/A (period < 1 year)")
        
        print(f"Volatility: {results['volatility']:.2%}")
        
        # Handle Sharpe ratio display based on reliability
        if results['sharpe_reliable']:
            print(f"Sharpe Ratio: {results['sharpe_ratio']:.2f}")
        else:
            print(f"Sharpe Ratio: N/A (insufficient data)")
        
        print(f"Win Ratio: {results['win_ratio']:.2%}")
        print(f"Max Drawdown: {results['max_drawdown']:.2%}")
        print(f"Final Value: ${results['final_value']:,.0f}")
        print(f"Total Trades: {results['trade_count']}")
        
        if results['sp500_return'] != 0:
            print(f"S&P 500 Return: {results['sp500_return']:.2%}")
            print(f"Excess Return: {results['excess_return']:+.2%}")
        
        # Add data sufficiency note
        days_available = len(results['daily_returns'])
        if days_available < 252:
            print(f"\nNote: {days_available} trading days available - consider longer periods for more reliable risk metrics")
        
        print(f"{'='*40}")


def main():
    """Comprehensive market condition testing."""
    tester = PerformanceTester(initial_capital=100000)
    
    # Test different risk levels
    risk_levels = ['low', 'moderate', 'high']
    
    for risk_level in risk_levels:
        print(f"\n{'='*80}")
        print(f"TESTING {risk_level.upper()} RISK LEVEL")
        print(f"{'='*80}")
        
        results = tester.test_market_conditions(risk_level=risk_level)
        
        # Save results to file
        import json
        from datetime import datetime
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"backtest_results_{risk_level}_{timestamp}.json"
        
        # Convert numpy types to native Python types for JSON serialization
        serializable_results = []
        for result in results:
            serializable_result = {}
            for key, value in result.items():
                if isinstance(value, (np.integer, np.floating)):
                    serializable_result[key] = float(value)
                elif isinstance(value, np.ndarray):
                    serializable_result[key] = value.tolist()
                else:
                    serializable_result[key] = value
            serializable_results.append(serializable_result)
        
        with open(filename, 'w') as f:
            json.dump(serializable_results, f, indent=2)
        
        print(f"\nResults saved to: {filename}")


if __name__ == "__main__":
    main()
