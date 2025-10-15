import sqlite3

conn = sqlite3.connect('database.db')

conn.execute('''
CREATE TABLE IF NOT EXISTS users(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT UNIQUE NOT NULL,
  password TEXT NOT NULL
)
''')

conn.execute('''
CREATE TABLE IF NOT EXISTS transactions(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER,
  date TEXT,
  category TEXT,
  description TEXT,
  amount REAL,
  type TEXT,
  FOREIGN KEY(user_id) REFERENCES users(id)
)
''')

conn.close()
print("Database initialized successfully.")
