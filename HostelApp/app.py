from flask import Flask, render_template, request, redirect, url_for
from flask_mysqldb import MySQL

app = Flask(__name__)
app.secret_key = "hostel_secret"

# MySQL Config
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'hostel_db'

mysql = MySQL(app)

# ---------------- Dashboard ----------------
@app.route("/")
def index():
    return render_template("index.html")

# ---------------- Add Student ----------------
@app.route("/add_student", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        roll = request.form['roll']
        name = request.form['name']
        course = request.form['course']
        year = request.form['year']
        phone = request.form['phone']
        address = request.form['address']

        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO students (roll_no, name, course, year, phone, address)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, (roll, name, course, year, phone, address))
        mysql.connection.commit()
        cur.close()

        return redirect(url_for("view_students"))

    return render_template("add_student.html")

# ---------------- View Students ----------------
@app.route("/students")
def view_students():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM students")
    students = cur.fetchall()
    cur.close()

    return render_template("view_students.html", students=students)

# ---------------- Add Room ----------------
@app.route("/add_room", methods=["GET", "POST"])
def add_room():
    if request.method == "POST":
        room_no = request.form['room_no']
        capacity = request.form['capacity']

        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO rooms (room_no, capacity) VALUES (%s,%s)",
            (room_no, capacity)
        )
        mysql.connection.commit()
        cur.close()

        return redirect(url_for("index"))

    return render_template("add_room.html")

# ---------------- Allocate Room ----------------
@app.route("/allocate", methods=["GET", "POST"])
def allocate_room():
    cur = mysql.connection.cursor()

    if request.method == "POST":
        student_id = request.form['student_id']
        room_id = request.form['room_id']

        cur.execute("""
            INSERT INTO allocations (student_id, room_id, allocated_date)
            VALUES (%s,%s,CURDATE())
        """, (student_id, room_id))

        cur.execute("UPDATE rooms SET occupied = occupied + 1 WHERE room_id=%s", (room_id,))
        mysql.connection.commit()

        return redirect(url_for("view_allocations"))

    cur.execute("SELECT student_id, name FROM students")
    students = cur.fetchall()

    cur.execute("SELECT room_id, room_no FROM rooms")
    rooms = cur.fetchall()

    cur.close()
    return render_template("allocate_room.html", students=students, rooms=rooms)

# ---------------- View Allocations ----------------
@app.route("/allocations")
def view_allocations():
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT a.allocation_id, s.name, r.room_no, a.allocated_date
        FROM allocations a
        JOIN students s ON a.student_id = s.student_id
        JOIN rooms r ON a.room_id = r.room_id
    """)
    data = cur.fetchall()
    cur.close()

    return render_template("view_allocations.html", allocations=data)

if __name__ == "__main__":
    app.run(debug=True)




@app.route("/fees", methods=["GET", "POST"])
def fees():
    cur = mysql.connection.cursor()

    if request.method == "POST":
        student_id = request.form['student_id']
        amount = request.form['amount']
        status = request.form['status']

        cur.execute("""
            INSERT INTO fees (student_id, amount, status, payment_date)
            VALUES (%s,%s,%s,CURDATE())
        """, (student_id, amount, status))
        mysql.connection.commit()

    cur.execute("SELECT student_id, name FROM students")
    students = cur.fetchall()

    cur.execute("""
        SELECT s.name, f.amount, f.status, f.payment_date
        FROM fees f
        JOIN students s ON f.student_id = s.student_id
    """)
    fees_data = cur.fetchall()

    cur.close()
    return render_template("fees.html", students=students, fees=fees_data)