from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
import models
import schemas

# Student CRUD operations
def get_students(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Student).offset(skip).limit(limit).all()

def get_student(db: Session, student_id: int):
    return db.query(models.Student).filter(models.Student.id == student_id).first()

def create_student(db: Session, student: schemas.StudentCreate):
    db_student = models.Student(**student.dict())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student

def update_student(db: Session, student_id: int, student: schemas.StudentUpdate):
    db_student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if db_student:
        update_data = student.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_student, field, value)
        db.commit()
        db.refresh(db_student)
    return db_student

def delete_student(db: Session, student_id: int):
    db_student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if db_student:
        db.delete(db_student)
        db.commit()
    return db_student

# Grade CRUD operations
def get_grades(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Grade).offset(skip).limit(limit).all()

def get_student_grades(db: Session, student_id: int):
    return db.query(models.Grade).filter(models.Grade.student_id == student_id).all()

def get_student_average_grade(db: Session, student_id: int):
    result = db.query(func.avg(models.Grade.grade)).filter(
        models.Grade.student_id == student_id
    ).scalar()
    return round(result, 2) if result else 0.0

def create_grade(db: Session, grade: schemas.GradeCreate):
    db_grade = models.Grade(**grade.dict())
    db.add(db_grade)
    db.commit()
    db.refresh(db_grade)
    return db_grade

def update_grade(db: Session, grade_id: int, grade: schemas.GradeUpdate):
    db_grade = db.query(models.Grade).filter(models.Grade.id == grade_id).first()
    if db_grade:
        update_data = grade.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_grade, field, value)
        db.commit()
        db.refresh(db_grade)
    return db_grade

def delete_grade(db: Session, grade_id: int):
    db_grade = db.query(models.Grade).filter(models.Grade.id == grade_id).first()
    if db_grade:
        db.delete(db_grade)
        db.commit()
    return db_grade

# Search and filtering
def search_students(db: Session, query: str):
    return db.query(models.Student).filter(
        models.Student.full_name.ilike(f"%{query}%") |
        models.Student.group.ilike(f"%{query}%") |
        models.Student.email.ilike(f"%{query}%")
    ).all()

def get_students_by_group(db: Session, group: str):
    return db.query(models.Student).filter(models.Student.group == group).all()