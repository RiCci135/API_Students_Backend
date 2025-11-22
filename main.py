from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import crud
import models
import schemas
from database import SessionLocal, engine, get_db

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Student Journal API",
    description="API for managing students and their grades",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React app address
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Student endpoints
@app.get("/students/", response_model=List[schemas.Student])
def read_students(
    skip: int = 0,
    limit: int = 100,
    group: Optional[str] = None,
    db: Session = Depends(get_db)
):
    if group:
        students = crud.get_students_by_group(db, group=group)
    else:
        students = crud.get_students(db, skip=skip, limit=limit)
    
    # Calculate average grade for each student
    for student in students:
        student.average_grade = crud.get_student_average_grade(db, student.id)
    
    return students

@app.get("/students/{student_id}", response_model=schemas.Student)
def read_student(student_id: int, db: Session = Depends(get_db)):
    db_student = crud.get_student(db, student_id=student_id)
    if db_student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    db_student.average_grade = crud.get_student_average_grade(db, student_id)
    return db_student

@app.post("/students/", response_model=schemas.Student)
def create_student(student: schemas.StudentCreate, db: Session = Depends(get_db)):
    return crud.create_student(db=db, student=student)

@app.put("/students/{student_id}", response_model=schemas.Student)
def update_student(
    student_id: int,
    student: schemas.StudentUpdate,
    db: Session = Depends(get_db)
):
    db_student = crud.update_student(db, student_id=student_id, student=student)
    if db_student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    db_student.average_grade = crud.get_student_average_grade(db, student_id)
    return db_student

@app.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    db_student = crud.delete_student(db, student_id=student_id)
    if db_student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"message": "Student deleted successfully"}

# Grade endpoints
@app.get("/grades/", response_model=List[schemas.Grade])
def read_grades(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_grades(db, skip=skip, limit=limit)

@app.get("/students/{student_id}/grades", response_model=List[schemas.Grade])
def read_student_grades(student_id: int, db: Session = Depends(get_db)):
    return crud.get_student_grades(db, student_id=student_id)

@app.post("/grades/", response_model=schemas.Grade)
def create_grade(grade: schemas.GradeCreate, db: Session = Depends(get_db)):
    # Check if student exists
    student = crud.get_student(db, student_id=grade.student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return crud.create_grade(db=db, grade=grade)

@app.put("/grades/{grade_id}", response_model=schemas.Grade)
def update_grade(
    grade_id: int,
    grade: schemas.GradeUpdate,
    db: Session = Depends(get_db)
):
    db_grade = crud.update_grade(db, grade_id=grade_id, grade=grade)
    if db_grade is None:
        raise HTTPException(status_code=404, detail="Grade not found")
    return db_grade

@app.delete("/grades/{grade_id}")
def delete_grade(grade_id: int, db: Session = Depends(get_db)):
    db_grade = crud.delete_grade(db, grade_id=grade_id)
    if db_grade is None:
        raise HTTPException(status_code=404, detail="Grade not found")
    return {"message": "Grade deleted successfully"}

# Search endpoint
@app.get("/search/")
def search(query: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    students = crud.search_students(db, query=query)
    for student in students:
        student.average_grade = crud.get_student_average_grade(db, student.id)
    return students

# Statistics endpoint
@app.get("/statistics/")
def get_statistics(db: Session = Depends(get_db)):
    students = crud.get_students(db)
    total_students = len(students)
    
    if total_students == 0:
        return {
            "total_students": 0,
            "average_grade_all": 0,
            "groups_count": 0
        }
    
    total_grades = 0
    grade_count = 0
    groups = set()
    
    for student in students:
        groups.add(student.group)
        avg_grade = crud.get_student_average_grade(db, student.id)
        if avg_grade > 0:
            total_grades += avg_grade
            grade_count += 1
    
    average_grade_all = round(total_grades / grade_count, 2) if grade_count > 0 else 0
    
    return {
        "total_students": total_students,
        "average_grade_all": average_grade_all,
        "groups_count": len(groups),
        "groups_list": list(groups)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)