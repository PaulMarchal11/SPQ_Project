import json
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from datetime import datetime
import os
import seaborn as sns

# Set style for better-looking plots
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

def create_portfolio_recommendations_chart(buy_recs, sell_recs, hold_recs, market_condition):
    """Create a comprehensive chart showing portfolio recommendations."""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle(f'SPQ Strategy Portfolio Analysis - {market_condition.upper()} Market', 
                 fontsize=16, fontweight='bold')
    
    # Prepare data
    all_recs = buy_recs + sell_recs + hold_recs
    if not all_recs:
        print("No recommendations to visualize")
        return
    
    df = pd.DataFrame(all_recs)
    
    # Plot 1: Action Distribution
    ax1 = axes[0, 0]
    action_counts = df['action'].value_counts()
    colors = {'BUY': 'green', 'SELL': 'red', 'HOLD': 'blue'}
    
    bars = ax1.bar(action_counts.index, action_counts.values, 
                   color=[colors[action] for action in action_counts.index], alpha=0.7)
    ax1.set_title('Recommendation Distribution')
    ax1.set_ylabel('Number of Stocks')
    
    # Add value labels on bars
    for bar, value in zip(bars, action_counts.values):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                str(value), ha='center', va='bottom')
    
    # Plot 2: Score Distribution by Action
    ax2 = axes[0, 1]
    for action in ['BUY', 'SELL', 'HOLD']:
        action_data = df[df['action'] == action]['score']
        if len(action_data) > 0:
            ax2.hist(action_data, alpha=0.6, label=action, bins=10)
    
    ax2.set_title('Score Distribution by Action')
    ax2.set_xlabel('Score')
    ax2.set_ylabel('Frequency')
    ax2.legend()
    
    # Plot 3: RSI vs Score Scatter
    ax3 = axes[1, 0]
    for action in ['BUY', 'SELL', 'HOLD']:
        action_data = df[df['action'] == action]
        if len(action_data) > 0:
            ax3.scatter(action_data['rsi'], action_data['score'], 
                       label=action, alpha=0.7, s=50)
    
    ax3.set_title('RSI vs Score by Action')
    ax3.set_xlabel('RSI')
    ax3.set_ylabel('Score')
    ax3.legend()
    ax3.axvline(x=70, color='red', linestyle='--', alpha=0.5, label='Overbought')
    ax3.axvline(x=30, color='green', linestyle='--', alpha=0.5, label='Oversold')
    ax3.legend()
    
    # Plot 4: Position Size by Action
    ax4 = axes[1, 1]
    for action in ['BUY', 'SELL', 'HOLD']:
        action_data = df[df['action'] == action]['dollar_amount']
        if len(action_data) > 0:
            ax4.hist(action_data, alpha=0.6, label=action, bins=10)
    
    ax4.set_title('Position Size Distribution by Action')
    ax4.set_xlabel('Dollar Amount')
    ax4.set_ylabel('Frequency')
    ax4.legend()
    
    plt.tight_layout()
    
    # Save to results directory
    os.makedirs('results', exist_ok=True)
    filename = f'results/portfolio_recommendations_{market_condition.lower()}_{datetime.now().strftime("%Y%m%d_%H%M")}.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"Portfolio recommendations chart saved: {filename}")
    
    plt.show()

