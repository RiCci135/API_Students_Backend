from sqlalchemy import Column, Integer, String, Float, Date, Text
from database import Base

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100), nullable=False)
    group = Column(String(20), nullable=False)
    email = Column(String(100), unique=True, index=True)
    phone = Column(String(20))
    enrollment_date = Column(Date)

class Grade(Base):
    __tablename__ = "grades"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, nullable=False)
    subject = Column(String(100), nullable=False)
    grade = Column(Integer, nullable=False)
    date_received = Column(Date)
    description = Column(Text)