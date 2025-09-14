"""
Transaction Analyzer - Core analysis logic for Personal Finance Agent
Handles categorization, anomaly detection, and financial insights
"""

import pandas as pd
import re
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
import statistics

class TransactionAnalyzer:
    """Advanced transaction analysis with ML-like features"""
    
    def __init__(self):
        # Define category mapping with keywords
        self.categories = {
            'Food & Dining': [
                'restaurant', 'cafe', 'food', 'dining', 'uber eats', 'doordash', 
                'grubhub', 'mcdonalds', 'starbucks', 'subway', 'pizza', 'kfc',
                'burger', 'taco', 'chipotle', 'panera'
            ],
            'Groceries': [
                'grocery', 'supermarket', 'whole foods', 'kroger', 'safeway',
                'walmart', 'target', 'costco', 'trader joe', 'publix', 'market'
            ],
            'Shopping': [
                'amazon', 'ebay', 'store', 'retail', 'shopping', 'mall',
                'best buy', 'apple store', 'clothing', 'shoes'
            ],
            'Transportation': [
                'uber', 'lyft', 'gas', 'fuel', 'parking', 'metro', 'taxi',
                'car', 'auto', 'shell', 'chevron', 'exxon', 'bp', 'mobil'
            ],
            'Bills & Utilities': [
                'electric', 'water', 'internet', 'phone', 'rent', 'mortgage',
                'utility', 'cable', 'att', 'verizon', 'comcast', 'pge'
            ],
            'Entertainment': [
                'netflix', 'spotify', 'movie', 'theater', 'games', 'entertainment',
                'disney', 'hulu', 'amazon prime', 'youtube', 'cinema'
            ],
            'Healthcare': [
                'pharmacy', 'doctor', 'hospital', 'medical', 'health',
                'cvs', 'walgreens', 'clinic', 'dental'
            ],
            'Income': [
                'salary', 'paycheck', 'deposit', 'transfer in', 'payroll',
                'direct deposit', 'income', 'wage'
            ],
            'Financial': [
                'bank', 'atm', 'fee', 'interest', 'investment', 'credit card',
                'loan', 'mortgage payment'
            ],
            'Travel': [
                'hotel', 'airline', 'airport', 'booking', 'expedia',
                'airbnb', 'flight', 'vacation'
            ]
        }
        
        # Common merchant extraction patterns
        self.merchant_patterns = [
            r'(\w+)\s+STORE\s*#?\d*',  # "WALMART STORE #123"
            r'(\w+\.COM)',              # "AMAZON.COM"
            r'(\w+\s*\w+)\s+#\d+',     # "STARBUCKS CAFE #456"
            r'^(\w+)',                  # First word
        ]
    
    def categorize_transaction(self, description: str) -> str:
        """
        Categorize a transaction based on its description
        Returns the best matching category
        """
        if not description:
            return 'Other'
        
        description_lower = description.lower()
        
        # Score each category based on keyword matches
        category_scores = {}
        for category, keywords in self.categories.items():
            score = 0
            for keyword in keywords:
                if keyword in description_lower:
                    # Give higher score for exact matches
                    if keyword == description_lower:
                        score += 10
                    else:
                        score += 1
            
            if score > 0:
                category_scores[category] = score
        
        # Return category with highest score
        if category_scores:
            return max(category_scores, key=category_scores.get)
        
        return 'Other'
    
    def extract_merchant(self, description: str) -> str:
        """
        Extract merchant name from transaction description
        Uses regex patterns to identify merchant names
        """
        if not description:
            return "Unknown"
        
        # Try each pattern
        for pattern in self.merchant_patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                merchant = match.group(1).strip()
                # Clean up common suffixes
                merchant = re.sub(r'\s*(INC|LLC|CORP|CO)\.?$', '', merchant, flags=re.IGNORECASE)
                return merchant.title()
        
        # Fallback: return first word
        words = description.split()
        return words[0].title() if words else "Unknown"
    
    def analyze_spending_patterns(self, transactions: pd.DataFrame) -> Dict:
        """
        Analyze spending patterns and generate insights
        """
        if transactions.empty:
            return {'error': 'No transactions to analyze'}
        
        # Separate spending and income
        spending_df = transactions[transactions['amount'] < 0].copy()
        income_df = transactions[transactions['amount'] >= 0].copy()
        
        analysis = {}
        
        # Basic metrics
        analysis['total_spending'] = spending_df['amount'].sum() if not spending_df.empty else 0
        analysis['total_income'] = income_df['amount'].sum() if not income_df.empty else 0
        analysis['net_flow'] = analysis['total_income'] + analysis['total_spending']
        analysis['transaction_count'] = len(transactions)
        
        # Spending analysis
        if not spending_df.empty:
            analysis['avg_transaction'] = spending_df['amount'].mean()
            analysis['largest_expense'] = spending_df['amount'].min()  # Most negative
            analysis['spending_days'] = spending_df['date'].nunique()
            
            # Category breakdown
            category_spending = spending_df.groupby('category')['amount'].sum().sort_values()
            analysis['category_spending'] = category_spending.to_dict()
            analysis['top_category'] = category_spending.index[0] if len(category_spending) > 0 else 'None'
            
            # Merchant analysis
            merchant_spending = spending_df.groupby('merchant')['amount'].sum().sort_values().head(5)
            analysis['top_merchants'] = merchant_spending.to_dict()
        
        # Time-based patterns
        transactions['datetime'] = pd.to_datetime(transactions['date'])
        transactions['day_of_week'] = transactions['datetime'].dt.day_name()
        transactions['hour'] = transactions['datetime'].dt.hour
        
        # Daily spending patterns
        daily_spending = spending_df.groupby('day_of_week')['amount'].sum() if not spending_df.empty else pd.Series()
        analysis['daily_patterns'] = daily_spending.to_dict()
        
        # Weekly trends
        transactions['week'] = transactions['datetime'].dt.isocalendar().week
        weekly_spending = spending_df.groupby('week')['amount'].sum() if not spending_df.empty else pd.Series()
        analysis['weekly_trends'] = weekly_spending.to_dict()
        
        return analysis
    
    def detect_anomalies(self, transactions: pd.DataFrame, sensitivity: float = 2.0) -> List[Dict]:
        """
        Detect anomalous transactions using multiple methods
        sensitivity: Standard deviations threshold (lower = more sensitive)
        """
        anomalies = []
        
        if transactions.empty:
            return anomalies
        
        spending_df = transactions[transactions['amount'] < 0].copy()
        
        if spending_df.empty:
            return anomalies
        
        # Method 1: Statistical outliers (Z-score)
        amounts = spending_df['amount'].abs()
        mean_amount = amounts.mean()
        std_amount = amounts.std()
        
        if std_amount > 0:  # Avoid division by zero
            z_scores = (amounts - mean_amount) / std_amount
            outliers = spending_df[z_scores > sensitivity]
            
            for _, row in outliers.iterrows():
                anomalies.append({
                    'transaction': row.to_dict(),
                    'type': 'statistical_outlier',
                    'reason': f'Amount ${abs(row["amount"]):,.2f} is {z_scores[row.name]:.1f} standard deviations above average',
                    'severity': 'high' if z_scores[row.name] > 3 else 'medium',
                    'z_score': z_scores[row.name]
                })
        
        # Method 2: Category-based anomalies
        for category in spending_df['category'].unique():
            cat_transactions = spending_df[spending_df['category'] == category]
            
            if len(cat_transactions) > 3:  # Need enough data
                cat_mean = cat_transactions['amount'].mean()
                cat_std = cat_transactions['amount'].std()
                
                if cat_std > 0:
                    cat_outliers = cat_transactions[
                        (cat_transactions['amount'] - cat_mean).abs() > (sensitivity * cat_std)
                    ]
                    
                    for _, row in cat_outliers.iterrows():
                        anomalies.append({
                            'transaction': row.to_dict(),
                            'type': 'category_outlier',
                            'reason': f'Unusual {category} spending: ${abs(row["amount"]):,.2f} vs typical ${abs(cat_mean):,.2f}',
                            'severity': 'medium',
                            'category': category
                        })
        
        # Method 3: Time-based anomalies
        transactions['datetime'] = pd.to_datetime(transactions['date'])
        transactions['hour'] = transactions['datetime'].dt.hour
        
        # Late night high spending
        late_night = transactions[
            ((transactions['hour'] >= 23) | (transactions['hour'] <= 5)) & 
            (transactions['amount'] < -100)
        ]
        
        for _, row in late_night.iterrows():
            anomalies.append({
                'transaction': row.to_dict(),
                'type': 'unusual_time',
                'reason': f'Large late-night transaction: ${abs(row["amount"]):,.2f} at {row["hour"]:02d}:xx',
                'severity': 'low',
                'hour': row['hour']
            })
        
        # Method 4: Frequency-based anomalies
        merchant_counts = spending_df['merchant'].value_counts()
        one_time_merchants = merchant_counts[merchant_counts == 1].index
        
        large_one_time = spending_df[
            (spending_df['merchant'].isin(one_time_merchants)) & 
            (spending_df['amount'] < -200)
        ]
        
        for _, row in large_one_time.iterrows():
            anomalies.append({
                'transaction': row.to_dict(),
                'type': 'unusual_merchant',
                'reason': f'Large first-time purchase at {row["merchant"]}: ${abs(row["amount"]):,.2f}',
                'severity': 'high',
                'merchant': row['merchant']
            })
        
        # Remove duplicates (same transaction detected by multiple methods)
        seen_transactions = set()
        unique_anomalies = []
        
        for anomaly in anomalies:
            trans_id = (anomaly['transaction']['date'], 
                       anomaly['transaction']['amount'], 
                       anomaly['transaction']['description'])
            if trans_id not in seen_transactions:
                seen_transactions.add(trans_id)
                unique_anomalies.append(anomaly)
        
        # Sort by severity and amount
        severity_order = {'high': 3, 'medium': 2, 'low': 1}
        unique_anomalies.sort(
            key=lambda x: (severity_order.get(x['severity'], 0), 
                          abs(x['transaction']['amount'])), 
            reverse=True
        )
        
        return unique_anomalies
    
    def generate_budget_recommendations(self, analysis: Dict, target_savings_rate: float = 0.2) -> List[str]:
        """
        Generate personalized budget recommendations
        target_savings_rate: Desired savings rate (0.2 = 20%)
        """
        recommendations = []
        
        if 'error' in analysis:
            return ["Upload transaction data to get personalized recommendations."]
        
        net_flow = analysis.get('net_flow', 0)
        total_income = analysis.get('total_income', 0)
        total_spending = abs(analysis.get('total_spending', 0))
        
        # Calculate current savings rate
        if total_income > 0:
            current_savings_rate = net_flow / total_income
            target_savings = total_income * target_savings_rate
            
            if current_savings_rate < target_savings_rate:
                needed_reduction = target_savings - net_flow
                recommendations.append(
                    f"💰 Increase savings by ${needed_reduction:,.2f}/month to reach {target_savings_rate*100:.0f}% savings rate"
                )
        
        # Category-specific recommendations
        category_spending = analysis.get('category_spending', {})
        if category_spending:
            # Find top spending categories
            sorted_categories = sorted(category_spending.items(), key=lambda x: x[1])
            
            for category, amount in sorted_categories[:3]:  # Top 3 spending categories
                monthly_amount = abs(amount)
                potential_savings = monthly_amount * 0.15  # 15% reduction target
                
                if monthly_amount > 200:  # Only recommend for significant categories
                    recommendations.append(
                        f"🍽️ Reduce {category} spending by ${potential_savings:,.2f}/month (15% of current ${monthly_amount:,.2f})"
                    )
        
        # Transaction-based recommendations
        avg_transaction = analysis.get('avg_transaction', 0)
        if avg_transaction < -50:  # Significant average transaction
            recommendations.append(
                f"📱 Set up spending alerts for transactions over ${abs(avg_transaction * 1.5):,.0f} to avoid impulse purchases"
            )
        
        # Income vs spending balance
        if total_spending > total_income * 0.8:  # Spending > 80% of income
            recommendations.append(
                "⚠️ Your spending is high relative to income. Consider the 50/30/20 rule: 50% needs, 30% wants, 20% savings"
            )
        
        # Emergency fund recommendation
        monthly_expenses = total_spending
        emergency_fund_target = monthly_expenses * 6
        if net_flow > 0:
            months_to_emergency_fund = emergency_fund_target / net_flow
            recommendations.append(
                f"🚨 Build emergency fund: Save ${emergency_fund_target:,.2f} (6 months expenses) - achievable in {months_to_emergency_fund:.1f} months"
            )
        
        return recommendations[:5]  # Return top 5 recommendations

