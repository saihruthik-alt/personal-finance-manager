import os
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, send_file
from datetime import datetime
import database
import auth
from utils.pdf_generator import generate_pdf_report

app = Flask(__name__)
app.secret_key = os.urandom(24) # Secure random key for session encryption

# Setup Database
database.init_db()

# Middleware / Helper to verify user login status
def is_logged_in():
    return "user" in session

@app.context_processor
def inject_now():
    return {'now': datetime.now()}

@app.route('/')
def index():
    if not is_logged_in():
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if is_logged_in():
        return redirect(url_for('dashboard'))
        
    error = None
    success = None
    
    if request.method == 'POST':
        action = request.form.get('action') # 'login' or 'register'
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if action == 'login':
            user, msg = auth.login_user(username, password)
            if user:
                session['user'] = user
                return redirect(url_for('dashboard'))
            else:
                error = msg
        elif action == 'register':
            success_status, msg = auth.register_user(username, password)
            if success_status:
                success = msg + " Please sign in."
            else:
                error = msg
                
    return render_template('login.html', error=error, success=success)

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if not is_logged_in():
        return redirect(url_for('login'))
        
    user_id = session['user']['id']
    now = datetime.now()
    month = now.strftime('%m')
    year = now.strftime('%Y')
    
    # Retrieve Summaries
    overall = database.get_overall_summary(user_id)
    monthly = database.get_monthly_summary(user_id, month, year)
    alerts = database.check_budget_alerts(user_id, month, year)
    recent_transactions = database.get_transactions(user_id)[:5]
    savings_goals = database.get_savings_goals(user_id)[:3]
    
    return render_template(
        'dashboard.html',
        overall=overall,
        monthly=monthly,
        alerts=alerts,
        recent_transactions=recent_transactions,
        savings_goals=savings_goals
    )

@app.route('/transactions', methods=['GET', 'POST'])
def transactions():
    if not is_logged_in():
        return redirect(url_for('login'))
        
    user_id = session['user']['id']
    error = None
    success = None
    
    if request.method == 'POST':
        trans_type = request.form.get('type')
        amount_raw = request.form.get('amount')
        category = request.form.get('category')
        date_raw = request.form.get('date')
        description = request.form.get('description')
        
        if not amount_raw or not category or not date_raw:
            error = "Please fill in all required fields."
        else:
            try:
                amount = float(amount_raw)
                if amount <= 0:
                    raise ValueError
                # Verify date format
                datetime.strptime(date_raw, "%Y-%m-%d")
                
                database.add_transaction(user_id, trans_type, amount, category, date_raw, description)
                success = "Transaction added successfully!"
            except ValueError:
                error = "Please enter a valid positive number for amount and correct date (YYYY-MM-DD)."
                
    txs = database.get_transactions(user_id)
    categories = ["Food", "Rent", "Salary", "Entertainment", "Utilities", "Transport", "Shopping", "Savings", "Medical", "Travel", "Education", "Insurance", "Gifts", "Investment", "Miscellaneous"]
    
    return render_template(
        'transactions.html', 
        transactions=txs, 
        categories=categories, 
        error=error, 
        success=success,
        today=datetime.now().strftime("%Y-%m-%d")
    )

@app.route('/transactions/delete/<int:tx_id>', methods=['POST'])
def delete_transaction(tx_id):
    if not is_logged_in():
        return redirect(url_for('login'))
    user_id = session['user']['id']
    database.delete_transaction(tx_id, user_id)
    return redirect(url_for('transactions'))

@app.route('/budgets', methods=['GET', 'POST'])
def budgets():
    if not is_logged_in():
        return redirect(url_for('login'))
        
    user_id = session['user']['id']
    error = None
    success = None
    
    if request.method == 'POST':
        category = request.form.get('category')
        amount_raw = request.form.get('amount')
        
        if not category or not amount_raw:
            error = "Please fill in all fields."
        else:
            try:
                amount = float(amount_raw)
                if amount <= 0:
                    raise ValueError
                database.set_budget(user_id, category, amount)
                success = "Budget set successfully!"
            except ValueError:
                error = "Please enter a valid positive amount limit."
                
    now = datetime.now()
    month = now.strftime('%m')
    year = now.strftime('%Y')
    pattern = f"{year}-{month}-%"
    
    # Process spent dictionary matching current month to calculate progress bars
    spent_dict = database.get_category_spending(user_id, pattern)
    user_budgets = database.get_budgets(user_id)
    
    # Inject current spent in budget list
    budget_items = []
    for b in user_budgets:
        cat = b['category']
        limit = b['amount']
        spent = spent_dict.get(cat, 0.0)
        percentage = min(100.0, (spent / limit * 100.0)) if limit > 0 else 0
        
        # Color coding
        if spent > limit:
            status = 'danger' # red
        elif spent >= 0.85 * limit:
            status = 'warning' # orange
        else:
            status = 'success' # green
            
        budget_items.append({
            'id': b['id'],
            'category': cat,
            'amount': limit,
            'spent': spent,
            'percentage': percentage,
            'status': status
        })
        
    categories = ["Food", "Rent", "Salary", "Entertainment", "Utilities", "Transport", "Shopping", "Savings", "Medical", "Travel", "Education", "Insurance", "Gifts", "Investment", "Miscellaneous"]
    return render_template('budgets.html', budgets=budget_items, categories=categories, error=error, success=success)

