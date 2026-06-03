from fastapi import FastAPI, Depends, HTTPException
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

# 🔹 Model for update
class UpdateSection(BaseModel):
    student_section: str

# 🔹 GET all students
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

# 🔹 UPDATE student section by ID
@app.put("/students/{student_id}")
def update_student_section(student_id: int, data: UpdateSection, db=Depends(get_db)):
    conn, cursor = db

    # Check if student exists
    cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
    if cursor.fetchone() is None:
        raise HTTPException(status_code=404, detail="Student not found")

    # Update query
    cursor.execute(
        "UPDATE students SET student_section = ? WHERE student_id = ?",
        (data.student_section, student_id)
    )
    conn.commit()

    return {"message": f"Student {student_id} updated to section {data.student_section}"}