from flask import Flask, render_template, request, redirect, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "supersecretkey"

# -------------------- DATABASE CONNECTION --------------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",  # change if needed
    database="student_portal"
)
cursor = db.cursor(dictionary=True)

# -------------------- LOGIN PAGE --------------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        role = request.form["role"]

        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s AND role=%s",
                       (username, password, role))
        user = cursor.fetchone()

        if user:
            session["user_id"] = user["user_id"]
            session["username"] = user["username"]
            session["role"] = user["role"]

            if role == "faculty":
                return redirect("/faculty_dashboard")
            else:
                return redirect("/student_dashboard")
        else:
            return "Invalid login details"
    return render_template("login.html")

# -------------------- FACULTY DASHBOARD --------------------
@app.route("/faculty_dashboard")
def faculty_dashboard():
    if "role" in session and session["role"] == "faculty":
        return render_template("faculty_dashboard.html")
    return redirect("/")

# -------------------- ADD STUDENT --------------------
@app.route("/add_student", methods=["GET", "POST"])
def add_student():
    if "role" in session and session["role"] == "faculty":
        if request.method == "POST":
            name = request.form["name"]
            dob = request.form["dob"]
            email = request.form["email"]
            address = request.form["address"]

            cursor.execute("""
                INSERT INTO student (name, dob, email, address)
                VALUES (%s, %s, %s, %s)
            """, (name, dob, email, address))
            db.commit()

            # create a login for the new student
            cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, 'student')",
                           (name, "student123"))
            db.commit()

            return redirect("/faculty_dashboard")
        return render_template("add_student.html")
    return redirect("/")

# -------------------- ADD OR UPDATE ATTENDANCE --------------------
@app.route("/add_attendance", methods=["GET", "POST"])
def add_attendance():
    if "role" in session and session["role"] == "faculty":
        if request.method == "POST":
            student_id = request.form["student_id"]
            attendance = request.form["attendance"]

            cursor.execute("UPDATE student SET attendance=%s WHERE student_id=%s", (attendance, student_id))
            db.commit()
            return redirect("/view_students")
        return render_template("add_attendance.html")
    return redirect("/")

# -------------------- ADD OR UPDATE RESULT --------------------
@app.route("/add_result", methods=["GET", "POST"])
def add_result():
    if "role" in session and session["role"] == "faculty":
        if request.method == "POST":
            student_id = request.form["student_id"]
            result = request.form["result"]

            cursor.execute("UPDATE student SET result=%s WHERE student_id=%s", (result, student_id))
            db.commit()
            return redirect("/view_students")
        return render_template("add_result.html")
    return redirect("/")

# -------------------- VIEW ALL STUDENTS --------------------
@app.route("/view_students")
def view_students():
    if "role" in session and session["role"] == "faculty":
        cursor.execute("SELECT * FROM student")
        data = cursor.fetchall()
        return render_template("view_students.html", data=data)
    return redirect("/")

# -------------------- STUDENT DASHBOARD --------------------
@app.route("/student_dashboard")
def student_dashboard():
    if "role" in session and session["role"] == "student":
        cursor.execute("SELECT * FROM student WHERE name=%s", (session["username"],))
        data = cursor.fetchone()
        return render_template("student_dashboard.html", data=data)
    return redirect("/")

# -------------------- LOGOUT --------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
