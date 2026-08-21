from fastapi.testclient import TestClient
from app.main import app
from app.models import Student, Teacher, Course, Enrollment

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "Healthy"

def test_create_and_get_student():
    payload = {"first_name": "Alice", "last_name": "Smith", "email": "alice@school.edu"}
    response = client.post("/api/v1/students", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["first_name"] == "Alice"
    assert data["student_number"].startswith("STU-")

    get_resp = client.get("/api/v1/students")
    assert get_resp.status_code == 200
    assert len(get_resp.json()) >= 1

def test_create_and_get_course():
    payload = {"code": "CS101", "title": "Intro to CS", "credits": 3}
    response = client.post("/api/v1/courses", json=payload)
    assert response.status_code == 201
    assert response.json()["code"] == "CS101"

    get_resp = client.get("/api/v1/courses")
    assert get_resp.status_code == 200
    assert len(get_resp.json()) >= 1

def test_enrollment():
    stu_payload = {"first_name": "Bob", "last_name": "Jones", "email": "bob@school.edu"}
    stu_resp = client.post("/api/v1/students", json=stu_payload).json()
    
    crs_payload = {"code": "MATH101", "title": "Calculus I", "credits": 4}
    crs_resp = client.post("/api/v1/courses", json=crs_payload).json()

    enroll_payload = {"student_id": stu_resp["id"], "course_id": crs_resp["id"]}
    response = client.post("/api/v1/enrollments", json=enroll_payload)
    assert response.status_code == 201
    assert response.json()["student_id"] == stu_resp["id"]

def test_sqlalchemy_models():
    stu = Student(id="s1", student_number="STU-1", first_name="A", last_name="B", email="a@b.com")
    t = Teacher(id="t1", employee_id="EMP-1", name="T", email="t@b.com", subject="Math")
    c = Course(id="c1", code="C1", title="Title", credits=3)
    e = Enrollment(id="e1", student_id="s1", course_id="c1", grade=95.0)
    assert stu.first_name == "A"
    assert t.name == "T"
    assert c.code == "C1"
    assert e.grade == 95.0
