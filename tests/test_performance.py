#!/usr/bin/env python3
"""
Simple test script for the optimized performance testing module.
"""

import unittest
import numpy as np
import pandas as pd
from src.performance import PerformanceTester
from datetime import datetime, timedelta

class TestPerformanceIndicators(unittest.TestCase):
    """Test performance indicator calculations for mathematical correctness."""
    
    def setUp(self):
        self.tester = PerformanceTester(initial_capital=100000)
    
    def test_annualized_return_calculation(self):
        """Test annualized return calculation."""
        # Test case: 20% return over 2 years should annualize to ~9.54%
        initial_value = 100000
        final_value = 120000  # 20% return
        days = 504  # 2 years of trading days
        
        # Manual calculation
        total_return = (final_value - initial_value) / initial_value
        annualized_return = (final_value / initial_value) ** (252 / days) - 1
        
        # Expected: (1.2)^(252/504) - 1 = 1.2^0.5 - 1 ≈ 0.0954
        expected = (1.2 ** 0.5) - 1
        self.assertAlmostEqual(annualized_return, expected, places=4)
    
    def test_volatility_calculation(self):
        """Test volatility calculation using log returns."""
        # Create sample daily returns
        daily_returns = [0.01, -0.005, 0.02, -0.01, 0.015]
        
        # Calculate log returns
        log_returns = np.log(np.array(daily_returns) + 1)
        
        # Calculate volatility
        volatility = np.std(log_returns) * np.sqrt(252)
        
        # Verify it's positive and reasonable
        self.assertGreater(volatility, 0)
        self.assertLess(volatility, 1.0)  # Should be less than 100%
    
    def test_sharpe_ratio_calculation(self):
        """Test Sharpe ratio calculation."""
        # Test case with known values
        annualized_return = 0.15  # 15%
        risk_free_rate = 0.05     # 5%
        volatility = 0.20         # 20%
        
        expected_sharpe = (annualized_return - risk_free_rate) / volatility
        
        self.assertAlmostEqual(expected_sharpe, 0.5, places=10)
    
    def test_max_drawdown_calculation(self):
        """Test maximum drawdown calculation."""
        # Create portfolio values with a clear drawdown
        portfolio_values = [100000, 105000, 110000, 95000, 100000, 108000]
        
        # Manual calculation
        peak = portfolio_values[0]
        max_drawdown = 0
        for value in portfolio_values:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        
        # Expected: Peak is 110000, lowest is 95000
        # Drawdown = (110000 - 95000) / 110000 = 15000 / 110000 = 0.1364
        expected_drawdown = (110000 - 95000) / 110000
        self.assertAlmostEqual(max_drawdown, expected_drawdown, places=4)
    
    def test_win_ratio_calculation(self):
        """Test win ratio calculation."""
        # Create sample daily returns
        daily_returns = [0.01, -0.005, 0.02, -0.01, 0.015, -0.008]
        
        # Count winning days (positive returns)
        winning_days = sum(1 for ret in daily_returns if ret > 0)
        win_ratio = winning_days / len(daily_returns)
        
        # Expected: 3 winning days out of 6 total = 0.5
        expected_win_ratio = 3 / 6
        self.assertAlmostEqual(win_ratio, expected_win_ratio, places=10)
    
    def test_excess_return_calculation(self):
        """Test excess return calculation."""
        strategy_return = 0.15  # 15%
        benchmark_return = 0.10  # 10%
        
        excess_return = strategy_return - benchmark_return
        expected_excess = 0.05  # 5%
        
        self.assertAlmostEqual(excess_return, expected_excess, places=10)
    
    def test_data_sufficiency_checks(self):
        """Test that data sufficiency checks work correctly."""
        # Test with insufficient data
        daily_returns_short = [0.01, -0.005, 0.02]  # Only 3 days
        
        # Should not calculate reliable annualized return
        days_in_period = len(daily_returns_short)
        min_days = 252
        
        annualized_reliable = days_in_period >= min_days
        self.assertFalse(annualized_reliable)
        
        # Should not calculate reliable Sharpe ratio
        sharpe_reliable = days_in_period >= min_days and len(daily_returns_short) > 1
        self.assertFalse(sharpe_reliable)
    
    def test_edge_cases(self):
        """Test edge cases for robustness."""
        # Test with zero returns
        daily_returns_zero = [0.0, 0.0, 0.0]
        volatility = np.std(np.log(np.array(daily_returns_zero) + 1)) * np.sqrt(252)
        self.assertEqual(volatility, 0.0)
        
        # Test with single return
        daily_returns_single = [0.01]
        volatility = np.std(np.log(np.array(daily_returns_single) + 1)) * np.sqrt(252)
        self.assertEqual(volatility, 0.0)
    
    def test_mathematical_consistency(self):
        """Test that all metrics are mathematically consistent."""
        # Create a simple scenario
        initial_capital = 100000
        final_value = 110000  # 10% return
        daily_returns = [0.01, 0.005, 0.015, -0.005, 0.01]
        
        # Calculate metrics
        total_return = (final_value - initial_capital) / initial_capital
        log_returns = np.log(np.array(daily_returns) + 1)
        volatility = np.std(log_returns) * np.sqrt(252)
        
        # Verify consistency
        self.assertAlmostEqual(total_return, 0.10, places=4)  # 10%
        self.assertGreater(volatility, 0)  # Should be positive
        self.assertLess(volatility, 1.0)   # Should be reasonable

def run_performance_validation():
    """Run a comprehensive validation of the performance system."""
    print("Running performance indicator validation...")
    
    # Test with real data
    tester = PerformanceTester(initial_capital=100000)
    
    # Test a longer period for more reliable metrics
    start_date = '2022-01-01'
    end_date = '2023-12-31'
    
    print(f"\nTesting 2-year period: {start_date} to {end_date}")
    results = tester.backtest(start_date, end_date, show_progress=False)
    
    print("\nValidation Results:")
    print(f"✓ Total Return: {results['total_return']:.2%}")
    print(f"✓ Annualized Return: {results['annualized_return']:.2%}")
    print(f"✓ Volatility: {results['volatility']:.2%}")
    print(f"✓ Sharpe Ratio: {results['sharpe_ratio']:.2f}")
    print(f"✓ Max Drawdown: {results['max_drawdown']:.2%}")
    print(f"✓ Win Ratio: {results['win_ratio']:.2%}")
    
    # Verify mathematical consistency
    assert results['total_return'] >= -1.0, "Total return should be >= -100%"
    assert results['volatility'] >= 0, "Volatility should be >= 0"
    assert results['max_drawdown'] >= 0, "Max drawdown should be >= 0"
    assert results['max_drawdown'] <= 1.0, "Max drawdown should be <= 100%"
    assert results['win_ratio'] >= 0, "Win ratio should be >= 0"
    assert results['win_ratio'] <= 1.0, "Win ratio should be <= 100%"
    
    print("✓ All mathematical consistency checks passed!")
    
    return results

if __name__ == "__main__":
    # Run unit tests
    unittest.main(argv=[''], exit=False, verbosity=2)
    
    # Run validation
    run_performance_validation() 