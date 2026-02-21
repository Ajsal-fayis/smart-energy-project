from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "mysecretkey"   # required for session

# ---------- Database Helper ----------
def get_db():
    return sqlite3.connect(
        "database.db",
        timeout=10,
        check_same_thread=False
    )


# ---------- Create User Table ----------
def init_db():
    con = get_db()
    cur = con.cursor()
    
    cur.execute("PRAGMA journal_mode=WAL;")

    # Users table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        phone TEXT UNIQUE,
        password TEXT
    )
    """)

    # Usage table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS usage (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_phone TEXT,
        units REAL,
        cost REAL,
        date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    con.commit()
    con.close()


# ---------- Home / Login ----------
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        phone = request.form["phone"]
        password = request.form["password"]

        con = get_db()
        cur = con.cursor()

        cur.execute("SELECT * FROM users WHERE phone=? AND password=?",
                    (phone, password))

        user = cur.fetchone()
        con.close()

        if user:
            session["user"] = phone
            return redirect("/dashboard")
        else:
            return "Invalid Login"

    return render_template("login.html")


# ---------- Register ----------
@app.route("/register", methods=["POST"])
def register():

    phone = request.form["phone"]
    password = request.form["password"]

    con = get_db()
    cur = con.cursor()

    try:
        cur.execute("INSERT INTO users(phone,password) VALUES(?,?)",
                    (phone, password))

        con.commit()

    except:
        return "User already exists"

    con.close()

    return redirect("/")


# ---------- Protected Pages ----------
def login_required():
    return "user" in session


@app.route("/dashboard")
def dashboard():

    if not login_required():
        return redirect("/")

    return render_template("index.html")


@app.route("/meter")
def meter():
    if not login_required():
        return redirect("/")
    return render_template("page3.html")


@app.route("/appliance")
def appliance():
    if not login_required():
        return redirect("/")
    return render_template("page4.html")


@app.route("/usage")
def usage():
    if not login_required():
        return redirect("/")
    return render_template("page5.html")


@app.route("/settings")
def settings():
    if not login_required():
        return redirect("/")
    return render_template("page5_1.html")


@app.route("/live")
def live():
    if not login_required():
        return redirect("/")
    return render_template("page6.html")
@app.route("/history")
def history():

    if "user" not in session:
        return redirect("/")

    phone = session["user"]

    con = get_db()
    cur = con.cursor()

    cur.execute("""
    SELECT units, cost, date
    FROM usage
    WHERE user_phone=?
    ORDER BY date DESC
    """, (phone,))

    records = cur.fetchall()

    con.close()

    return render_template("history.html", records=records)


# ---------- Logout ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/save_usage", methods=["POST"])
def save_usage():

    if "user" not in session:
        return redirect("/")

    units = request.form["units"]
    cost = request.form["cost"]

    phone = session["user"]

    con = get_db()
    cur = con.cursor()

    cur.execute("""
    INSERT INTO usage(user_phone, units, cost)
    VALUES(?,?,?)
    """, (phone, units, cost))

    con.commit()
    con.close()

    return "Saved"
# ---------- Run ----------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)