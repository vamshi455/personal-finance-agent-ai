"""
Personal Finance Agent - Fixed Version
A finance agent that works with current LangChain versions
"""

import pandas as pd
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass

# Updated LangChain imports for newer versions
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, AIMessage

import sqlite3
import re
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

@dataclass
class Transaction:
    date: str
    amount: float
    description: str
    category: str = ""
    merchant: str = ""
    
class TransactionAnalyzer:
    """Analyzes and categorizes transactions"""
    
    def __init__(self):
        self.categories = {
            'Food & Dining': ['restaurant', 'cafe', 'food', 'dining', 'uber eats', 'doordash', 'grubhub', 'mcdonalds', 'starbucks'],
            'Shopping': ['amazon', 'walmart', 'target', 'store', 'retail'],
            'Transportation': ['uber', 'lyft', 'gas', 'fuel', 'parking', 'metro', 'shell', 'chevron'],
            'Bills & Utilities': ['electric', 'water', 'internet', 'phone', 'rent', 'mortgage'],
            'Entertainment': ['netflix', 'spotify', 'movie', 'theater', 'games'],
            'Healthcare': ['pharmacy', 'doctor', 'hospital', 'medical'],
            'Groceries': ['grocery', 'whole foods', 'kroger', 'safeway', 'market'],
            'Income': ['salary', 'paycheck', 'deposit', 'transfer in', 'payroll']
        }
    
    def categorize_transaction(self, description: str) -> str:
        """Automatically categorize a transaction based on description"""
        description_lower = description.lower()
        
        for category, keywords in self.categories.items():
            if any(keyword in description_lower for keyword in keywords):
                return category
        
        return 'Other'
    
    def extract_merchant(self, description: str) -> str:
        """Extract merchant name from transaction description"""
        words = description.split()
        return words[0] if words else description

class FinanceDatabase:
    """Simple SQLite database for transactions"""
    
    def __init__(self, db_path: str = "data/finance.db"):
        self.db_path = db_path
        # Create data directory if it doesn't exist
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.init_db()
    
    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY,
                date TEXT,
                amount REAL,
                description TEXT,
                category TEXT,
                merchant TEXT
            )
        """)
        conn.commit()
        conn.close()
    
    def add_transaction(self, transaction: Transaction):
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            INSERT INTO transactions (date, amount, description, category, merchant)
            VALUES (?, ?, ?, ?, ?)
        """, (transaction.date, transaction.amount, transaction.description, 
              transaction.category, transaction.merchant))
        conn.commit()
        conn.close()
    
    def get_transactions(self, days: int = 30) -> pd.DataFrame:
        conn = sqlite3.connect(self.db_path)
        query = """
            SELECT * FROM transactions 
            WHERE date >= date('now', '-{} days')
            ORDER BY date DESC
        """.format(days)
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    
    def get_spending_by_category(self, days: int = 30) -> pd.DataFrame:
        conn = sqlite3.connect(self.db_path)
        query = """
            SELECT category, SUM(amount) as total_amount, COUNT(*) as transaction_count
            FROM transactions 
            WHERE date >= date('now', '-{} days') AND amount < 0
            GROUP BY category
            ORDER BY total_amount
        """.format(days)
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df

