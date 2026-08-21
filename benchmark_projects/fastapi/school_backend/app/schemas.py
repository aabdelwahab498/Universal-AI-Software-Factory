from pydantic import BaseModel, EmailStr
from typing import Optional, List

class StudentCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr

class StudentResponse(BaseModel):
    id: str
    student_number: str
    first_name: str
    last_name: str
    email: str

class CourseCreate(BaseModel):
    code: str
    title: str
    credits: int

class CourseResponse(BaseModel):
    id: str
    code: str
    title: str
    credits: int

class EnrollmentCreate(BaseModel):
    student_id: str
    course_id: str

class EnrollmentResponse(BaseModel):
    id: str
    student_id: str
    course_id: str
    grade: Optional[float] = None
