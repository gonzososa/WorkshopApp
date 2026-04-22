import os

from flask import Flask, flash, redirect, render_template, request, url_for
from psycopg2 import IntegrityError
from psycopg2.extras import RealDictCursor

from db import get_db_connection

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "change-me")


def get_students():
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id, name, lastname, age, control, major
                FROM students
                ORDER BY lastname, name
                """
            )
            return cur.fetchall()


def parse_student_form(form_data):
    name = form_data.get("name", "").strip()
    lastname = form_data.get("lastname", "").strip()
    control = form_data.get("control", "").strip()
    major = form_data.get("major", "").strip()
    age_raw = form_data.get("age", "").strip()

    if not all([name, lastname, control, major, age_raw]):
        raise ValueError("All fields are required.")

    try:
        age = int(age_raw)
    except ValueError as exc:
        raise ValueError("Age must be a number.") from exc

    if age <= 0:
        raise ValueError("Age must be greater than 0.")

    return name, lastname, age, control, major


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        action = request.form.get("action", "").strip()

        try:
            if action == "create":
                name, lastname, age, control, major = parse_student_form(request.form)
                with get_db_connection() as conn:
                    with conn.cursor() as cur:
                        cur.execute(
                            """
                            INSERT INTO students (name, lastname, age, control, major)
                            VALUES (%s, %s, %s, %s, %s)
                            """,
                            (name, lastname, age, control, major),
                        )
                flash("Student created.")
            elif action == "update":
                student_id_raw = request.form.get("student_id", "").strip()
                if not student_id_raw:
                    raise ValueError("Student id is required.")
                student_id = int(student_id_raw)
                name, lastname, age, control, major = parse_student_form(request.form)
                with get_db_connection() as conn:
                    with conn.cursor() as cur:
                        cur.execute(
                            """
                            UPDATE students
                            SET name = %s, lastname = %s, age = %s, control = %s, major = %s
                            WHERE id = %s
                            """,
                            (name, lastname, age, control, major, student_id),
                        )
                flash("Student updated.")
            elif action == "delete":
                student_id_raw = request.form.get("student_id", "").strip()
                if not student_id_raw:
                    raise ValueError("Student id is required.")
                student_id = int(student_id_raw)
                with get_db_connection() as conn:
                    with conn.cursor() as cur:
                        cur.execute("DELETE FROM students WHERE id = %s", (student_id,))
                flash("Student deleted.")
            else:
                raise ValueError("Invalid action.")
        except ValueError as exc:
            flash(str(exc))
        except IntegrityError:
            flash("Control must be unique.")

        return redirect(url_for("index"))

    students = get_students()
    edit_id_raw = request.args.get("edit", "").strip()
    edit_id = None
    if edit_id_raw:
        try:
            edit_id = int(edit_id_raw)
        except ValueError:
            flash("Invalid edit id.")

    edit_student = None
    if edit_id is not None:
        for student in students:
            if student["id"] == edit_id:
                edit_student = student
                break

    return render_template("index.html", students=students, edit_student=edit_student)


if __name__ == "__main__":
    app.run(debug=True)
