from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "your_secret_key"
DB_NAME = "database.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed_pw = generate_password_hash(password)
        conn = get_db()
        conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed_pw))
        conn.commit()
        conn.close()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        conn.close()
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            return redirect(url_for('dashboard'))
        else:
            return "Invalid credentials"
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db()
    transactions = conn.execute("SELECT * FROM transactions WHERE user_id=?", (session['user_id'],)).fetchall()
    conn.close()
    total_income = sum(t['amount'] for t in transactions if t['type'] == 'income')
    total_expense = sum(t['amount'] for t in transactions if t['type'] == 'expense')
    balance = total_income - total_expense
    return render_template('dashboard.html', transactions=transactions,
                           income=total_income, expense=total_expense, balance=balance)

@app.route('/add', methods=['GET', 'POST'])
def add():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        date = request.form['date']
        category = request.form['category']
        description = request.form['description']
        amount = float(request.form['amount'])
        t_type = request.form['type']
        conn = get_db()
        conn.execute("INSERT INTO transactions (user_id, date, category, description, amount, type) VALUES (?, ?, ?, ?, ?, ?)",
                     (session['user_id'], date, category, description, amount, t_type))
        conn.commit()
        conn.close()
        return redirect(url_for('dashboard'))
    return render_template('add_transaction.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/chart-data')
def chart_data():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db()
    data = conn.execute("SELECT category, SUM(amount) as total FROM transactions WHERE user_id=? GROUP BY category",
                        (session['user_id'],)).fetchall()
    conn.close()
    categories = [row['category'] for row in data]
    totals = [row['total'] for row in data]
    return jsonify({'categories': categories, 'totals': totals})

if __name__ == "__main__":
    app.run(debug=True)
