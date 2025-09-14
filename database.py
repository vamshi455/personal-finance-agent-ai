"""
Database utilities for Personal Finance Agent
Simple SQLite database operations for storing and retrieving transactions
"""

import sqlite3  # Built into Python, no need to install
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional
import os

class FinanceDatabase:
    """Simple SQLite database for managing financial transactions"""
    
    def __init__(self, db_path: str = "data/finance.db"):
        self.db_path = db_path
        # Create data directory if it doesn't exist
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.init_db()
    
    def init_db(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        
        # Create transactions table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT NOT NULL,
                category TEXT,
                merchant TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create categories table for managing categories
        conn.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                keywords TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create insights table for storing analysis results
        conn.execute("""
            CREATE TABLE IF NOT EXISTS insights (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                analysis_date TEXT NOT NULL,
                total_spending REAL,
                total_income REAL,
                net_flow REAL,
                top_category TEXT,
                anomalies_count INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
        print(f"Database initialized at {self.db_path}")
    
    def add_transaction(self, date: str, amount: float, description: str, 
                       category: str = "", merchant: str = "") -> int:
        """Add a single transaction to the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute("""
            INSERT INTO transactions (date, amount, description, category, merchant)
            VALUES (?, ?, ?, ?, ?)
        """, (date, amount, description, category, merchant))
        
        transaction_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return transaction_id
    
    def add_transactions_bulk(self, transactions: List[Dict]) -> int:
        """Add multiple transactions at once"""
        conn = sqlite3.connect(self.db_path)
        
        transaction_data = [
            (t['date'], t['amount'], t['description'], 
             t.get('category', ''), t.get('merchant', ''))
            for t in transactions
        ]
        
        conn.executemany("""
            INSERT INTO transactions (date, amount, description, category, merchant)
            VALUES (?, ?, ?, ?, ?)
        """, transaction_data)
        
        rows_added = conn.total_changes
        conn.commit()
        conn.close()
        return rows_added
    
    def get_transactions(self, days: int = 30, limit: int = None) -> pd.DataFrame:
        """Get transactions from the last N days"""
        conn = sqlite3.connect(self.db_path)
        
        query = """
            SELECT id, date, amount, description, category, merchant, created_at
            FROM transactions 
            WHERE date >= date('now', '-{} days')
            ORDER BY date DESC
        """.format(days)
        
        if limit:
            query += f" LIMIT {limit}"
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    
    def get_all_transactions(self) -> pd.DataFrame:
        """Get all transactions"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("""
            SELECT * FROM transactions ORDER BY date DESC
        """, conn)
        conn.close()
        return df
    
    def get_spending_by_category(self, days: int = 30) -> pd.DataFrame:
        """Get spending breakdown by category"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("""
            SELECT 
                category, 
                SUM(amount) as total_amount, 
                COUNT(*) as transaction_count,
                AVG(amount) as avg_amount
            FROM transactions 
            WHERE date >= date('now', '-{} days') AND amount < 0
            GROUP BY category
            ORDER BY total_amount ASC
        """.format(days), conn)
        conn.close()
        return df
    
    def get_monthly_summary(self, year: int = None, month: int = None) -> Dict:
        """Get monthly spending summary"""
        conn = sqlite3.connect(self.db_path)
        
        if not year:
            year = datetime.now().year
        if not month:
            month = datetime.now().month
        
        # Get total spending and income for the month
        result = conn.execute("""
            SELECT 
                SUM(CASE WHEN amount < 0 THEN amount ELSE 0 END) as total_spending,
                SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END) as total_income,
                COUNT(*) as total_transactions
            FROM transactions 
            WHERE strftime('%Y', date) = ? AND strftime('%m', date) = ?
        """, (str(year), f"{month:02d}")).fetchone()
        
        conn.close()
        
        return {
            'year': year,
            'month': month,
            'total_spending': result[0] or 0,
            'total_income': result[1] or 0,
            'net_flow': (result[1] or 0) + (result[0] or 0),
            'total_transactions': result[2] or 0
        }
    
    def save_insights(self, analysis_results: Dict):
        """Save analysis insights to database"""
        conn = sqlite3.connect(self.db_path)
        
        conn.execute("""
            INSERT INTO insights 
            (analysis_date, total_spending, total_income, net_flow, 
             top_category, anomalies_count)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().strftime('%Y-%m-%d'),
            analysis_results.get('total_spending', 0),
            analysis_results.get('total_income', 0),
            analysis_results.get('net_flow', 0),
            analysis_results.get('top_category', ''),
            analysis_results.get('anomalies_count', 0)
        ))
        
        conn.commit()
        conn.close()
    
    def clear_all_data(self):
        """Clear all transaction data (use with caution!)"""
        conn = sqlite3.connect(self.db_path)
        conn.execute("DELETE FROM transactions")
        conn.execute("DELETE FROM insights")
        conn.commit()
        conn.close()
        print("All data cleared from database")
    
    def get_database_stats(self) -> Dict:
        """Get basic database statistics"""
        conn = sqlite3.connect(self.db_path)
        
        stats = {}
        
        # Count transactions
        result = conn.execute("SELECT COUNT(*) FROM transactions").fetchone()
        stats['total_transactions'] = result[0]
        
        # Date range
        result = conn.execute("""
            SELECT MIN(date), MAX(date) FROM transactions
        """).fetchone()
        stats['date_range'] = {
            'earliest': result[0],
            'latest': result[1]
        }
        
        # Categories count
        result = conn.execute("""
            SELECT COUNT(DISTINCT category) FROM transactions
        """).fetchone()
        stats['unique_categories'] = result[0]
        
        conn.close()
        return stats

# Test the database
if __name__ == "__main__":
    # Create test database
    db = FinanceDatabase("test_finance.db")
    
    # Add sample transaction
    transaction_id = db.add_transaction(
        date="2024-01-15",
        amount=-45.67,
        description="STARBUCKS STORE #123",
        category="Food & Dining",
        merchant="Starbucks"
    )
    
    print(f"Added transaction with ID: {transaction_id}")
    
    # Get transactions
    transactions_df = db.get_transactions(days=30)
    print(f"Retrieved {len(transactions_df)} transactions")
    print(transactions_df.head())
    
    # Get stats
    stats = db.get_database_stats()
    print(f"Database stats: {stats}")