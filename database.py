import sqlite3
import pandas as pd
from brain import Expense

DB_NAME = "expenses.db"

def init_db():
    """Creates the SQLite database and expenses table if they don't exist."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                expense_date TEXT NOT NULL
            )
        """)
        conn.commit()

def save_expense(expense: Expense):
    """Inserts a validated Pydantic Expense object into the database."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO expenses (item, amount, category, expense_date)
            VALUES (?, ?, ?, ?)
        """, (expense.item, expense.amount, expense.category, expense.expense_date))
        conn.commit()

def get_all_expenses() -> pd.DataFrame:
    """Fetches all expenses as a Pandas DataFrame for Streamlit."""
    with sqlite3.connect(DB_NAME) as conn:
        df = pd.read_sql_query(
            "SELECT id, expense_date, category, item, amount FROM expenses ORDER BY expense_date DESC, id DESC",
            conn
        )
    return df

# Quick Test Block
if __name__ == "__main__":
    init_db()
    
    # Create a dummy Expense object to test saving & reading
    test_expense = Expense(
        item="Filter coffee and masala dosa",
        amount=320.0,
        category="Food & Dining",
        expense_date="2026-12-04"
    )
    save_expense(test_expense)
    
    print("Saved! Current database contents:")
    print(get_all_expenses())