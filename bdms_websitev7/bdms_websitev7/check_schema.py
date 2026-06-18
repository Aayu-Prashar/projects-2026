import sqlite3

conn = sqlite3.connect("bdms.db")
cursor = conn.cursor()

# Show all tables in the database
print("All tables in bdms.db:")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
for t in tables:
    print("-", t[0])

# Show schema for each table
for t in tables:
    print(f"\nSchema for table: {t[0]}")
    cursor.execute(f"PRAGMA table_info({t[0]});")
    for row in cursor.fetchall():
        print(row)

conn.close()
