from pydantic import BaseModel, EmailStr, validator
from typing import Optional
from datetime import date

class StudentBase(BaseModel):
    full_name: str
    group: str
    email: EmailStr
    phone: Optional[str] = None
    enrollment_date: date

class StudentCreate(StudentBase):
    pass

class StudentUpdate(BaseModel):
    full_name: Optional[str] = None
    group: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None

class Student(StudentBase):
    id: int
    average_grade: Optional[float] = None

    class Config:
        from_attributes = True

class GradeBase(BaseModel):
    student_id: int
    subject: str
    grade: int
    date_received: date
    description: Optional[str] = None

    @validator('grade')
    def validate_grade(cls, v):
        if v < 1 or v > 5:
            raise ValueError('Grade must be between 1 and 5')
        return v

class GradeCreate(GradeBase):
    pass

class GradeUpdate(BaseModel):
    subject: Optional[str] = None
    grade: Optional[int] = None
    date_received: Optional[date] = None
    description: Optional[str] = None

class Grade(GradeBase):
    id: int

    class Config:
        from_attributes = True