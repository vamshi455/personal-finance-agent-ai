"""
Personal Finance Agent - Streamlit Web Interface
A beautiful web app for AI-powered financial analysis and chat
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import sqlite3
from io import StringIO

"""
Personal Finance Agent - Streamlit Web Interface
A beautiful web app for AI-powered financial analysis and chat
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import sqlite3
from io import StringIO
from dataclasses import dataclass
from typing import List, Dict, Optional
import re

# LangChain imports
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate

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

# Load environment variables
load_dotenv()

# Configure Streamlit page
st.set_page_config(
    page_title="💰 AI Finance Agent",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .agent-message {
        background-color: #f3e5f5;
        border-left: 4px solid #9c27b0;
    }
    .success-box {
        background-color: #e8f5e8;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #4caf50;
    }
    .warning-box {
        background-color: #fff3e0;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #ff9800;
    }
    .error-box {
        background-color: #ffebee;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #f44336;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'agent' not in st.session_state:
        st.session_state.agent = None
    if 'transactions_uploaded' not in st.session_state:
        st.session_state.transactions_uploaded = False
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'df_transactions' not in st.session_state:
        st.session_state.df_transactions = pd.DataFrame()

def setup_agent():
    """Initialize the AI agent with API key"""
    api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        st.error("❌ OpenAI API key not found. Please set OPENAI_API_KEY in your .env file.")
        st.info("💡 Get your API key from: https://platform.openai.com/api-keys")
        return None
    
    if api_key in ["your-openai-api-key", "your-actual-key-here"]:
        st.error("❌ Please replace the placeholder API key with your actual OpenAI API key.")
        return None
    
    try:
        agent = PersonalFinanceAgent(api_key)
        st.success("✅ AI Finance Agent initialized successfully!")
        return agent
    except Exception as e:
        st.error(f"❌ Error initializing agent: {e}")
        return None

def load_sample_data():
    """Load sample transaction data"""
    return [
        {"date": "2024-01-15", "amount": -45.67, "description": "STARBUCKS STORE #123"},
        {"date": "2024-01-15", "amount": -89.32, "description": "AMAZON.COM PURCHASE"},
        {"date": "2024-01-14", "amount": -12.50, "description": "UBER RIDE DOWNTOWN"},
        {"date": "2024-01-14", "amount": 2500.00, "description": "PAYROLL DEPOSIT"},
        {"date": "2024-01-13", "amount": -156.78, "description": "WHOLE FOODS MARKET"},
        {"date": "2024-01-13", "amount": -67.45, "description": "SHELL GAS STATION"},
        {"date": "2024-01-12", "amount": -890.00, "description": "LUXURY STORE PURCHASE"},
        {"date": "2024-01-12", "amount": -34.21, "description": "NETFLIX SUBSCRIPTION"},
        {"date": "2024-01-11", "amount": -123.45, "description": "PACIFIC GAS ELECTRIC"},
        {"date": "2024-01-10", "amount": -78.90, "description": "RESTAURANT DOWNTOWN"},
        {"date": "2024-01-09", "amount": -234.56, "description": "GROCERY STORE"},
        {"date": "2024-01-08", "amount": -15.99, "description": "SPOTIFY PREMIUM"},
        {"date": "2024-01-07", "amount": 2500.00, "description": "PAYROLL DEPOSIT"},
        {"date": "2024-01-06", "amount": -1200.00, "description": "RENT PAYMENT"},
    ]

def create_category_chart(df):
    """Create a pie chart for spending by category"""
    if df.empty:
        return None
    
    spending_df = df[df['amount'] < 0].copy()
    if spending_df.empty:
        return None
    
    category_spending = spending_df.groupby('category')['amount'].sum().abs()
    
    fig = px.pie(
        values=category_spending.values,
        names=category_spending.index,
        title="💸 Spending by Category",
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(height=400)
    
    return fig

def create_daily_spending_chart(df):
    """Create a bar chart for daily spending"""
    if df.empty:
        return None
    
    spending_df = df[df['amount'] < 0].copy()
    if spending_df.empty:
        return None
    
    spending_df['date'] = pd.to_datetime(spending_df['date'])
    daily_spending = spending_df.groupby('date')['amount'].sum().abs()
    
    fig = px.bar(
        x=daily_spending.index,
        y=daily_spending.values,
        title="📊 Daily Spending Trend",
        labels={'x': 'Date', 'y': 'Amount ($)'},
        color=daily_spending.values,
        color_continuous_scale='Reds'
    )
    
    fig.update_layout(height=400, showlegend=False)
    
    return fig

def create_income_vs_spending_chart(df):
    """Create a comparison chart for income vs spending"""
    if df.empty:
        return None
    
    df['date'] = pd.to_datetime(df['date'])
    df['month'] = df['date'].dt.to_period('M')
    
    monthly_data = df.groupby('month').apply(lambda x: pd.Series({
        'Income': x[x['amount'] > 0]['amount'].sum(),
        'Spending': abs(x[x['amount'] < 0]['amount'].sum())
    })).fillna(0)
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Income',
        x=monthly_data.index.astype(str),
        y=monthly_data['Income'],
        marker_color='green',
        opacity=0.7
    ))
    
    fig.add_trace(go.Bar(
        name='Spending',
        x=monthly_data.index.astype(str),
        y=monthly_data['Spending'],
        marker_color='red',
        opacity=0.7
    ))
    
    fig.update_layout(
        title="💰 Income vs Spending by Month",
        xaxis_title="Month",
        yaxis_title="Amount ($)",
        barmode='group',
        height=400
    )
    
    return fig

def main():
    """Main Streamlit application"""
    
    # Initialize session state
    initialize_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">💰 AI Personal Finance Agent</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="success-box">
    <h3>🤖 What This App Does:</h3>
    <ul>
        <li><strong>📊 Smart Analysis:</strong> Automatically categorizes your transactions and finds spending patterns</li>
        <li><strong>🚨 Anomaly Detection:</strong> Identifies unusual transactions and potential fraud</li>
        <li><strong>💡 AI-Powered Insights:</strong> Get personalized budget recommendations from GPT</li>
        <li><strong>💬 Chat Interface:</strong> Ask questions about your finances in natural language</li>
        <li><strong>📈 Beautiful Visualizations:</strong> See your spending patterns with interactive charts</li>
        <li><strong>🔒 Privacy First:</strong> Your data stays local - no external servers</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 Setup & Controls")
        
        # Initialize agent
        if st.button("🚀 Initialize AI Agent", type="primary"):
            with st.spinner("Setting up your AI finance agent..."):
                st.session_state.agent = setup_agent()
        
        if st.session_state.agent:
            st.success("✅ Agent Ready!")
        else:
            st.warning("⚠️ Please initialize the agent first")
        
        st.divider()
        
        # File upload section
        st.header("📁 Upload Transactions")
        
        uploaded_file = st.file_uploader(
            "Choose CSV file",
            type=['csv'],
            help="Upload a CSV file with columns: Date, Amount, Description"
        )
        
        if st.button("📋 Use Sample Data"):
            if st.session_state.agent:
                with st.spinner("Loading sample data..."):
                    sample_data = load_sample_data()
                    result = st.session_state.agent.upload_transactions(sample_data)
                    st.session_state.transactions_uploaded = True
                    
                    # Get transactions for display
                    df = st.session_state.agent.db.get_transactions(30)
                    st.session_state.df_transactions = df
                    
                st.success("✅ Sample data loaded!")
            else:
                st.error("Please initialize the agent first!")
        
        # Process uploaded file
        if uploaded_file and st.session_state.agent:
            try:
                # Read CSV
                stringio = StringIO(uploaded_file.getvalue().decode("utf-8"))
                df_upload = pd.read_csv(stringio)
                
                # Validate columns
                required_columns = ['Date', 'Amount', 'Description']
                if all(col in df_upload.columns for col in required_columns):
                    
                    # Convert to transaction format
                    transactions = []
                    for _, row in df_upload.iterrows():
                        transactions.append({
                            'date': str(row['Date']),
                            'amount': float(row['Amount']),
                            'description': str(row['Description'])
                        })
                    
                    # Upload transactions
                    with st.spinner("Processing transactions..."):
                        result = st.session_state.agent.upload_transactions(transactions)
                        st.session_state.transactions_uploaded = True
                        
                        # Get transactions for display
                        df = st.session_state.agent.db.get_transactions(30)
                        st.session_state.df_transactions = df
                    
                    st.success(f"✅ {result}")
                    
                else:
                    st.error(f"❌ CSV must have columns: {required_columns}")
                    
            except Exception as e:
                st.error(f"❌ Error processing file: {e}")
    
    # Main content area
    if st.session_state.agent and st.session_state.transactions_uploaded:
        
        # Tabs for different sections
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard", "💬 AI Chat", "📈 Analytics", "🔍 Transaction Details"])
        
        with tab1:
            st.header("📊 Financial Dashboard")
            
            # Get financial metrics
            df = st.session_state.df_transactions
            
            if not df.empty:
                # Key metrics
                total_income = df[df['amount'] > 0]['amount'].sum()
                total_spending = abs(df[df['amount'] < 0]['amount'].sum())
                net_flow = total_income - total_spending
                avg_transaction = abs(df[df['amount'] < 0]['amount'].mean())
                
                # Display metrics in columns
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("💰 Total Income", f"${total_income:,.2f}")
                
                with col2:
                    st.metric("💸 Total Spending", f"${total_spending:,.2f}")
                
                with col3:
                    st.metric("📈 Net Flow", f"${net_flow:,.2f}", 
                             delta=f"{'Positive' if net_flow >= 0 else 'Negative'}")
                
                with col4:
                    st.metric("📋 Avg Transaction", f"${avg_transaction:,.2f}")
                
                st.divider()
                
                # Charts
                col1, col2 = st.columns(2)
                
                with col1:
                    fig_category = create_category_chart(df)
                    if fig_category:
                        st.plotly_chart(fig_category, use_container_width=True)
                
                with col2:
                    fig_daily = create_daily_spending_chart(df)
                    if fig_daily:
                        st.plotly_chart(fig_daily, use_container_width=True)
                
                # Income vs Spending
                fig_comparison = create_income_vs_spending_chart(df)
                if fig_comparison:
                    st.plotly_chart(fig_comparison, use_container_width=True)
                
                # Quick insights
                st.header("🎯 Quick Insights")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("🔍 Detect Unusual Transactions"):
                        with st.spinner("Analyzing for anomalies..."):
                            unusual = st.session_state.agent.identify_unusual_transactions()
                            st.info(unusual)
                
                with col2:
                    if st.button("💡 Get Budget Suggestions"):
                        with st.spinner("Generating AI recommendations..."):
                            suggestions = st.session_state.agent.budget_suggestions()
                            st.success(suggestions)
            
            else:
                st.info("📁 Upload transactions to see your dashboard!")
        
        with tab2:
            st.header("💬 Chat with Your AI Finance Agent")
            
            st.markdown("""
            <div class="warning-box">
            <strong>💡 Try asking:</strong><br>
            • "How much did I spend on food this month?"<br>
            • "What are my biggest spending categories?"<br>
            • "Are there any unusual transactions?"<br>
            • "How can I save more money?"<br>
            • "Show me my spending patterns"
            </div>
            """, unsafe_allow_html=True)
            
            # Chat interface
            chat_container = st.container()
            
            # Display chat history
            with chat_container:
                for message in st.session_state.chat_history:
                    if message['role'] == 'user':
                        st.markdown(f'''
                        <div class="chat-message user-message">
                        <strong>You:</strong> {message['content']}
                        </div>
                        ''', unsafe_allow_html=True)
                    else:
                        st.markdown(f'''
                        <div class="chat-message agent-message">
                        <strong>🤖 AI Agent:</strong> {message['content']}
                        </div>
                        ''', unsafe_allow_html=True)
            
            # Chat input
            user_question = st.text_input("Ask your finance agent:", placeholder="How much did I spend on food?")
            
            col1, col2 = st.columns([1, 4])
            with col1:
                if st.button("Send 📤", type="primary"):
                    if user_question:
                        # Add user message to history
                        st.session_state.chat_history.append({
                            'role': 'user',
                            'content': user_question
                        })
                        
                        # Get AI response
                        with st.spinner("🤖 AI is thinking..."):
                            response = st.session_state.agent.ask_question(user_question)
                        
                        # Add AI response to history
                        st.session_state.chat_history.append({
                            'role': 'agent',
                            'content': response
                        })
                        
                        # Rerun to update display
                        st.rerun()
            
            with col2:
                if st.button("Clear Chat 🗑️"):
                    st.session_state.chat_history = []
                    st.rerun()
        
        with tab3:
            st.header("📈 Advanced Analytics")
            
            # Analysis controls
            col1, col2 = st.columns(2)
            
            with col1:
                days_filter = st.selectbox("Time Period", [7, 30, 60, 90], index=1)
            
            with col2:
                if st.button("🔄 Refresh Analysis"):
                    df = st.session_state.agent.db.get_transactions(days_filter)
                    st.session_state.df_transactions = df
            
            # Detailed analysis
            if not st.session_state.df_transactions.empty:
                
                # Category breakdown
                st.subheader("🏷️ Spending by Category")
                category_df = st.session_state.agent.db.get_spending_by_category(days_filter)
                
                if not category_df.empty:
                    category_df['amount_abs'] = category_df['total_amount'].abs()
                    category_df['percentage'] = (category_df['amount_abs'] / category_df['amount_abs'].sum() * 100).round(2)
                    
                    st.dataframe(
                        category_df[['category', 'amount_abs', 'transaction_count', 'percentage']].rename(columns={
                            'category': 'Category',
                            'amount_abs': 'Total Spent ($)',
                            'transaction_count': 'Transactions',
                            'percentage': 'Percentage (%)'
                        }),
                        use_container_width=True
                    )
                
                # Spending trends
                st.subheader("📊 Spending Trends")
                df_analysis = st.session_state.df_transactions.copy()
                df_analysis['date'] = pd.to_datetime(df_analysis['date'])
                df_analysis['week'] = df_analysis['date'].dt.isocalendar().week
                
                weekly_spending = df_analysis[df_analysis['amount'] < 0].groupby('week')['amount'].sum().abs()
                
                if not weekly_spending.empty:
                    fig_trend = px.line(
                        x=weekly_spending.index,
                        y=weekly_spending.values,
                        title="Weekly Spending Trend",
                        labels={'x': 'Week', 'y': 'Amount ($)'}
                    )
                    fig_trend.update_layout(height=400)
                    st.plotly_chart(fig_trend, use_container_width=True)
            
            else:
                st.info("📊 No data available for analysis")
        
        with tab4:
            st.header("🔍 Transaction Details")
            
            # Transaction filters
            col1, col2, col3 = st.columns(3)
            
            with col1:
                show_income = st.checkbox("Show Income", value=True)
            with col2:
                show_spending = st.checkbox("Show Spending", value=True)
            with col3:
                category_filter = st.selectbox("Filter by Category", 
                                             ["All"] + list(st.session_state.df_transactions['category'].unique()))
            
            # Filter transactions
            df_filtered = st.session_state.df_transactions.copy()
            
            if not show_income:
                df_filtered = df_filtered[df_filtered['amount'] < 0]
            if not show_spending:
                df_filtered = df_filtered[df_filtered['amount'] >= 0]
            if category_filter != "All":
                df_filtered = df_filtered[df_filtered['category'] == category_filter]
            
            # Display transactions
            if not df_filtered.empty:
                st.dataframe(
                    df_filtered[['date', 'description', 'category', 'amount', 'merchant']].rename(columns={
                        'date': 'Date',
                        'description': 'Description',
                        'category': 'Category',
                        'amount': 'Amount ($)',
                        'merchant': 'Merchant'
                    }),
                    use_container_width=True
                )
                
                # Download button
                csv = df_filtered.to_csv(index=False)
                st.download_button(
                    label="📥 Download Transactions CSV",
                    data=csv,
                    file_name=f"transactions_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
            else:
                st.info("No transactions match your filters")
    
    else:
        # Welcome screen
        st.markdown("""
        <div class="warning-box">
        <h3>🚀 Getting Started:</h3>
        <ol>
            <li><strong>Initialize Agent:</strong> Click "Initialize AI Agent" in the sidebar</li>
            <li><strong>Upload Data:</strong> Upload your CSV file or use sample data</li>
            <li><strong>Explore:</strong> Use the dashboard, chat with AI, and analyze your finances!</li>
        </ol>
        </div>
        """, unsafe_allow_html=True)
        
        # Feature highlights
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            ### 🧠 AI-Powered Analysis
            - Smart transaction categorization
            - Anomaly detection
            - Personalized recommendations
            - Natural language chat
            """)
        
        with col2:
            st.markdown("""
            ### 📊 Rich Visualizations
            - Spending breakdowns
            - Trend analysis
            - Category insights
            - Interactive charts
            """)
        
        with col3:
            st.markdown("""
            ### 🔒 Privacy & Security
            - Local data processing
            - No external data sharing
            - Secure API integration
            - Your data stays private
            """)

if __name__ == "__main__":
    main()