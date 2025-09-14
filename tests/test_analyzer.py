"""
Tests for Transaction Analyzer
Run with: python -m pytest tests/test_analyzer.py
"""

import pytest
import pandas as pd
import sys
import os

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from transaction_analyzer import TransactionAnalyzer

class TestTransactionAnalyzer:
    
    def setup_method(self):
        """Setup for each test"""
        self.analyzer = TransactionAnalyzer()
        
        # Sample test data
        self.sample_data = {
            'date': ['2024-01-15', '2024-01-14', '2024-01-13', '2024-01-12'],
            'amount': [-45.67, -89.32, 2500.00, -156.78],
            'description': ['STARBUCKS STORE #123', 'AMAZON.COM', 'PAYROLL DEPOSIT', 'WHOLE FOODS MARKET'],
            'category': ['Food & Dining', 'Shopping', 'Income', 'Groceries'],
            'merchant': ['Starbucks', 'Amazon', 'Company', 'Whole Foods']
        }
        self.df = pd.DataFrame(self.sample_data)
    
    def test_categorize_transaction(self):
        """Test transaction categorization"""
        # Test food category
        assert self.analyzer.categorize_transaction("STARBUCKS STORE #123") == "Food & Dining"
        assert self.analyzer.categorize_transaction("MCDONALDS #456") == "Food & Dining"
        
        # Test shopping category
        assert self.analyzer.categorize_transaction("AMAZON.COM PURCHASE") == "Shopping"
        assert self.analyzer.categorize_transaction("TARGET STORE") == "Shopping"
        
        # Test transportation
        assert self.analyzer.categorize_transaction("UBER RIDE") == "Transportation"
        assert self.analyzer.categorize_transaction("SHELL GAS STATION") == "Transportation"
        
        # Test income
        assert self.analyzer.categorize_transaction("PAYROLL DEPOSIT") == "Income"
        
        # Test unknown
        assert self.analyzer.categorize_transaction("RANDOM UNKNOWN MERCHANT") == "Other"
        assert self.analyzer.categorize_transaction("") == "Other"
    
    def test_extract_merchant(self):
        """Test merchant name extraction"""
        assert self.analyzer.extract_merchant("STARBUCKS STORE #123") == "Starbucks"
        assert self.analyzer.extract_merchant("AMAZON.COM") == "Amazon"
        assert self.analyzer.extract_merchant("WHOLE FOODS MARKET") == "Whole"
        assert self.analyzer.extract_merchant("UBER RIDE DOWNTOWN") == "Uber"
        assert self.analyzer.extract_merchant("") == "Unknown"
    
    def test_analyze_spending_patterns(self):
        """Test spending pattern analysis"""
        analysis = self.analyzer.analyze_spending_patterns(self.df)
        
        # Check basic metrics exist
        assert 'total_spending' in analysis
        assert 'total_income' in analysis
        assert 'net_flow' in analysis
        assert 'transaction_count' in analysis
        
        # Check values
        assert analysis['transaction_count'] == 4
        assert analysis['total_income'] == 2500.00
        assert analysis['total_spending'] == -291.77  # Sum of negative amounts
        assert analysis['net_flow'] == 2500.00 - 291.77
        
        # Check category analysis
        assert 'category_spending' in analysis
        assert 'top_category' in analysis
    
    def test_detect_anomalies_empty_data(self):
        """Test anomaly detection with empty data"""
        empty_df = pd.DataFrame()
        anomalies = self.analyzer.detect_anomalies(empty_df)
        assert anomalies == []
    
    def test_detect_anomalies_with_outlier(self):
        """Test anomaly detection with outlier data"""
        # Add a large outlier transaction
        outlier_data = self.sample_data.copy()
        outlier_data['date'].append('2024-01-11')
        outlier_data['amount'].append(-5000.00)  # Large outlier
        outlier_data['description'].append('EXPENSIVE PURCHASE')
        outlier_data['category'].append('Shopping')
        outlier_data['merchant'].append('Expensive Store')
        
        outlier_df = pd.DataFrame(outlier_data)
        anomalies = self.analyzer.detect_anomalies(outlier_df, sensitivity=1.5)
        
        # Should detect the outlier
        assert len(anomalies) > 0
        assert any(anomaly['type'] == 'statistical_outlier' for anomaly in anomalies)
    
    def test_generate_budget_recommendations(self):
        """Test budget recommendation generation"""
        analysis = self.analyzer.analyze_spending_patterns(self.df)
        recommendations = self.analyzer.generate_budget_recommendations(analysis)
        
        # Should return a list of recommendations
        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        
        # Each recommendation should be a string
        for rec in recommendations:
            assert isinstance(rec, str)
            assert len(rec) > 0
    
    def test_empty_dataframe_analysis(self):
        """Test analysis with empty dataframe"""
        empty_df = pd.DataFrame()
        analysis = self.analyzer.analyze_spending_patterns(empty_df)
        assert 'error' in analysis
    
    def test_spending_only_transactions(self):
        """Test analysis with only spending transactions (no income)"""
        spending_only = {
            'date': ['2024-01-15', '2024-01-14'],
            'amount': [-45.67, -89.32],
            'description': ['STARBUCKS', 'AMAZON'],
            'category': ['Food & Dining', 'Shopping'],
            'merchant': ['Starbucks', 'Amazon']
        }
        
        spending_df = pd.DataFrame(spending_only)
        analysis = self.analyzer.analyze_spending_patterns(spending_df)
        
        assert analysis['total_income'] == 0
        assert analysis['total_spending'] < 0
        assert analysis['net_flow'] < 0

if __name__ == "__main__":
    # Run tests manually
    test_analyzer = TestTransactionAnalyzer()
    test_analyzer.setup_method()
    
    print("Running transaction analyzer tests...")
    
    try:
        test_analyzer.test_categorize_transaction()
        print("✓ Category tests passed")
        
        test_analyzer.test_extract_merchant()
        print("✓ Merchant extraction tests passed")
        
        test_analyzer.test_analyze_spending_patterns()
        print("✓ Spending analysis tests passed")
        
        test_analyzer.test_detect_anomalies_empty_data()
        print("✓ Empty data anomaly tests passed")
        
        test_analyzer.test_generate_budget_recommendations()
        print("✓ Budget recommendation tests passed")
        
        print("\n🎉 All tests passed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()