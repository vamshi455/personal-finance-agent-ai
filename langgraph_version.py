"""
Personal Finance Agent - LangGraph Version
Advanced finance agent with complex workflow management
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, TypedDict, Literal
from dataclasses import dataclass
import json

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolExecutor
from langgraph.graph.state import StateType

# State definition for the graph
class FinanceState(TypedDict):
    messages: List[HumanMessage | AIMessage | SystemMessage]
    transactions: List[Dict]
    analysis_type: str
    insights: Dict
    recommendations: List[str]
    anomalies: List[Dict]
    next_action: str

@dataclass
class Transaction:
    date: str
    amount: float
    description: str
    category: str = ""
    merchant: str = ""

class AdvancedTransactionAnalyzer:
    """Advanced transaction analysis with ML-like features"""
    
    def __init__(self):
        self.categories = {
            'Food & Dining': ['restaurant', 'cafe', 'food', 'dining', 'uber eats', 'doordash', 'grubhub', 'mcdonalds', 'starbucks'],
            'Shopping': ['amazon', 'walmart', 'target', 'store', 'retail', 'shopping', 'mall'],
            'Transportation': ['uber', 'lyft', 'gas', 'fuel', 'parking', 'metro', 'taxi', 'car'],
            'Bills & Utilities': ['electric', 'water', 'internet', 'phone', 'rent', 'mortgage', 'utility'],
            'Entertainment': ['netflix', 'spotify', 'movie', 'theater', 'games', 'entertainment'],
            'Healthcare': ['pharmacy', 'doctor', 'hospital', 'medical', 'health'],
            'Income': ['salary', 'paycheck', 'deposit', 'transfer in', 'payroll'],
            'Groceries': ['grocery', 'supermarket', 'whole foods', 'kroger', 'safeway'],
            'Financial': ['bank', 'atm', 'fee', 'interest', 'investment']
        }
        
        # Merchant patterns for better extraction
        self.merchant_patterns = [
            r'(\w+)\s+STORE',
            r'(\w+\.COM)',
            r'(\w+\s*\w+)\s+#\d+',
        ]
    
    def categorize_transaction(self, description: str) -> str:
        """Advanced categorization with confidence scoring"""
        description_lower = description.lower()
        
        category_scores = {}
        for category, keywords in self.categories.items():
            score = sum(1 for keyword in keywords if keyword in description_lower)
            if score > 0:
                category_scores[category] = score
        
        if category_scores:
            return max(category_scores, key=category_scores.get)
        
        return 'Other'
    
    def detect_anomalies(self, transactions: List[Dict]) -> List[Dict]:
        """Detect anomalous transactions using multiple methods"""
        anomalies = []
        
        if not transactions:
            return anomalies
        
        # Convert to DataFrame for analysis
        df = pd.DataFrame(transactions)
        spending_df = df[df['amount'] < 0].copy()
        
        if spending_df.empty:
            return anomalies
        
        # Method 1: Statistical outliers
        mean_amount = spending_df['amount'].mean()
        std_amount = spending_df['amount'].std()
        threshold_low = mean_amount - (2.5 * std_amount)
        
        statistical_outliers = spending_df[spending_df['amount'] < threshold_low]
        
        for _, row in statistical_outliers.iterrows():
            anomalies.append({
                'transaction': row.to_dict(),
                'type': 'statistical_outlier',
                'reason': f'Amount ${abs(row["amount"]):,.2f} is unusually high',
                'severity': 'medium'
            })
        
        # Method 2: Unusual merchant patterns
        merchant_counts = spending_df.groupby('merchant').size()
        unusual_merchants = merchant_counts[merchant_counts == 1]  # One-time merchants
        
        for merchant in unusual_merchants.index:
            merchant_transactions = spending_df[spending_df['merchant'] == merchant]
            for _, row in merchant_transactions.iterrows():
                if abs(row['amount']) > 200:  # High amount + unusual merchant
                    anomalies.append({
                        'transaction': row.to_dict(),
                        'type': 'unusual_merchant',
                        'reason': f'Large transaction at unfamiliar merchant: {merchant}',
                        'severity': 'high'
                    })
        
        # Method 3: Time-based anomalies (weekend/late night high spending)
        df['datetime'] = pd.to_datetime(df['date'])
        df['hour'] = df['datetime'].dt.hour
        df['day_of_week'] = df['datetime'].dt.dayofweek
        
        late_night_spending = df[(df['hour'] > 23) | (df['hour'] < 6)]
        for _, row in late_night_spending.iterrows():
            if abs(row['amount']) > 100:
                anomalies.append({
                    'transaction': row.to_dict(),
                    'type': 'unusual_time',
                    'reason': f'Large transaction at {row["hour"]:02d}:xx hours',
                    'severity': 'low'
                })
        
        return anomalies

class PersonalFinanceLangGraphAgent:
    """Advanced Personal Finance Agent using LangGraph"""
    
    def __init__(self, openai_api_key: str):
        self.llm = ChatOpenAI(
            model="gpt-4", 
            temperature=0.1, 
            openai_api_key=openai_api_key
        )
        self.analyzer = AdvancedTransactionAnalyzer()
        self.graph = self.create_workflow()
    
    def create_workflow(self) -> StateGraph:
        """Create the LangGraph workflow"""
        
        workflow = StateGraph(FinanceState)
        
        # Define nodes
        workflow.add_node("process_transactions", self.process_transactions)
        workflow.add_node("analyze_patterns", self.analyze_patterns)
        workflow.add_node("detect_anomalies", self.detect_anomalies)
        workflow.add_node("generate_insights", self.generate_insights)
        workflow.add_node("create_recommendations", self.create_recommendations)
        workflow.add_node("format_response", self.format_response)
        
        # Define edges
        workflow.set_entry_point("process_transactions")
        
        workflow.add_edge("process_transactions", "analyze_patterns")
        workflow.add_edge("analyze_patterns", "detect_anomalies")
        workflow.add_edge("detect_anomalies", "generate_insights")
        workflow.add_edge("generate_insights", "create_recommendations")
        workflow.add_edge("create_recommendations", "format_response")
        workflow.add_edge("format_response", END)
        
        return workflow.compile()
    
    def process_transactions(self, state: FinanceState) -> FinanceState:
        """Process and categorize transactions"""
        processed_transactions = []
        
        for trans in state['transactions']:
            # Categorize and extract merchant
            category = self.analyzer.categorize_transaction(trans['description'])
            merchant = trans['description'].split()[0] if trans['description'] else "Unknown"
            
            processed_trans = {
                **trans,
                'category': category,
                'merchant': merchant
            }
            processed_transactions.append(processed_trans)
        
        return {
            **state,
            'transactions': processed_transactions,
            'next_action': 'analyze_patterns'
        }
    
    def analyze_patterns(self, state: FinanceState) -> FinanceState:
        """Analyze spending patterns and trends"""
        transactions = state['transactions']
        
        if not transactions:
            return {**state, 'insights': {}, 'next_action': 'detect_anomalies'}
        
        df = pd.DataFrame(transactions)
        
        # Calculate insights
        insights = {}
        
        # Spending by category
        spending_df = df[df['amount'] < 0]
        if not spending_df.empty:
            category_spending = spending_df.groupby('category')['amount'].sum().abs()
            insights['top_categories'] = category_spending.head().to_dict()
            insights['total_spending'] = spending_df['amount'].sum()
        
        # Income analysis
        income_df = df[df['amount'] > 0]
        if not income_df.empty:
            insights['total_income'] = income_df['amount'].sum()
            insights['net_flow'] = insights.get('total_income', 0) + insights.get('total_spending', 0)
        
        # Frequency analysis
        insights['transaction_count'] = len(df)
        insights['avg_transaction_size'] = df[df['amount'] < 0]['amount'].mean() if not spending_df.empty else 0
        
        # Weekly patterns
        df['date'] = pd.to_datetime(df['date'])
        df['day_of_week'] = df['date'].dt.day_name()
        daily_spending = df[df['amount'] < 0].groupby('day_of_week')['amount'].sum().abs()
        insights['daily_patterns'] = daily_spending.to_dict()
        
        return {
            **state,
            'insights': insights,
            'next_action': 'detect_anomalies'
        }
    
    def detect_anomalies(self, state: FinanceState) -> FinanceState:
        """Detect anomalous transactions"""
        anomalies = self.analyzer.detect_anomalies(state['transactions'])
        
        return {
            **state,
            'anomalies': anomalies,
            'next_action': 'generate_insights'
        }
    
    def generate_insights(self, state: FinanceState) -> FinanceState:
        """Generate AI-powered insights from the analysis"""
        
        insights_data = state['insights']
        anomalies = state['anomalies']
        
        # Create a summary for the LLM
        summary = f"""
        Financial Analysis Summary:
        - Total Spending: ${abs(insights_data.get('total_spending', 0)):,.2f}
        - Total Income: ${insights_data.get('total_income', 0):,.2f}
        - Net Flow: ${insights_data.get('net_flow', 0):,.2f}
        - Average Transaction: ${abs(insights_data.get('avg_transaction_size', 0)):,.2f}
        - Top Categories: {insights_data.get('top_categories', {})}
        - Anomalies Found: {len(anomalies)}
        """
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a personal finance expert. Analyze the provided financial data and generate 
            3-5 key insights about the user's spending patterns, financial health, and potential concerns."""),
            ("human", summary)
        ])
        
        response = self.llm.invoke(prompt.format_messages())
        ai_insights = response.content
        
        return {
            **state,
            'insights': {**insights_data, 'ai_analysis': ai_insights},
            'next_action': 'create_recommendations'
        }
    
    def create_recommendations(self, state: FinanceState) -> FinanceState:
        """Generate personalized recommendations"""
        
        insights = state['insights']
        anomalies = state['anomalies']
        
        recommendations_prompt = f"""
        Based on this financial analysis, provide 5 specific, actionable recommendations:
        
        Financial Data:
        - Net Flow: ${insights.get('net_flow', 0):,.2f}
        - Top Spending Categories: {insights.get('top_categories', {})}
        - Number of Anomalies: {len(anomalies)}
        
        Focus on:
        1. Budget optimization
        2. Spending behavior improvements
        3. Anomaly management
        4. Financial health improvements
        5. Specific dollar amounts where possible
        """
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a personal finance advisor. Provide specific, actionable recommendations."),
            ("human", recommendations_prompt)
        ])
        
        response = self.llm.invoke(prompt.format_messages())
        recommendations = response.content.split('\n')
        recommendations = [r.strip() for r in recommendations if r.strip()]
        
        return {
            **state,
            'recommendations': recommendations,
            'next_action': 'format_response'
        }
    
    def format_response(self, state: FinanceState) -> FinanceState:
        """Format the final response"""
        
        # This is the final step - prepare the response
        return {
            **state,
            'next_action': 'complete'
        }
    
    def analyze_finances(self, transactions: List[Dict], analysis_type: str = "comprehensive") -> Dict:
        """Main method to analyze finances"""
        
        initial_state = FinanceState(
            messages=[],
            transactions=transactions,
            analysis_type=analysis_type,
            insights={},
            recommendations=[],
            anomalies=[],
            next_action="start"
        )
        
        # Run the workflow
        result = self.graph.invoke(initial_state)
        
        return {
            'insights': result['insights'],
            'recommendations': result['recommendations'],
            'anomalies': result['anomalies'],
            'processed_transactions': result['transactions']
        }
    
    def ask_question(self, question: str, transactions: List[Dict]) -> str:
        """Answer specific questions about finances"""
        
        # Run analysis first
        analysis = self.analyze_finances(transactions)
        
        # Create context for the question
        context = f"""
        Financial Context:
        - Insights: {analysis['insights']}
        - Anomalies: {len(analysis['anomalies'])} found
        - Transaction Count: {len(transactions)}
        
        User Question: {question}
        """
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a personal finance assistant. Answer the user's question based on their 
            financial data. Be specific and provide actionable advice."""),
            ("human", context)
        ])
        
        response = self.llm.invoke(prompt.format_messages())
        return response.content

# Example usage
if __name__ == "__main__":
    # Initialize the agent
    agent = PersonalFinanceLangGraphAgent("your-openai-api-key")
    
    # Sample transaction data
    sample_transactions = [
        {"date": "2024-01-15", "amount": -45.67, "description": "STARBUCKS STORE #123"},
        {"date": "2024-01-15", "amount": -89.32, "description": "AMAZON.COM PURCHASE"},
        {"date": "2024-01-14", "amount": -12.50, "description": "UBER RIDE DOWNTOWN"},
        {"date": "2024-01-14", "amount": 2500.00, "description": "PAYROLL DEPOSIT COMPANY"},
        {"date": "2024-01-13", "amount": -156.78, "description": "WHOLE FOODS MARKET"},
        {"date": "2024-01-13", "amount": -890.00, "description": "LUXURY STORE PURCHASE"},  # Anomaly
        {"date": "2024-01-12", "amount": -67.45, "description": "SHELL GAS STATION"},
    ]
    
    # Analyze finances
    analysis = agent.analyze_finances(sample_transactions)
    
    print("=== Financial Analysis Results ===")
    print(f"AI Insights: {analysis['insights'].get('ai_analysis', 'N/A')}")
    print(f"\nRecommendations:")
    for i, rec in enumerate(analysis['recommendations'], 1):
        print(f"{i}. {rec}")
    
    print(f"\nAnomalies Detected: {len(analysis['anomalies'])}")
    for anomaly in analysis['anomalies']:
        print(f"- {anomaly['type']}: {anomaly['reason']}")
    
    # Ask specific questions
    questions = [
        "How much am I spending on food per month?",
        "What's my biggest financial concern?",
        "Should I be worried about any transactions?"
    ]
    
    for question in questions:
        print(f"\nQ: {question}")
        print(f"A: {agent.ask_question(question, sample_transactions)}")