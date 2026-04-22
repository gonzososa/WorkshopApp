from pathlib import Path
import time
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from psycopg2 import OperationalError

from db import get_db_connection


SEED_STUDENTS = [
    ("Ana", "Lopez", 21, "A001", "Software Engineering"),
    ("Miguel", "Santos", 22, "A002", "Computer Science"),
    ("Carla", "Ruiz", 20, "A003", "Information Systems"),
]


def wait_for_database(max_retries=30, sleep_seconds=1):
    last_error = None
    for _ in range(max_retries):
        try:
            conn = get_db_connection()
            conn.close()
            return
        except OperationalError as exc:
            last_error = exc
            time.sleep(sleep_seconds)
    raise RuntimeError("Database is not ready.") from last_error


def create_students_table():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS students (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(80) NOT NULL,
                    lastname VARCHAR(80) NOT NULL,
                    age INTEGER NOT NULL CHECK (age > 0),
                    control VARCHAR(30) NOT NULL UNIQUE,
                    major VARCHAR(120) NOT NULL
                )
                """
            )


def seed_students():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(
                """
                INSERT INTO students (name, lastname, age, control, major)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (control) DO NOTHING
                """,
                SEED_STUDENTS,
            )


if __name__ == "__main__":
    wait_for_database()
    create_students_table()
    seed_students()
    print("Database is ready: students table created and seed data inserted.")
