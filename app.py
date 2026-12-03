from flask import Flask, render_template, request, redirect, session
import mysql.connector
from datetime import date

app = Flask(__name__)
app.secret_key = "your_secret_key"

# MySQL connection
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="vedant@277",  # your MySQL password
    database="mini_project"  # your database name
)
cursor = conn.cursor(dictionary=True)

# Home page
@app.route('/')
def index():
    return render_template('index.html')

# Signup
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        cursor.execute("SELECT * FROM user WHERE email=%s", (email,))
        existing_user = cursor.fetchone()
        if existing_user:
            return "Email already exists!"

        cursor.execute("INSERT INTO user (name, email, password) VALUES (%s, %s, %s)", (name, email, password))
        conn.commit()
        return redirect('/login')
    return render_template('signup.html')

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cursor.execute("SELECT * FROM user WHERE email=%s AND password=%s", (email, password))
        user = cursor.fetchone()
        if user:
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            return redirect('/bus')
        else:
            return "Invalid email or password!"
    return render_template('login.html')

# Bus listing page
@app.route('/bus')
def bus():
    if 'user_id' not in session:
        return redirect('/login')
    cursor.execute("SELECT * FROM bus")
    buses = cursor.fetchall()
    return render_template('bus.html', buses=buses)

# Booking page
@app.route('/booking/<int:bus_id>', methods=['GET', 'POST'])
def booking(bus_id):
    if 'user_id' not in session:
        return redirect('/login')
    cursor.execute("SELECT * FROM bus WHERE id=%s", (bus_id,))
    bus = cursor.fetchone()
    if request.method == 'POST':
        seats = int(request.form['seats'])
        if seats > bus['seats']:
            return "Not enough seats available!"
        # Update bus seats
        cursor.execute("UPDATE bus SET seats = seats - %s WHERE id=%s", (seats, bus_id))
        # Insert booking
        cursor.execute(
            "INSERT INTO booking (user_id, bus_id, seats_booked, booking_date) VALUES (%s, %s, %s, %s)",
            (session['user_id'], bus_id, seats, date.today())
        )
        conn.commit()
        return "Booking successful! <a href='/bus'>Back to Buses</a>"
    return render_template('booking.html', bus=bus)

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == "__main__":
    app.run(debug=True)



