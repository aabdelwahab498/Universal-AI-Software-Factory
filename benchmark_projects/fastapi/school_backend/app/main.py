import uuid
from typing import List
from fastapi import FastAPI, HTTPException, status
from app.schemas import StudentCreate, StudentResponse, CourseCreate, CourseResponse, EnrollmentCreate, EnrollmentResponse

app = FastAPI(
    title="School Management System API",
    version="1.0.0",
    description="FastAPI Production Backend for School Management System"
)

# In-memory data store for verification suite
students_db = []
courses_db = []
enrollments_db = []

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "Healthy", "service": "School Management System API"}

@app.get("/api/v1/students", response_model=List[StudentResponse], tags=["Students"])
def get_students():
    return students_db

@app.post("/api/v1/students", response_model=StudentResponse, status_code=status.HTTP_201_CREATED, tags=["Students"])
def create_student(student: StudentCreate):
    student_num = f"STU-{len(students_db) + 1001}"
    new_student = {
        "id": str(uuid.uuid4()),
        "student_number": student_num,
        "first_name": student.first_name,
        "last_name": student.last_name,
        "email": student.email
    }
    students_db.append(new_student)
    return new_student

@app.get("/api/v1/courses", response_model=List[CourseResponse], tags=["Courses"])
def get_courses():
    return courses_db

@app.post("/api/v1/courses", response_model=CourseResponse, status_code=status.HTTP_201_CREATED, tags=["Courses"])
def create_course(course: CourseCreate):
    new_course = {
        "id": str(uuid.uuid4()),
        "code": course.code,
        "title": course.title,
        "credits": course.credits
    }
    courses_db.append(new_course)
    return new_course

@app.post("/api/v1/enrollments", response_model=EnrollmentResponse, status_code=status.HTTP_201_CREATED, tags=["Enrollments"])
def enroll_student(enrollment: EnrollmentCreate):
    new_enrollment = {
        "id": str(uuid.uuid4()),
        "student_id": enrollment.student_id,
        "course_id": enrollment.course_id,
        "grade": None
    }
    enrollments_db.append(new_enrollment)
    return new_enrollment