class PersonalFinanceAgent:
    """Simplified Personal Finance Agent using direct ChatOpenAI"""
    
    def __init__(self, openai_api_key: str):
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.1, 
            openai_api_key=openai_api_key
        )
        self.analyzer = TransactionAnalyzer()
        self.db = FinanceDatabase()
        print("🤖 Personal Finance Agent initialized successfully!")
    
    def upload_transactions(self, transactions_data: List[Dict]):
        """Upload and process new transactions"""
        processed_count = 0
        
        for trans_data in transactions_data:
            transaction = Transaction(
                date=trans_data['date'],
                amount=float(trans_data['amount']),
                description=trans_data['description']
            )
            
            # Auto-categorize and extract merchant
            transaction.category = self.analyzer.categorize_transaction(transaction.description)
            transaction.merchant = self.analyzer.extract_merchant(transaction.description)
            
            # Save to database
            self.db.add_transaction(transaction)
            processed_count += 1
        
        return f"✅ Processed {processed_count} transactions successfully!"
    
    def analyze_spending(self, days: int = 30) -> str:
        """Analyze spending patterns"""
        df = self.db.get_transactions(days)
        
        if df.empty:
            return "No transactions found for the specified period."
        
        # Calculate key metrics
        total_spent = df[df['amount'] < 0]['amount'].sum()
        total_income = df[df['amount'] > 0]['amount'].sum()
        avg_transaction = df[df['amount'] < 0]['amount'].mean()
        transaction_count = len(df[df['amount'] < 0])
        
        analysis = f"""
📊 Spending Analysis (Last {days} days):
💸 Total Spent: ${abs(total_spent):,.2f}
💰 Total Income: ${total_income:,.2f}
📈 Net Flow: ${total_income + total_spent:,.2f}
📋 Average Transaction: ${abs(avg_transaction):,.2f}
🧾 Number of Transactions: {transaction_count}
        """
        
        return analysis
    
    def get_category_breakdown(self, days: int = 30) -> str:
        """Get spending breakdown by category"""
        df = self.db.get_spending_by_category(days)
        
        if df.empty:
            return "No spending data found for the specified period."
        
        breakdown = f"🏷️ Spending by Category (Last {days} days):\n"
        for _, row in df.iterrows():
            breakdown += f"• {row['category']}: ${abs(row['total_amount']):,.2f} ({row['transaction_count']} transactions)\n"
        
        return breakdown
    
    def identify_unusual_transactions(self, days: int = 30) -> str:
        """Identify potentially unusual transactions"""
        df = self.db.get_transactions(days)
        
        if df.empty:
            return "No transactions to analyze."
        
        spending_df = df[df['amount'] < 0].copy()
        if spending_df.empty:
            return "No spending transactions found."
        
        mean_amount = spending_df['amount'].mean()
        std_amount = spending_df['amount'].std()
        threshold = mean_amount - (2 * std_amount)  # 2 standard deviations
        
        unusual = spending_df[spending_df['amount'] < threshold]
        
        if unusual.empty:
            return "✅ No unusual transactions detected."
        
        result = "🚨 Unusual Transactions Detected:\n"
        for _, row in unusual.iterrows():
            result += f"• {row['date']}: ${abs(row['amount']):,.2f} at {row['description']}\n"
        
        return result
    
    def budget_suggestions(self, days: int = 30) -> str:
        """Provide budget optimization suggestions using AI"""
        category_df = self.db.get_spending_by_category(days)
        
        if category_df.empty:
            return "No spending data available for budget suggestions."
        
        # Prepare spending data for AI analysis
        spending_summary = "Monthly Spending Breakdown:\n"
        total_spending = 0
        
        for _, row in category_df.iterrows():
            amount = abs(row['total_amount'])
            total_spending += amount
            spending_summary += f"• {row['category']}: ${amount:,.2f} ({row['transaction_count']} transactions)\n"
        
        spending_summary += f"\nTotal Monthly Spending: ${total_spending:,.2f}"
        
        # Use AI to generate suggestions
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful financial advisor. Analyze spending data and provide specific, actionable budget optimization suggestions."),
            ("human", f"""
Based on this spending data, provide 4-5 specific budget optimization suggestions:

{spending_summary}

Focus on:
1. Categories with highest spending potential for reduction
2. Specific dollar amounts to target for savings
3. Practical tips for reducing expenses
4. Timeline and realistic goals

Be specific with dollar amounts and actionable steps.
""")
        ])
        
        try:
            response = self.llm.invoke(prompt.format_messages())
            return response.content
        except Exception as e:
            return f"Error generating AI suggestions: {e}\n\nBasic suggestion: Review your top spending categories and consider reducing by 10-15% each."
    
    def ask_question(self, question: str) -> str:
        """Answer specific questions about finances using AI"""
        
        # Get recent financial data for context
        df = self.db.get_transactions(30)
        category_df = self.db.get_spending_by_category(30)
        
        if df.empty:
            return "Please upload some transactions first to get financial insights!"
        
        # Prepare financial context
        total_spent = abs(df[df['amount'] < 0]['amount'].sum())
        total_income = df[df['amount'] > 0]['amount'].sum()
        net_flow = total_income - total_spent
        
        context = f"""
Financial Summary (Last 30 days):
• Total Spending: ${total_spent:,.2f}
• Total Income: ${total_income:,.2f}
• Net Flow: ${net_flow:,.2f}
• Transaction Count: {len(df)}

Category Breakdown:
"""
        
        for _, row in category_df.head(5).iterrows():
            context += f"• {row['category']}: ${abs(row['total_amount']):,.2f}\n"
        
        # Use AI to answer the question
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a personal finance assistant. Answer the user's question based on their financial data. Be specific, helpful, and provide actionable advice."),
            ("human", f"""
Financial Context:
{context}

User Question: {question}

Please provide a helpful, specific answer based on the financial data provided.
""")
        ])
        
        try:
            response = self.llm.invoke(prompt.format_messages())
            return response.content
        except Exception as e:
            return f"Error processing question: {e}"

