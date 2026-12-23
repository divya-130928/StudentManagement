from flask import Flask, render_template, request, redirect
import sqlite3
import os

app = Flask(__name__)

DB = os.path.join(os.path.dirname(__file__), "students.db")


def connect():
    return sqlite3.connect(DB)


def create_table():
    con = connect()

    con.execute("""
        CREATE TABLE IF NOT EXISTS students(
            regno TEXT PRIMARY KEY,
            name TEXT,
            department TEXT,
            email TEXT
        )
    """)

    con.commit()
    con.close()


@app.route("/")
def home():
    con = connect()

    students = con.execute(
        "SELECT * FROM students"
    ).fetchall()

    con.close()

    return render_template("index.html", students=students)


@app.route("/add", methods=["POST"])
def add():
    regno = request.form["regno"]
    name = request.form["name"]
    department = request.form["department"]
    email = request.form["email"]

    con = connect()

    try:
        con.execute(
            "INSERT INTO students VALUES (?, ?, ?, ?)",
            (regno, name, department, email)
        )
        con.commit()
    except sqlite3.IntegrityError:
        pass

    con.close()

    return redirect("/")


@app.route("/search", methods=["POST"])
def search():
    regno = request.form["regno"]

    con = connect()

    student = con.execute(
        "SELECT * FROM students WHERE regno=?",
        (regno,)
    ).fetchone()

    con.close()

    return render_template(
        "index.html",
        students=[student] if student else [],
        message="Student Found" if student else "Student Not Found"
    )


@app.route("/delete/<regno>")
def delete(regno):
    con = connect()

    con.execute(
        "DELETE FROM students WHERE regno=?",
        (regno,)
    )

    con.commit()
    con.close()

    return redirect("/")


create_table()

if __name__ == "__main__":
    app.run(debug=True)
