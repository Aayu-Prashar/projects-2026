from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
from functools import wraps

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- DATABASE CONNECTION ---------------- #
import os   # (put this at the TOP of your file if not already there)

def get_db_connection():
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(BASE_DIR, "bdms.db")

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- LOGIN REQUIRED DECORATOR ---------------- #
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            flash("Please log in to access this page.")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


# ---------------- LOGIN ---------------- #
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # Simple hardcoded credentials (can move to DB later)
        if username == "admin" and password == "admin123":
            session["user"] = username
            flash("Login successful!")
            return redirect(url_for("home"))
        else:
            flash("Invalid username or password!")

    return render_template("login.html")


# ---------------- LOGOUT ---------------- #
@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("Logged out successfully.")
    return redirect(url_for("login"))


# ---------------- HOME PAGE ---------------- #
@app.route('/')
@login_required
def home():
    return render_template('index.html')


# ---------------- DONORS ---------------- #
@app.route('/donors', methods=['GET', 'POST'])
@login_required
def donors():
    conn = get_db_connection()
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        gender = request.form['gender']
        blood_group = request.form['blood_group']
        contact = request.form['contact']
        city = request.form['city']

        conn.execute(
            "INSERT INTO donors (name, age, gender, blood_group, contact, city) VALUES (?, ?, ?, ?, ?, ?)",
            (name, age, gender, blood_group, contact, city)
        )
        conn.commit()
        conn.close()
        flash("Donor added successfully!")
        return redirect(url_for('donors'))

    donors = conn.execute("SELECT * FROM donors").fetchall()
    conn.close()
    return render_template('donors.html', donors=donors)


@app.route('/delete_donor/<int:id>')
@login_required
def delete_donor(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM donors WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash("Donor deleted successfully!")
    return redirect(url_for('donors'))


# ---------------- SEARCH DONOR ---------------- #
@app.route('/search_donor', methods=['GET', 'POST'])
@login_required
def search_donor():
    conn = get_db_connection()
    donors = []
    if request.method == 'POST':
        keyword = request.form['keyword']
        query = """
            SELECT * FROM donors
            WHERE name LIKE ? OR blood_group LIKE ? OR city LIKE ?
        """
        donors = conn.execute(query, (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%')).fetchall()
    conn.close()
    return render_template('search_donor.html', donors=donors)


# ---------------- DONATIONS ---------------- #
@app.route('/donations', methods=['GET', 'POST'])
@login_required
def donations():
    conn = get_db_connection()
    if request.method == 'POST':
        donor_id = request.form['donor_id']
        date = request.form['date']
        quantity_ml = request.form['quantity_ml']
        location = request.form['location']

        conn.execute(
            "INSERT INTO donations (donor_id, date, quantity_ml, location) VALUES (?, ?, ?, ?)",
            (donor_id, date, quantity_ml, location)
        )
        conn.commit()
        conn.close()
        flash("Donation record added successfully!")
        return redirect(url_for('donations'))

    donations = conn.execute("SELECT * FROM donations").fetchall()
    conn.close()
    return render_template('donations.html', donations=donations)


# ---------------- REQUESTS ---------------- #
@app.route('/requests', methods=['GET', 'POST'])
@login_required
def requests_page():
    conn = get_db_connection()
    if request.method == 'POST':
        blood_group = request.form['blood_group']
        units = request.form['units']
        hospital = request.form['hospital']
        contact = request.form['contact']
        date = request.form['date']
        status = request.form['status']

        conn.execute(
            "INSERT INTO requests (blood_group, units, hospital, contact, date, status) VALUES (?, ?, ?, ?, ?, ?)",
            (blood_group, units, hospital, contact, date, status)
        )
        conn.commit()
        conn.close()
        flash("Request added successfully!")
        return redirect(url_for('requests_page'))

    requests_data = conn.execute("SELECT * FROM requests").fetchall()
    conn.close()
    return render_template('requests.html', requests=requests_data)


@app.route('/delete_request/<int:id>')
@login_required
def delete_request(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM requests WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash("Request deleted successfully!")
    return redirect(url_for('requests_page'))


# ---------------- TOP DONORS ---------------- #
@app.route('/top_donors')
@login_required
def top_donors():
    conn = get_db_connection()
    query = """
        SELECT 
            d.id AS donor_id,
            d.name,
            d.blood_group,
            d.city,
            COUNT(n.id) AS total_donations,
            COALESCE(SUM(n.quantity_ml), 0) AS total_volume
        FROM donors d
        LEFT JOIN donations n ON d.id = n.donor_id
        GROUP BY d.id, d.name, d.blood_group, d.city
        ORDER BY total_donations DESC, total_volume DESC
        LIMIT 5;
    """
    top = conn.execute(query).fetchall()
    conn.close()
    return render_template('top_donors.html', top_donors=top)


# ---------------- ADD SAMPLE DATA ---------------- #
@app.route('/add_sample_data')
@login_required
def add_sample_data():
    conn = get_db_connection()

    conn.executescript("""
        INSERT INTO donors (name, age, gender, blood_group, contact, city) VALUES
        ('Aman Singh', 29, 'Male', 'A+', '9876543210', 'Delhi'),
        ('Priya Sharma', 24, 'Female', 'B+', '9123456789', 'Mumbai'),
        ('Ravi Kumar', 35, 'Male', 'O+', '9001122334', 'Chandigarh'),
        ('Ananya Patel', 27, 'Female', 'AB-', '9988776655', 'Pune'),
        ('Sahil Mehta', 31, 'Male', 'O-', '9090909090', 'Lucknow');

        INSERT INTO donations (donor_id, date, quantity_ml, location) VALUES
        (1, '2025-01-10', 450, 'Delhi'),
        (1, '2025-03-15', 500, 'Delhi'),
        (2, '2025-02-05', 480, 'Mumbai'),
        (3, '2025-03-25', 460, 'Chandigarh'),
        (4, '2025-04-01', 500, 'Pune');

        INSERT INTO requests (blood_group, units, hospital, contact, date, status) VALUES
        ('A+', 2, 'AIIMS', '9898989898', '2025-04-05', 'Pending'),
        ('O+', 3, 'Fortis', '9797979797', '2025-04-10', 'Fulfilled'),
        ('B+', 1, 'Apollo', '9696969696', '2025-05-02', 'Pending');
    """)

    conn.commit()
    conn.close()
    flash("Sample data added successfully!")
    return redirect(url_for('home'))


# ---------------- REPORTS ---------------- #
@app.route('/reports')
@login_required
def reports():
    conn = get_db_connection()
    donors_count = conn.execute("SELECT COUNT(*) FROM donors").fetchone()[0]
    donations_count = conn.execute("SELECT COUNT(*) FROM donations").fetchone()[0]
    requests_count = conn.execute("SELECT COUNT(*) FROM requests").fetchone()[0]
    conn.close()
    return render_template('reports.html',
                           donors_count=donors_count,
                           donations_count=donations_count,
                           requests_count=requests_count)


# ---------------- CLEAR ALL DATA ---------------- #
@app.route('/clear')
@login_required
def clear():
    conn = get_db_connection()
    conn.execute("DELETE FROM donors")
    conn.execute("DELETE FROM donations")
    conn.execute("DELETE FROM requests")
    conn.commit()
    conn.close()
    flash("All data cleared successfully!")
    return redirect(url_for('home'))


# ---------------- MAIN ---------------- #
if __name__ == "__main__":
    app.run(debug=True)
