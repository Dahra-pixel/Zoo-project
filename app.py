from flask import Flask, render_template, request, redirect, session
import sqlite3
from database import init_db

app = Flask(__name__)
app.secret_key = "SECRET123"   # Change this in production
init_db()  # make sure DB exists

# Helper: get database connection
def get_db():
    return sqlite3.connect("booking.db", check_same_thread=False)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        db = get_db()
        c = db.cursor()
        # Insert new user
        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            db.commit()
        except:
            return "User already exists"
        return redirect("/login")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        db = get_db()
        c = db.cursor()
        c.execute("SELECT id FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        if user:
            session["user_id"] = user[0]
            session["username"] = username
            return redirect("/")
        else:
            return "Invalid login"
    return render_template("login.html")

def init_db():
    conn = sqlite3.connect("booking.db")
    c = conn.cursor()
    # Create users table
    c.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    # Create bookings table
    c.execute("""
        CREATE TABLE IF NOT EXISTS bookings(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            people INTEGER,
            date TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    conn.commit()
    conn.close()

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")



@app.route("/", methods=["GET", "POST"])
@app.route("/book", methods=["GET", "POST"])
def book():
    # must be logged in
    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":
        selected_date = request.form["date"]
        adults = int(request.form["adults"])
        children = int(request.form["children"])
        students = int(request.form["students"])

        db = get_db()
        c = db.cursor()

        # Insert each ticket type separately if > 0
        if adults > 0:
            c.execute("""
                INSERT INTO bookings (user_id, ticket_id, people, date)
                VALUES (?, ?, ?, ?)
            """, (session["user_id"], 1, adults, selected_date))  # 1 = Adults

        if children > 0:
            c.execute("""
                INSERT INTO bookings (user_id, ticket_id, people, date)
                VALUES (?, ?, ?, ?)
            """, (session["user_id"], 2, children, selected_date))  # 2 = Children

        if students > 0:
            c.execute("""
                INSERT INTO bookings (user_id, ticket_id, people, date)
                VALUES (?, ?, ?, ?)
            """, (session["user_id"], 3, students, selected_date))  # 3 = Students

        db.commit()

        total_people = adults + children + students

        return render_template("confirm.html", 
                               date=selected_date, 
                               people=total_people)

    return render_template("book.html")

@app.route("/my-bookings")
def my_bookings():
    if "user_id" not in session:
        return redirect("/login")
    db = get_db()
    c = db.cursor()
    c.execute("SELECT date FROM bookings WHERE user_id=?", (session["user_id"],))
    rows = c.fetchall()
    return render_template("bookings.html", bookings=rows)

@app.route("/home")
def home():
    
    return render_template("home.html")

if __name__ == "__main__":
    init_db()
    app.run(debug=True)