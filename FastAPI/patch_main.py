from typing import Optional
from pydantic import BaseModel
from fastapi import HTTPException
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

# 🔹 PATCH model (all fields optional)
class StudentUpdate(BaseModel):
    student_name: Optional[str] = None
    student_section: Optional[str] = None

# 🔹 PATCH API
@app.patch("/students/{student_id}")
def patch_student(student_id: int, data: StudentUpdate, db=Depends(get_db)):
    conn, cursor = db

    # Check if student exists
    cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
    if cursor.fetchone() is None:
        raise HTTPException(status_code=404, detail="Student not found")

    # Build dynamic query
    updates = []
    values = []

    if data.student_name is not None:
        updates.append("student_name = ?")
        values.append(data.student_name)

    if data.student_section is not None:
        updates.append("student_section = ?")
        values.append(data.student_section)

    if not updates:
        raise HTTPException(status_code=400, detail="No fields provided to update")

    values.append(student_id)

    query = f"UPDATE students SET {', '.join(updates)} WHERE student_id = ?"
    cursor.execute(query, values)
    conn.commit()

    return {"message": f"Student {student_id} updated successfully"}