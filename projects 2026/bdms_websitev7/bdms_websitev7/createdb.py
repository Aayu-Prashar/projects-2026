import sqlite3

conn = sqlite3.connect("bdms.db")

conn.execute("""
CREATE TABLE IF NOT EXISTS donors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    gender TEXT,
    blood_group TEXT,
    contact TEXT,
    city TEXT
);
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS donations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    donor_id INTEGER,
    date TEXT,
    quantity_ml INTEGER,
    location TEXT
);
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    blood_group TEXT,
    units INTEGER,
    hospital TEXT,
    contact TEXT,
    date TEXT,
    status TEXT
);
""")

conn.commit()
conn.close()

print("Tables created successfully ✅")