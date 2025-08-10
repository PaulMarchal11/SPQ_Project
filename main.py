#!/usr/bin/env python3
"""
SPQ Strategy Main Entry Point

Run the complete SPQ strategy pipeline including backtesting and visualization.
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.algorithm import analyze_portfolio, PortfolioTracker
from src.visualize_results import main as visualize_main

def main():
    """Main entry point for SPQ strategy."""
    print("SPQ Strategy - Quantitative Trading Strategy")
    print("=" * 50)
    
    # Initialize portfolio with interactive capital
    print("\n1. Initializing portfolio...")
    try:
        default_capital = 100000
        while True:
            user_input = input(f"Enter initial capital (default {default_capital}): ").strip()
            if user_input == "":
                initial_capital = default_capital
                break
            try:
                initial_capital = float(user_input)
                if initial_capital <= 0:
                    print("Please enter a positive number.")
                    continue
                break
            except ValueError:
                print("Please enter a valid number.")
        portfolio = PortfolioTracker(initial_capital)
        print(f"✓ Portfolio initialized with ${initial_capital:,.2f}")
    except Exception as e:
        print(f"✗ Portfolio initialization failed: {e}")
        return
    
    # Run portfolio analysis
    print("\n2. Running portfolio analysis...")
    try:
        # Prompt for risk level
        valid_risks = {"low", "moderate", "high"}
        default_risk = "moderate"
        while True:
            rl = input(f"Choose risk level [low/moderate/high] (default: {default_risk}): ").strip().lower()
            if rl == "":
                risk_level = default_risk
                break
            if rl in valid_risks:
                risk_level = rl
                break
            print("Please enter one of: low, moderate, high.")
        
        buy_recs, sell_recs, hold_recs, current_prices = analyze_portfolio(portfolio, risk_level)
        print("✓ Portfolio analysis completed successfully")
    except Exception as e:
        print(f"✗ Portfolio analysis failed: {e}")
        return
    
    # Generate visualizations
    print("\n3. Generating visualizations...")
    try:
        visualize_main()
        print("✓ Visualizations generated successfully")
    except Exception as e:
        print(f"✗ Visualization generation failed: {e}")
        return
    
    print("\n✓ SPQ Strategy pipeline completed successfully!")
    print("\nResults saved in the 'results/' directory")
    print("Documentation available in the 'docs/' directory")

if __name__ == "__main__":
    main() 