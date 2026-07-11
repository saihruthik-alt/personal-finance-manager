import sqlite3
import os

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "finance.db")

def db_connect():
    """Returns a connection to the SQLite database with row factory enabled."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database schema if it doesn't already exist."""
    conn = db_connect()
    cursor = conn.cursor()
    
    # Create Users Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Create Transactions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        type TEXT NOT NULL CHECK(type IN ('Income', 'Expense')),
        amount REAL NOT NULL,
        category TEXT NOT NULL,
        date TEXT NOT NULL, -- Format: YYYY-MM-DD
        description TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)
    
    # Create Budgets Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS budgets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        category TEXT NOT NULL,
        amount REAL NOT NULL,
        UNIQUE(user_id, category),
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)
    
    # Create Savings Goals Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS savings_goals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        target_amount REAL NOT NULL,
        current_amount REAL DEFAULT 0.0,
        target_date TEXT NOT NULL, -- Format: YYYY-MM-DD
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)
    
    conn.commit()
    conn.close()

# User Helpers
def add_user(username, password_hash):
    """Registers a new user in the database."""
    conn = db_connect()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def get_user(username):
    """Retrieves user row from database by username."""
    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    return row

# Transaction Helpers
def add_transaction(user_id, trans_type, amount, category, date, description):
    """Inserts a new transaction record."""
    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO transactions (user_id, type, amount, category, date, description) VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, trans_type, amount, category, date, description)
    )
    conn.commit()
    conn.close()

def get_transactions(user_id):
    """Retrieves all transactions for a user, sorted by date descending."""
    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM transactions WHERE user_id = ? ORDER BY date DESC, id DESC",
        (user_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def delete_transaction(transaction_id, user_id):
    """Deletes a transaction record ensuring it belongs to the user."""
    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM transactions WHERE id = ? AND user_id = ?",
        (transaction_id, user_id)
    )
    conn.commit()
    conn.close()

def get_monthly_summary(user_id, month, year):
    """
    Returns sum of income, expenses, and net savings for a user in a specific month and year.
    Month format: 'MM' (e.g. '07'), Year format: 'YYYY' (e.g. '2026')
    """
    conn = db_connect()
    cursor = conn.cursor()
    
    # We filter using strftime or string pattern. Since date is YYYY-MM-DD:
    pattern = f"{year}-{month}-%"
    
    cursor.execute(
        "SELECT SUM(amount) FROM transactions WHERE user_id = ? AND type = 'Income' AND date LIKE ?",
        (user_id, pattern)
    )
    total_income = cursor.fetchone()[0] or 0.0
    
    cursor.execute(
        "SELECT SUM(amount) FROM transactions WHERE user_id = ? AND type = 'Expense' AND date LIKE ?",
        (user_id, pattern)
    )
    total_expense = cursor.fetchone()[0] or 0.0
    
    conn.close()
    return {
        "income": total_income,
        "expense": total_expense,
        "net": total_income - total_expense
    }

def get_overall_summary(user_id):
    """Calculates life-time total income, total expenses, and balance."""
    conn = db_connect()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT SUM(amount) FROM transactions WHERE user_id = ? AND type = 'Income'",
        (user_id,)
    )
    total_income = cursor.fetchone()[0] or 0.0
    
    cursor.execute(
        "SELECT SUM(amount) FROM transactions WHERE user_id = ? AND type = 'Expense'",
        (user_id,)
    )
    total_expense = cursor.fetchone()[0] or 0.0
    
    conn.close()
    return {
        "income": total_income,
        "expense": total_expense,
        "balance": total_income - total_expense
    }

# Budget Helpers
def set_budget(user_id, category, amount):
    """Sets or updates a monthly category budget limit."""
    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO budgets (user_id, category, amount) VALUES (?, ?, ?)
        ON CONFLICT(user_id, category) DO UPDATE SET amount = excluded.amount
        """,
        (user_id, category, amount)
    )
    conn.commit()
    conn.close()

def get_budgets(user_id):
    """Retrieves all budgets set by a user."""
    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM budgets WHERE user_id = ? ORDER BY category ASC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def delete_budget(budget_id, user_id):
    """Deletes a category budget."""
    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM budgets WHERE id = ? AND user_id = ?", (budget_id, user_id))
    conn.commit()
    conn.close()

def get_category_spending(user_id, year_month_pattern):
    """
    Returns actual spending grouped by category for a specific month (e.g. '2026-07-%').
    """
    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT category, SUM(amount) as total_spent 
        FROM transactions 
        WHERE user_id = ? AND type = 'Expense' AND date LIKE ? 
        GROUP BY category
        """,
        (user_id, year_month_pattern)
    )
    rows = cursor.fetchall()
    conn.close()
    return {r["category"]: r["total_spent"] for r in rows}

def check_budget_alerts(user_id, month, year):
    """
    Checks if current month spending has exceeded or is close to (>85%) category budgets.
    Returns a list of alerts: [{'category', 'budget', 'spent', 'status' (exceeded/warning)}]
    """
    pattern = f"{year}-{month}-%"
    spent_dict = get_category_spending(user_id, pattern)
    budgets_list = get_budgets(user_id)
    
    alerts = []
    for b in budgets_list:
        cat = b["category"]
        limit = b["amount"]
        spent = spent_dict.get(cat, 0.0)
        
        if spent > limit:
            alerts.append({
                "category": cat,
                "budget": limit,
                "spent": spent,
                "status": "Exceeded",
                "message": f"Budget Exceeded! You spent ${spent:.2f} of your ${limit:.2f} limit in {cat}."
            })
        elif spent >= 0.85 * limit:
            alerts.append({
                "category": cat,
                "budget": limit,
                "spent": spent,
                "status": "Warning",
                "message": f"Budget Warning! You spent ${spent:.2f} of your ${limit:.2f} limit in {cat} (85%+)."
            })
            
    return alerts

# Savings Goal Helpers
def add_savings_goal(user_id, name, target_amount, target_date):
    """Creates a new savings goal."""
    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO savings_goals (user_id, name, target_amount, target_date, current_amount) VALUES (?, ?, ?, ?, 0.0)",
        (user_id, name, target_amount, target_date)
    )
    conn.commit()
    conn.close()

def get_savings_goals(user_id):
    """Retrieves all savings goals for a user."""
    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM savings_goals WHERE user_id = ? ORDER BY target_date ASC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def update_savings_progress(goal_id, user_id, amount_to_add):
    """Adds (or subtracts) from a savings goal's current progress."""
    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE savings_goals SET current_amount = current_amount + ? WHERE id = ? AND user_id = ?",
        (amount_to_add, goal_id, user_id)
    )
    conn.commit()
    conn.close()

def delete_savings_goal(goal_id, user_id):
    """Deletes a savings goal."""
    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM savings_goals WHERE id = ? AND user_id = ?", (goal_id, user_id))
    conn.commit()
    conn.close()

# Schema Init
init_db()
