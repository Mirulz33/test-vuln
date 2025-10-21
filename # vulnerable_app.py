# vulnerable_app.py
from flask import Flask, request, redirect, url_for, send_from_directory, g
import sqlite3
import os

APP_DIR = os.path.dirname(__file__)
UPLOAD_FOLDER = os.path.join(APP_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
DATABASE = os.path.join(APP_DIR, 'vuln.db')

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = sqlite3.connect(DATABASE)
        g._database = db
    return db

@app.teardown_appcontext
def close_connection(exc):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.route('/init')
def init_db():
    db = get_db()
    cur = db.cursor()
    cur.execute('DROP TABLE IF EXISTS users;')
    cur.execute('CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT);')
    # user with plaintext password
    cur.execute("INSERT INTO users (username, password) VALUES ('alice', 'password123');")
    db.commit()
    return 'DB initialized with one user (alice / password123).'

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        cur = db.cursor()
        # INSECURE: directly embedding values into SQL (and storing plaintext password)
        cur.execute(f"INSERT INTO users (username, password) VALUES ('{username}', '{password}');")
        db.commit()
        return 'registered'
    return '''
        <form method="post">
          Username: <input name="username"><br>
          Password: <input name="password" type="password"><br>
          <input type="submit" value="Register">
        </form>
    '''

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']
        db = get_db()
        cur = db.cursor()
        # INSECURE: vulnerable to SQL injection
        query = f"SELECT id FROM users WHERE username = '{u}' AND password = '{p}' LIMIT 1;"
        cur.execute(query)
        row = cur.fetchone()
        if row:
            return f'Welcome user id {row[0]}'
        else:
            return 'Login fail