@app.route('/budgets/delete/<int:budget_id>', methods=['POST'])
def delete_budget(budget_id):
    if not is_logged_in():
        return redirect(url_for('login'))
    user_id = session['user']['id']
    database.delete_budget(budget_id, user_id)
    return redirect(url_for('budgets'))

@app.route('/savings', methods=['GET', 'POST'])
def savings():
    if not is_logged_in():
        return redirect(url_for('login'))
        
    user_id = session['user']['id']
    error = None
    success = None
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'create':
            name = request.form.get('name')
            target_raw = request.form.get('target_amount')
            date_raw = request.form.get('target_date')
            
            if not name or not target_raw or not date_raw:
                error = "Please fill in all fields."
            else:
                try:
                    target = float(target_raw)
                    if target <= 0:
                        raise ValueError
                    datetime.strptime(date_raw, "%Y-%m-%d")
                    database.add_savings_goal(user_id, name, target, date_raw)
                    success = "Savings goal created successfully!"
                except ValueError:
                    error = "Please enter a valid target amount and date format (YYYY-MM-DD)."
                    
        elif action == 'deposit':
            goal_id_raw = request.form.get('goal_id')
            amount_raw = request.form.get('amount')
            operation = request.form.get('operation') # 'add' or 'withdraw'
            
            if not goal_id_raw or not amount_raw:
                error = "Please enter an amount."
            else:
                try:
                    goal_id = int(goal_id_raw)
                    amount = float(amount_raw)
                    if amount <= 0:
                        raise ValueError
                    if operation == 'withdraw':
                        amount = -amount
                        
                    database.update_savings_progress(goal_id, user_id, amount)
                    success = "Savings balance updated!"
                except ValueError:
                    error = "Please enter a valid positive number for amount."
                    
    goals = database.get_savings_goals(user_id)
    goal_items = []
    for g in goals:
        target = g['target_amount']
        current = g['current_amount']
        percentage = min(100.0, (current / target * 100.0)) if target > 0 else 0
        goal_items.append({
            'id': g['id'],
            'name': g['name'],
            'target_amount': target,
            'current_amount': current,
            'target_date': g['target_date'],
            'percentage': percentage
        })
        
    one_year_later = datetime(datetime.now().year + 1, datetime.now().month, datetime.now().day)
    return render_template(
        'savings.html', 
        goals=goal_items, 
        error=error, 
        success=success,
        default_date=one_year_later.strftime("%Y-%m-%d")
    )

@app.route('/savings/delete/<int:goal_id>', methods=['POST'])
def delete_savings_goal(goal_id):
    if not is_logged_in():
        return redirect(url_for('login'))
    user_id = session['user']['id']
    database.delete_savings_goal(goal_id, user_id)
    return redirect(url_for('savings'))

@app.route('/reports')
def reports():
    if not is_logged_in():
        return redirect(url_for('login'))
        
    now = datetime.now()
    months = [f"{i:02d}" for i in range(1, 13)]
    years = [str(y) for y in range(now.year - 5, now.year + 5)]
    
    current_month = request.args.get('month', now.strftime('%m'))
    current_year = request.args.get('year', now.strftime('%Y'))
    
    return render_template(
        'reports.html',
        months=months,
        years=years,
        selected_month=current_month,
        selected_year=current_year
    )

@app.route('/api/reports-data')
def reports_data():
    if not is_logged_in():
        return jsonify({'error': 'Unauthorized'}), 401
        
    user_id = session['user']['id']
    month = request.args.get('month', datetime.now().strftime('%m'))
    year = request.args.get('year', datetime.now().strftime('%Y'))
    
    pattern = f"{year}-{month}-%"
    spent_dict = database.get_category_spending(user_id, pattern)
    summary = database.get_monthly_summary(user_id, month, year)
    
    return jsonify({
        'expense_categories': list(spent_dict.keys()),
        'expense_amounts': list(spent_dict.values()),
        'summary': summary
    })

@app.route('/export-pdf')
def export_pdf():
    if not is_logged_in():
        return redirect(url_for('login'))
        
    user = session['user']
    month = request.args.get('month', datetime.now().strftime('%m'))
    year = request.args.get('year', datetime.now().strftime('%Y'))
    
    # Temporary PDF file location
    pdf_filename = f"statement_{user['username']}_{year}_{month}.pdf"
    pdf_path = os.path.join(app.root_path, pdf_filename)
    
    # Gather Data
    summary = database.get_monthly_summary(user['id'], month, year)
    transactions = database.get_transactions(user['id'])
    budgets = database.get_budgets(user['id'])
    pattern = f"{year}-{month}-%"
    spent_dict = database.get_category_spending(user['id'], pattern)
    savings_goals = database.get_savings_goals(user['id'])
    
    # Generate PDF
    generate_pdf_report(pdf_path, user['username'], month, year, summary, transactions, budgets, spent_dict, savings_goals)
    
    # Serve to client and delete locally
    response = send_file(pdf_path, as_attachment=True, download_name=pdf_filename)
    
    @response.call_on_close
    def cleanup():
        try:
            os.remove(pdf_path)
        except OSError:
            pass
            
    return response

if __name__ == '__main__':
    app.run(debug=True, port=5000)