def create_market_condition_analysis(df, market_condition):
    """Create market condition analysis charts."""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle(f'Market Condition Analysis - {market_condition.upper()}', 
                 fontsize=16, fontweight='bold')
    
    # Plot 1: Price Trends
    ax1 = axes[0, 0]
    tickers = df['Ticker'].unique()[:10]  # Show first 10 tickers
    
    for ticker in tickers:
        ticker_data = df[df['Ticker'] == ticker]
        if len(ticker_data) > 0:
            ax1.plot(ticker_data['Date'], ticker_data['Close'], label=ticker, alpha=0.7)
    
    ax1.set_title('Price Trends (Last 10 Tickers)')
    ax1.set_xlabel('Date')
    ax1.set_ylabel('Close Price')
    ax1.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    ax1.tick_params(axis='x', rotation=45)
    
    # Plot 2: RSI Distribution
    ax2 = axes[0, 1]
    rsi_data = df['RSI_14'].dropna()
    ax2.hist(rsi_data, bins=20, alpha=0.7, color='skyblue', edgecolor='black')
    ax2.axvline(x=70, color='red', linestyle='--', alpha=0.7, label='Overbought (70)')
    ax2.axvline(x=30, color='green', linestyle='--', alpha=0.7, label='Oversold (30)')
    ax2.set_title('RSI Distribution')
    ax2.set_xlabel('RSI')
    ax2.set_ylabel('Frequency')
    ax2.legend()
    
    # Plot 3: Bollinger Bands Analysis
    ax3 = axes[1, 0]
    # Calculate percentage of stocks near Bollinger Bands
    bb_upper_touch = (df['Close'] >= df['BB_Upper'] * 0.98).sum()
    bb_lower_touch = (df['Close'] <= df['BB_Lower'] * 1.02).sum()
    bb_middle = len(df) - bb_upper_touch - bb_lower_touch
    
    bb_data = [bb_upper_touch, bb_middle, bb_lower_touch]
    bb_labels = ['Upper Band', 'Middle', 'Lower Band']
    bb_colors = ['red', 'gray', 'green']
    
    ax3.pie(bb_data, labels=bb_labels, colors=bb_colors, autopct='%1.1f%%', startangle=90)
    ax3.set_title('Bollinger Bands Position Distribution')
    
    # Plot 4: ATR (Volatility) Analysis
    ax4 = axes[1, 1]
    atr_data = df['ATR_14'].dropna()
    ax4.hist(atr_data, bins=20, alpha=0.7, color='orange', edgecolor='black')
    ax4.set_title('ATR (Volatility) Distribution')
    ax4.set_xlabel('ATR')
    ax4.set_ylabel('Frequency')
    
    plt.tight_layout()
    
    # Save to results directory
    filename = f'results/market_analysis_{market_condition.lower()}_{datetime.now().strftime("%Y%m%d_%H%M")}.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"Market analysis chart saved: {filename}")
    
    plt.show()

def create_portfolio_performance_chart(portfolio_tracker, current_prices):
    """Create portfolio performance visualization."""
    if not portfolio_tracker.holdings:
        print("No portfolio holdings to visualize")
        return
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Portfolio Performance Analysis', fontsize=16, fontweight='bold')
    
    holdings = portfolio_tracker.holdings
    tickers = list(holdings.keys())
    
    # Plot 1: Portfolio Allocation
    ax1 = axes[0, 0]
    values = []
    labels = []
    
    for ticker in tickers:
        shares = holdings[ticker]['shares']
        price = current_prices.get(ticker, 0)
        value = shares * price
        values.append(value)
        labels.append(f"{ticker}\n${value:,.0f}")
    
    ax1.pie(values, labels=labels, autopct='%1.1f%%', startangle=90)
    ax1.set_title('Portfolio Allocation by Value')
    
    # Plot 2: Position Sizes
    ax2 = axes[0, 1]
    shares = [holdings[ticker]['shares'] for ticker in tickers]
    ax2.bar(tickers, shares, alpha=0.7, color='lightblue')
    ax2.set_title('Position Sizes (Number of Shares)')
    ax2.set_xlabel('Ticker')
    ax2.set_ylabel('Shares')
    ax2.tick_params(axis='x', rotation=45)
    
    # Plot 3: Entry Prices vs Current Prices
    ax3 = axes[1, 0]
    entry_prices = [holdings[ticker]['avg_price'] for ticker in tickers]
    current_prices_list = [current_prices.get(ticker, 0) for ticker in tickers]
    
    x = np.arange(len(tickers))
    width = 0.35
    
    ax3.bar(x - width/2, entry_prices, width, label='Entry Price', alpha=0.7)
    ax3.bar(x + width/2, current_prices_list, width, label='Current Price', alpha=0.7)
    ax3.set_title('Entry vs Current Prices')
    ax3.set_xlabel('Ticker')
    ax3.set_ylabel('Price ($)')
    ax3.set_xticks(x)
    ax3.set_xticklabels(tickers)
    ax3.legend()
    
    # Plot 4: Holding Duration
    ax4 = axes[1, 1]
    durations = [holdings[ticker]['hold_days'] for ticker in tickers]
    ax4.bar(tickers, durations, alpha=0.7, color='lightgreen')
    ax4.set_title('Holding Duration (Days)')
    ax4.set_xlabel('Ticker')
    ax4.set_ylabel('Days Held')
    ax4.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    
    # Save to results directory
    filename = f'results/portfolio_performance_{datetime.now().strftime("%Y%m%d_%H%M")}.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"Portfolio performance chart saved: {filename}")
    
    plt.show()

