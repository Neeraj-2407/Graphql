from fastapi import FastAPI, Depends
from pydantic import BaseModel
import pyodbc

app = FastAPI()

# 🔹 DB connection
def get_connection():
    return pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=DESKTOP-N8HQ6N0;"
        "DATABASE=demo;"
        "UID=neeraj;"
        "PWD=15;"
    )

# 🔹 Dependency
def get_db():
    conn = get_connection()
    cursor = conn.cursor()
    try:
        yield conn, cursor
    finally:
        cursor.close()
        conn.close()

# 🔹 Pydantic model (input data)
class Student(BaseModel):
    student_id: int
    student_name: str
    student_section: str

# 🔹 GET (root) → fetch students
@app.get("/")
def get_students(db=Depends(get_db)):
    conn, cursor = db

    cursor.execute("SELECT student_id, student_name, student_section FROM students")
    rows = cursor.fetchall()

    return [
        {
            "student_id": row[0],
            "student_name": row[1],
            "student_section": row[2]
        }
        for row in rows
    ]

# 🔹 POST → insert new student
@app.post("/students")
def add_student(student: Student, db=Depends(get_db)):
    conn, cursor = db

    query = """
    INSERT INTO students (student_id, student_name, student_section)
    VALUES (?, ?, ?)
    """

    cursor.execute(query, (student.student_id, student.student_name, student.student_section))
    conn.commit()

    return {"message": "Student added successfully"}

