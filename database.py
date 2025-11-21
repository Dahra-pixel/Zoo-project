import sqlite3

def init_db():
    conn = sqlite3.connect("booking.db")
    c = conn.cursor()
    # Users table
    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    # Ticket types table
    c.execute("""
    CREATE TABLE IF NOT EXISTS ticket_types(
        ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT NOT NULL,
        cost INTEGER NOT NULL
    )
    """)

    # Bookings table
    c.execute("""
    CREATE TABLE IF NOT EXISTS bookings(
        booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        ticket_id INTEGER NOT NULL,
        people INTEGER NOT NULL,
        date TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (ticket_id) REFERENCES ticket_types(ticket_id)
    )
    """)
    c.execute("INSERT INTO ticket_types (type, cost) VALUES ('Adult', 30)")
    c.execute("INSERT INTO ticket_types (type, cost) VALUES ('Child', 20)")
    c.execute("INSERT INTO ticket_types (type, cost) VALUES ('Student', 20)")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