def create_summary_report(buy_recs, sell_recs, hold_recs, portfolio_tracker, current_prices, market_condition):
    """Create a comprehensive summary report."""
    print("\n" + "="*60)
    print("SPQ STRATEGY - COMPREHENSIVE ANALYSIS REPORT")
    print("="*60)
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Market Condition: {market_condition.upper()}")
    print(f"Analysis Period: Last 200 trading days")
    
    print("\n" + "-"*40)
    print("RECOMMENDATION SUMMARY")
    print("-"*40)
    print(f"BUY Recommendations: {len(buy_recs)}")
    print(f"SELL Recommendations: {len(sell_recs)}")
    print(f"HOLD Recommendations: {len(hold_recs)}")
    print(f"Total Stocks Analyzed: {len(buy_recs) + len(sell_recs) + len(hold_recs)}")
    
    if buy_recs:
        print(f"\nTop BUY Recommendations:")
        buy_sorted = sorted(buy_recs, key=lambda x: x['score'], reverse=True)[:5]
        for i, rec in enumerate(buy_sorted, 1):
            print(f"  {i}. {rec['ticker']}: Score {rec['score']:.2f}, RSI {rec['rsi']:.1f}, "
                  f"Position ${rec['dollar_amount']:,.0f}")
    
    if sell_recs:
        print(f"\nTop SELL Recommendations:")
        sell_sorted = sorted(sell_recs, key=lambda x: x['score'])[:5]
        for i, rec in enumerate(sell_sorted, 1):
            print(f"  {i}. {rec['ticker']}: Score {rec['score']:.2f}, RSI {rec['rsi']:.1f}")
    
    print("\n" + "-"*40)
    print("PORTFOLIO STATUS")
    print("-"*40)
    if portfolio_tracker.holdings:
        portfolio_value = portfolio_tracker.get_portfolio_value(current_prices)
        total_return = ((portfolio_value - portfolio_tracker.initial_capital) / 
                       portfolio_tracker.initial_capital) * 100
        
        print(f"Initial Capital: ${portfolio_tracker.initial_capital:,.2f}")
        print(f"Current Portfolio Value: ${portfolio_value:,.2f}")
        print(f"Total Return: {total_return:+.2f}%")
        print(f"Cash Available: ${portfolio_tracker.cash:,.2f}")
        print(f"Number of Positions: {len(portfolio_tracker.holdings)}")
        
        # Show top performers
        if portfolio_tracker.holdings:
            print(f"\nTop Portfolio Positions:")
            position_performance = []
            for ticker, holding in portfolio_tracker.holdings.items():
                if ticker in current_prices:
                    current_price = current_prices[ticker]
                    entry_price = holding['avg_price']
                    pnl_pct = ((current_price - entry_price) / entry_price) * 100
                    position_performance.append((ticker, pnl_pct, holding['shares']))
            
            position_performance.sort(key=lambda x: x[1], reverse=True)
            for ticker, pnl_pct, shares in position_performance[:5]:
                print(f"  {ticker}: {pnl_pct:+.2f}% ({shares} shares)")
    else:
        print("No portfolio positions yet.")
    
    print("\n" + "-"*40)
    print("MARKET INSIGHTS")
    print("-"*40)
    print(f"Current market condition: {market_condition.upper()}")
    if market_condition == 'Bull Market':
        print("  → Favorable for growth stocks and moderate risk strategies")
    elif market_condition == 'Bear Market':
        print("  → Defensive positioning recommended, focus on value and dividends")
    elif market_condition == 'Volatile':
        print("  → High volatility suggests cautious position sizing")
    elif market_condition == 'Recovery':
        print("  → Recovery phase - good for gradual position building")
    else:
        print("  → Mixed signals - balanced approach recommended")
    
    print("\n" + "="*60)

def main():
    """Main function to demonstrate visualization capabilities."""
    print("SPQ Strategy Visualization System")
    print("="*40)
    print("This module provides visualization functions for portfolio analysis.")
    print("To use these functions, call them from your main analysis script.")
    print("\nAvailable functions:")
    print("- create_portfolio_recommendations_chart()")
    print("- create_market_condition_analysis()")
    print("- create_portfolio_performance_chart()")
    print("- create_summary_report()")
    print("\nExample usage:")
    print("from src.visualize_results import create_portfolio_recommendations_chart")
    print("create_portfolio_recommendations_chart(buy_recs, sell_recs, hold_recs, market_condition)")

if __name__ == "__main__":
    main() 