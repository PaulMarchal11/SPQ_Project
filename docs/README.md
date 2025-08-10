# SPQ - Stock Portfolio Quantification

A comprehensive algorithmic trading system with enhanced portfolio management, market condition awareness, and performance testing capabilities.

## Project Structure

- `algorithm.py` - **Enhanced trading algorithm with portfolio management and market condition awareness**
- `stock_data.py` - Data retrieval and processing utilities
- `indicators.py` - Technical indicator calculations
- `performance.py` - Performance testing and backtesting framework
- `test_performance.py` - Simple test script for quick demonstrations
- `visualize_results.py` - Advanced visualization and analysis tools

## Enhanced Algorithm Features

The `algorithm.py` module has been significantly improved with:

### Portfolio Management
- **Real-time Portfolio Tracking**: Monitor cash, holdings, and position performance
- **Dynamic Position Sizing**: Adjust allocations based on market conditions and risk levels
- **Trade History**: Complete record of all buy/sell decisions with P&L tracking
- **Holding Duration Analysis**: Track how long positions are held for optimization

### Market Condition Awareness
- **Dynamic Market Detection**: Automatically identifies bull markets, bear markets, recoveries, volatility, and stable conditions
- **Adaptive Thresholds**: Adjusts RSI and scoring thresholds based on current market environment
- **Condition-Based Allocation**: Optimizes position sizes and risk levels for different market conditions
- **Performance Optimization**: Leverages analysis findings to excel in bear markets and recovery periods

### Enhanced Technical Analysis
- **Comprehensive Indicators**: 20+ technical indicators including moving averages, RSI, MACD, Bollinger Bands
- **Market-Wide Analysis**: S&P 500 monitoring for broader market context
- **Volume Confirmation**: Volume analysis for trade validation
- **Trend Strength Measurement**: ADX and momentum indicators for trend confirmation

## Performance Testing Module

The `performance.py` module provides a comprehensive backtesting framework to evaluate the algorithm's performance using historical data.

### Key Features

- **Historical Backtesting**: Test the algorithm using real market data from previous years
- **Multiple Risk Levels**: Compare performance across low, moderate, and high risk settings
- **Comprehensive Metrics**: Calculate returns, volatility, Sharpe ratio, drawdown, alpha, beta, and more
- **Benchmark Comparison**: Compare against S&P 500 performance
- **Visualization**: Generate detailed performance charts and heatmaps
- **Trade Tracking**: Record and analyze all trading decisions

### Performance Metrics Calculated

- **Total Return**: Overall percentage gain/loss
- **Annualized Return**: Yearly return rate
- **Volatility**: Standard deviation of returns (annualized)
- **Sharpe Ratio**: Risk-adjusted return measure
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Win Ratio**: Percentage of profitable trading days
- **Excess Return**: Performance vs S&P 500 benchmark
- **S&P 500 Return**: Benchmark performance for comparison

### Usage Examples

#### Basic Backtest
```python
from performance import PerformanceTester

# Initialize with $100,000 starting capital
tester = PerformanceTester(initial_capital=100000)

# Run backtest for 2023
results = tester.backtest('2023-01-01', '2023-12-31', risk_level='moderate')

# Print performance summary
tester.print_performance_summary(results)

# Generate performance plots
tester.plot_performance(results)
```

#### Compare Risk Levels
```python
# Test all risk levels
all_results = tester.run_comprehensive_test(
    '2023-01-01', 
    '2023-12-31', 
    risk_levels=['low', 'moderate', 'high']
)
```

#### Quick Test
```python
# Run the included test script
python test_performance.py
```

### Risk Levels

- **Low Risk**: 3% allocation per position, conservative thresholds
- **Moderate Risk**: 5% allocation per position, balanced thresholds  
- **High Risk**: 8% allocation per position, aggressive thresholds

### Rebalancing Options

- **Daily**: Rebalance portfolio every trading day
- **Weekly**: Rebalance once per week
- **Monthly**: Rebalance once per month

### Stock Universe

The algorithm trades 20 stocks from the S&P 500 across 4 sectors:

**Technology**: AAPL, MSFT, GOOG, AMZN, NVDA
**Energy**: XOM, CVX, COP, SLB, EOG  
**Healthcare**: AMGN, GILD, REGN, BIIB, VRTX
**Defense**: LMT, RTX, NOC, GD, TXT

### Technical Indicators Used

- **Moving Averages**: SMA (20, 50, 200), EMA (12, 26)
- **Momentum**: RSI (14), MACD (12, 26, 9), MACD Histogram
- **Volatility**: Bollinger Bands (20-day, 2 std), ATR (14), Volatility (20-day)
- **Volume**: Volume SMA (20), Volume Ratio
- **Trend Strength**: ADX (14), Price Momentum

## Recent Improvements & Bug Fixes

### Version 2.0 Updates
- **Fixed Index Errors**: Resolved duplicate index issues in technical indicator calculations
- **Enhanced Error Handling**: Improved robustness with proper NaN and infinite value handling
- **Deprecation Warnings**: Fixed all pandas and yfinance deprecation warnings
- **Market Condition Detection**: Added robust S&P 500 analysis for market environment identification
- **Portfolio Optimization**: Enhanced position sizing based on market conditions and signal strength

### Technical Improvements
- **Simplified ATR Calculation**: Replaced complex ATR with rolling standard deviation for stability
- **Enhanced ADX Calculation**: Improved trend strength measurement with momentum-based approach
- **Robust Data Handling**: Better handling of missing or incomplete market data
- **Performance Optimization**: Streamlined calculations for faster execution

## Installation Requirements

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install pandas numpy yfinance matplotlib seaborn
```

## Running the Algorithm

### Interactive Mode
```bash
python algorithm.py
```
- Enter your investment capital
- Choose risk level (low, moderate, high)
- Get real-time portfolio recommendations

### Test Mode
```bash
python test_performance.py
```

### Full Performance Analysis
```bash
python performance.py
```

## Output

The enhanced algorithm provides:

1. **Real-time Analysis**: Live market condition detection and stock scoring
2. **Portfolio Recommendations**: Buy, sell, or hold decisions with confidence levels
3. **Position Sizing**: Optimal allocation amounts based on risk and market conditions
4. **Market Insights**: Context-aware recommendations for current market environment
5. **Performance Tracking**: Complete trade history and portfolio metrics

## Market Condition Strategy

The algorithm automatically adapts to different market environments:

- **Bull Markets**: Conservative approach with reduced allocations (tends to underperform)
- **Bear Markets**: Aggressive positioning (excels in downturns)
- **Recovery Periods**: Optimal performance with increased allocations
- **Volatile Markets**: Conservative approach with reduced position sizes
- **Stable Conditions**: Standard allocations with balanced risk

## Important Notes

- **Data Requirements**: Requires internet connection for Yahoo Finance data
- **Time Periods**: Longer periods (1+ years) provide more reliable results
- **Market Conditions**: Performance varies based on market environment
- **Transaction Costs**: Current model doesn't include trading fees (can be added)
- **Tax Implications**: Backtesting doesn't account for tax consequences
- **Real-time Data**: Algorithm uses most recent market data for current recommendations

## Customization

You can easily modify:
- Stock universe by changing the `tickers` list in `algorithm.py`
- Risk parameters and allocation percentages
- Technical indicator settings and thresholds
- Market condition detection logic
- Performance metrics calculated

## Disclaimer

This is for educational and research purposes. Past performance doesn't guarantee future results. Always do your own research before making investment decisions. The algorithm is designed to adapt to market conditions but may not perform optimally in all market environments. 