# Example usage
if __name__ == "__main__":
    # Load environment variables
    load_dotenv()
    
    # Get API key from environment
    api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        print("❌ Error: OPENAI_API_KEY not found in environment variables")
        print("💡 Please check your .env file contains: OPENAI_API_KEY=sk-proj-...")
        exit(1)
    
    if api_key in ["your-openai-api-key", "your-actual-key-here", "sk-proj-your-real-key-here"]:
        print("❌ Error: Please replace the placeholder API key with your actual OpenAI API key")
        print("💡 Get your API key from: https://platform.openai.com/api-keys")
        exit(1)
    
    print(f"✅ API key loaded: {api_key[:20]}...")
    
    try:
        # Initialize the agent
        agent = PersonalFinanceAgent(api_key)
        
        # Sample transaction data
        sample_transactions = [
            {"date": "2024-01-15", "amount": -45.67, "description": "STARBUCKS STORE #123"},
            {"date": "2024-01-15", "amount": -89.32, "description": "AMAZON.COM"},
            {"date": "2024-01-14", "amount": -12.50, "description": "UBER RIDE"},
            {"date": "2024-01-14", "amount": 2500.00, "description": "PAYROLL DEPOSIT"},
            {"date": "2024-01-13", "amount": -156.78, "description": "WHOLE FOODS MARKET"},
            {"date": "2024-01-13", "amount": -67.45, "description": "SHELL GAS STATION"},
            {"date": "2024-01-12", "amount": -890.00, "description": "LUXURY STORE PURCHASE"},
            {"date": "2024-01-12", "amount": -34.21, "description": "NETFLIX SUBSCRIPTION"},
            {"date": "2024-01-11", "amount": -123.45, "description": "ELECTRIC COMPANY"},
            {"date": "2024-01-10", "amount": -78.90, "description": "RESTAURANT DOWNTOWN"},
        ]
        
        print("🚀 Personal Finance Agent Starting...")
        print("=" * 50)
        
        # Upload transactions
        result = agent.upload_transactions(sample_transactions)
        print(result)
        print()
        
        # Test different analysis functions
        print("📊 SPENDING ANALYSIS:")
        print(agent.analyze_spending())
        print()
        
        print("🏷️ CATEGORY BREAKDOWN:")
        print(agent.get_category_breakdown())
        print()
        
        print("🚨 UNUSUAL TRANSACTIONS:")
        print(agent.identify_unusual_transactions())
        print()
        
        print("💡 AI-POWERED BUDGET SUGGESTIONS:")
        print(agent.budget_suggestions())
        print()
        
        # Ask questions
        print("💬 AI QUESTION & ANSWER SESSION:")
        questions = [
            "How much did I spend on food this month?",
            "What are my biggest spending categories?", 
            "Are there any unusual transactions I should be aware of?",
            "How can I optimize my budget to save more money?"
        ]
        
        for question in questions:
            print(f"\nQ: {question}")
            try:
                answer = agent.ask_question(question)
                print(f"A: {answer}")
            except Exception as e:
                print(f"A: Error processing question: {e}")
            print("-" * 50)
        
        print("\n🎉 Demo complete! Your AI finance agent is working perfectly!")
        
    except Exception as e:
        print(f"❌ Error initializing agent: {e}")
        print("💡 Make sure your OpenAI API key is valid and you have sufficient credits")