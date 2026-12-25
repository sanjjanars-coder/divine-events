
from flask import Flask, render_template, request, redirect, url_for,session,flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY")
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")

def get_db_connection():
    conn = sqlite3.connect("bookings.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            event_type TEXT NOT NULL,
            guests INTEGER NOT NULL,
            event_date TEXT NOT NULL,
            location TEXT NOT NULL,
            requirements TEXT
        )
    """)
    conn.commit()
    conn.close()

create_table()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/bookings', methods=['GET', 'POST'])
def bookings():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        email = request.form['email']
        event_type = request.form['event_type']
        guests = request.form['guests']
        event_date = request.form['event_date']
        location = request.form['location']
        requirements = request.form['requirements']

        conn = get_db_connection()
        conn.execute("""
            INSERT INTO bookings
            (name, phone, email, event_type, guests,
             event_date, location, requirements)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, phone, email, event_type, guests,
              event_date, location, requirements))
        conn.commit()
        conn.close()

        return render_template('confirmation.html')

    return render_template('bookings.html')

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin'] = username
            return redirect(url_for('admin'))

        else:
            return render_template(
                'admin_login.html',
                error="Invalid username or password"
            )

    return render_template('admin_login.html')


@app.route('/admin')
def admin():

    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    conn = get_db_connection()

    bookings = conn.execute(
        "SELECT * FROM bookings ORDER BY id DESC"
    ).fetchall()

    total = len(bookings)

    conn.close()

    return render_template(
        'admin.html',
        bookings=bookings,
        total=total
    )


@app.route('/logout')
def logout():
    session.pop('admin', None)
    return redirect(url_for('admin_login'))

if __name__ == '__main__':
    create_table()
    app.run(debug=True)