# Test the analyzer
if __name__ == "__main__":
    # Create sample data
    sample_data = {
        'date': ['2024-01-15', '2024-01-14', '2024-01-13', '2024-01-12'],
        'amount': [-45.67, -89.32, 2500.00, -156.78],
        'description': ['STARBUCKS STORE #123', 'AMAZON.COM', 'PAYROLL DEPOSIT', 'WHOLE FOODS MARKET'],
        'category': ['Food & Dining', 'Shopping', 'Income', 'Groceries'],
        'merchant': ['Starbucks', 'Amazon', 'Company', 'Whole Foods']
    }
    
    df = pd.DataFrame(sample_data)
    
    # Test analyzer
    analyzer = TransactionAnalyzer()
    
    # Test categorization
    test_description = "UBER RIDE DOWNTOWN"
    category = analyzer.categorize_transaction(test_description)
    merchant = analyzer.extract_merchant(test_description)
    print(f"Description: {test_description}")
    print(f"Category: {category}")
    print(f"Merchant: {merchant}")
    
    # Test analysis
    analysis = analyzer.analyze_spending_patterns(df)
    print(f"\nAnalysis: {analysis}")
    
    # Test anomaly detection
    anomalies = analyzer.detect_anomalies(df)
    print(f"\nAnomalies found: {len(anomalies)}")
    
    # Test recommendations
    recommendations = analyzer.generate_budget_recommendations(analysis)
    print(f"\nRecommendations: {recommendations}")