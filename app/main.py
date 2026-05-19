from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from pymongo.errors import DuplicateKeyError

from app.database import get_database
from app.security import create_access_token, decode_access_token, hash_password, verify_password


ADMIN = "administrador"
SECRETARY = "secretaria"
TEACHER = "professor"
STUDENT = "aluno"

ROLE_LABELS = {
    ADMIN: "Administrador",
    SECRETARY: "Secretaria",
    TEACHER: "Professor",
    STUDENT: "Aluno",
}

app = FastAPI(title="EduSafe Mock", version="1.0.0")
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")
bearer = HTTPBearer(auto_error=False)


class LoginRequest(BaseModel):
    email: str
    password: str


class StudentCreate(BaseModel):
    name: str = Field(min_length=2)
    email: str = Field(min_length=5)
    registration: str = Field(min_length=2)
    password: Optional[str] = None


class TeacherCreate(BaseModel):
    name: str = Field(min_length=2)
    email: str = Field(min_length=5)
    specialty: str = Field(min_length=2)
    password: Optional[str] = None


class CourseCreate(BaseModel):
    name: str = Field(min_length=2)
    code: str = Field(min_length=2)
    teacher_id: Optional[str] = None


class EnrollmentCreate(BaseModel):
    student_id: str
    course_id: str


class GradeCreate(BaseModel):
    student_id: str
    course_id: str
    term: str = Field(min_length=2)
    value: float = Field(ge=0, le=10)


class AttendanceCreate(BaseModel):
    student_id: str
    course_id: str
    date: str = Field(min_length=8)
    present: bool


def serialize(value):
    if isinstance(value, ObjectId):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, list):
        return [serialize(item) for item in value]
    if isinstance(value, dict):
        serialized = {}
        for key, item in value.items():
            if key == "_id":
                serialized["id"] = serialize(item)
            elif key != "password_hash":
                serialized[key] = serialize(item)
        return serialized
    return value


def to_object_id(value: str) -> ObjectId:
    try:
        return ObjectId(value)
    except (InvalidId, TypeError) as exc:
        raise HTTPException(status_code=400, detail="ID invalido") from exc


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer),
    db=Depends(get_database),
):
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token ausente")

    try:
        payload = decode_access_token(credentials.credentials)
        user = db.users.find_one({"_id": to_object_id(payload["sub"])})
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token invalido") from exc

    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario nao encontrado")
    return user


def require_roles(user: dict, *roles: str) -> None:
    if user["role"] not in roles:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permissao insuficiente")


def teacher_course_ids(db, user: dict) -> list[str]:
    if user["role"] != TEACHER:
        return []
    return [str(course["_id"]) for course in db.courses.find({"teacher_id": user.get("profile_id")})]


def student_course_ids(db, user: dict) -> list[str]:
    if user["role"] != STUDENT:
        return []
    return [enrollment["course_id"] for enrollment in db.enrollments.find({"student_id": user.get("profile_id")})]


def visible_course_ids(db, user: dict) -> Optional[list[str]]:
    if user["role"] in [ADMIN, SECRETARY]:
        return None
    if user["role"] == TEACHER:
        return teacher_course_ids(db, user)
    return student_course_ids(db, user)


def user_can_use_course(db, user: dict, course_id: str) -> bool:
    if user["role"] == ADMIN:
        return True
    if user["role"] == TEACHER:
        return course_id in teacher_course_ids(db, user)
    return False


def ensure_student_enrolled(db, student_id: str, course_id: str) -> None:
    if not db.enrollments.find_one({"student_id": student_id, "course_id": course_id}):
        raise HTTPException(status_code=400, detail="Aluno nao esta matriculado nessa disciplina")


def add_people_names(db, items: list[dict]) -> list[dict]:
    for item in items:
        student = db.students.find_one({"_id": to_object_id(item["student_id"])}) if item.get("student_id") else None
        course = db.courses.find_one({"_id": to_object_id(item["course_id"])}) if item.get("course_id") else None
        if student:
            item["student_name"] = student["name"]
        if course:
            item["course_name"] = course["name"]
            item["course_code"] = course["code"]
    return items


@app.get("/")
def index():
    return FileResponse(static_dir / "index.html")


@app.get("/api/health")
def health(db=Depends(get_database)):
    db.command("ping")
    return {"status": "ok"}


@app.post("/api/auth/login")
def login(payload: LoginRequest, db=Depends(get_database)):
    user = db.users.find_one({"email": payload.email.lower().strip()})
    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Email ou senha invalidos")

    token = create_access_token(str(user["_id"]))
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": serialize(user),
    }


@app.get("/api/me")
def me(user=Depends(get_current_user), db=Depends(get_database)):
    profile = None
    if user.get("profile_id") and user["role"] == STUDENT:
        profile = db.students.find_one({"_id": to_object_id(user["profile_id"])})
    if user.get("profile_id") and user["role"] == TEACHER:
        profile = db.teachers.find_one({"_id": to_object_id(user["profile_id"])})
    return {"user": serialize(user), "profile": serialize(profile), "role_label": ROLE_LABELS[user["role"]]}


@app.get("/api/dashboard")
def dashboard(user=Depends(get_current_user), db=Depends(get_database)):
    if user["role"] == STUDENT:
        grades = add_people_names(db, [serialize(g) for g in db.grades.find({"student_id": user["profile_id"]})])
        attendance = list(db.attendance.find({"student_id": user["profile_id"]}))
        present = sum(1 for item in attendance if item["present"])
        rate = round((present / len(attendance)) * 100, 1) if attendance else None
        return {
            "notice": "Este sistema e apenas uma simulacao. Nao insira dados reais.",
            "counts": {"disciplinas": len(student_course_ids(db, user)), "notas": len(grades)},
            "grades": grades,
            "attendance_rate": rate,
        }

    course_scope = visible_course_ids(db, user)
    course_query = {} if course_scope is None else {"_id": {"$in": [to_object_id(course_id) for course_id in course_scope]}}
    grade_query = {} if course_scope is None else {"course_id": {"$in": course_scope}}
    return {
        "notice": "Este sistema e apenas uma simulacao. Nao insira dados reais.",
        "counts": {
            "alunos": db.students.count_documents({}),
            "professores": db.teachers.count_documents({}),
            "disciplinas": db.courses.count_documents(course_query),
            "notas": db.grades.count_documents(grade_query),
        },
        "recent_grades": add_people_names(db, [serialize(g) for g in db.grades.find(grade_query).sort("_id", -1).limit(5)]),
    }


@app.get("/api/students")
def list_students(user=Depends(get_current_user), db=Depends(get_database)):
    if user["role"] in [ADMIN, SECRETARY]:
        students = list(db.students.find().sort("name", 1))
    elif user["role"] == TEACHER:
        course_ids = teacher_course_ids(db, user)
        student_ids = [e["student_id"] for e in db.enrollments.find({"course_id": {"$in": course_ids}})]
        students = list(db.students.find({"_id": {"$in": [to_object_id(student_id) for student_id in student_ids]}}).sort("name", 1))
    else:
        students = list(db.students.find({"_id": to_object_id(user["profile_id"])}))
    return serialize(students)


@app.post("/api/students", status_code=201)
def create_student(payload: StudentCreate, user=Depends(get_current_user), db=Depends(get_database)):
    require_roles(user, ADMIN, SECRETARY)
    password = payload.password or "aluno123"
    student = {
        "name": payload.name.strip(),
        "email": payload.email.lower().strip(),
        "registration": payload.registration.strip(),
        "created_at": now_iso(),
    }
    try:
        result = db.students.insert_one(student)
        db.users.insert_one(
            {
                "name": student["name"],
                "email": student["email"],
                "role": STUDENT,
                "profile_id": str(result.inserted_id),
                "password_hash": hash_password(password),
                "created_at": now_iso(),
            }
        )
    except DuplicateKeyError as exc:
        raise HTTPException(status_code=409, detail="Aluno, email ou matricula ja cadastrado") from exc
    student["id"] = str(result.inserted_id)
    return {"student": serialize(student), "initial_password": password}


@app.get("/api/teachers")
def list_teachers(user=Depends(get_current_user), db=Depends(get_database)):
    if user["role"] in [ADMIN, SECRETARY]:
        teachers = list(db.teachers.find().sort("name", 1))
    elif user["role"] == TEACHER:
        teachers = list(db.teachers.find({"_id": to_object_id(user["profile_id"])}))
    else:
        raise HTTPException(status_code=403, detail="Permissao insuficiente")
    return serialize(teachers)


@app.post("/api/teachers", status_code=201)
def create_teacher(payload: TeacherCreate, user=Depends(get_current_user), db=Depends(get_database)):
    require_roles(user, ADMIN, SECRETARY)
    password = payload.password or "professor123"
    teacher = {
        "name": payload.name.strip(),
        "email": payload.email.lower().strip(),
        "specialty": payload.specialty.strip(),
        "created_at": now_iso(),
    }
    try:
        result = db.teachers.insert_one(teacher)
        db.users.insert_one(
            {
                "name": teacher["name"],
                "email": teacher["email"],
                "role": TEACHER,
                "profile_id": str(result.inserted_id),
                "password_hash": hash_password(password),
                "created_at": now_iso(),
            }
        )
    except DuplicateKeyError as exc:
        raise HTTPException(status_code=409, detail="Professor ou email ja cadastrado") from exc
    teacher["id"] = str(result.inserted_id)
    return {"teacher": serialize(teacher), "initial_password": password}


@app.get("/api/courses")
def list_courses(user=Depends(get_current_user), db=Depends(get_database)):
    scope = visible_course_ids(db, user)
    query = {} if scope is None else {"_id": {"$in": [to_object_id(course_id) for course_id in scope]}}
    courses = [serialize(course) for course in db.courses.find(query).sort("name", 1)]
    for course in courses:
        teacher = db.teachers.find_one({"_id": to_object_id(course["teacher_id"])}) if course.get("teacher_id") else None
        course["teacher_name"] = teacher["name"] if teacher else "Sem professor"
    return courses


@app.post("/api/courses", status_code=201)
def create_course(payload: CourseCreate, user=Depends(get_current_user), db=Depends(get_database)):
    require_roles(user, ADMIN, SECRETARY)
    teacher_id = payload.teacher_id or None
    if teacher_id and not db.teachers.find_one({"_id": to_object_id(teacher_id)}):
        raise HTTPException(status_code=404, detail="Professor nao encontrado")
    course = {
        "name": payload.name.strip(),
        "code": payload.code.upper().strip(),
        "teacher_id": teacher_id,
        "created_at": now_iso(),
    }
    try:
        result = db.courses.insert_one(course)
    except DuplicateKeyError as exc:
        raise HTTPException(status_code=409, detail="Codigo de disciplina ja cadastrado") from exc
    course["id"] = str(result.inserted_id)
    return serialize(course)


@app.get("/api/enrollments")
def list_enrollments(user=Depends(get_current_user), db=Depends(get_database)):
    if user["role"] in [ADMIN, SECRETARY]:
        query = {}
    elif user["role"] == TEACHER:
        query = {"course_id": {"$in": teacher_course_ids(db, user)}}
    else:
        query = {"student_id": user["profile_id"]}
    enrollments = add_people_names(db, [serialize(item) for item in db.enrollments.find(query).sort("_id", -1)])
    return enrollments


@app.post("/api/enrollments", status_code=201)
def create_enrollment(payload: EnrollmentCreate, user=Depends(get_current_user), db=Depends(get_database)):
    require_roles(user, ADMIN, SECRETARY)
    if not db.students.find_one({"_id": to_object_id(payload.student_id)}):
        raise HTTPException(status_code=404, detail="Aluno nao encontrado")
    if not db.courses.find_one({"_id": to_object_id(payload.course_id)}):
        raise HTTPException(status_code=404, detail="Disciplina nao encontrada")
    enrollment = {"student_id": payload.student_id, "course_id": payload.course_id, "created_at": now_iso()}
    try:
        result = db.enrollments.insert_one(enrollment)
    except DuplicateKeyError as exc:
        raise HTTPException(status_code=409, detail="Aluno ja matriculado nessa disciplina") from exc
    enrollment["id"] = str(result.inserted_id)
    return serialize(enrollment)


@app.get("/api/grades")
def list_grades(user=Depends(get_current_user), db=Depends(get_database)):
    if user["role"] in [ADMIN, SECRETARY]:
        query = {}
    elif user["role"] == TEACHER:
        query = {"course_id": {"$in": teacher_course_ids(db, user)}}
    else:
        query = {"student_id": user["profile_id"]}
    return add_people_names(db, [serialize(item) for item in db.grades.find(query).sort("_id", -1)])


@app.post("/api/grades", status_code=201)
def create_grade(payload: GradeCreate, user=Depends(get_current_user), db=Depends(get_database)):
    require_roles(user, ADMIN, TEACHER)
    if not user_can_use_course(db, user, payload.course_id):
        raise HTTPException(status_code=403, detail="Professor nao vinculado a disciplina")
    if not db.students.find_one({"_id": to_object_id(payload.student_id)}):
        raise HTTPException(status_code=404, detail="Aluno nao encontrado")
    if not db.courses.find_one({"_id": to_object_id(payload.course_id)}):
        raise HTTPException(status_code=404, detail="Disciplina nao encontrada")
    ensure_student_enrolled(db, payload.student_id, payload.course_id)
    grade = {
        "student_id": payload.student_id,
        "course_id": payload.course_id,
        "term": payload.term.strip(),
        "value": payload.value,
        "created_at": now_iso(),
    }
    db.grades.update_one(
        {"student_id": payload.student_id, "course_id": payload.course_id, "term": grade["term"]},
        {"$set": grade},
        upsert=True,
    )
    return grade


@app.get("/api/attendance")
def list_attendance(user=Depends(get_current_user), db=Depends(get_database)):
    if user["role"] in [ADMIN, SECRETARY]:
        query = {}
    elif user["role"] == TEACHER:
        query = {"course_id": {"$in": teacher_course_ids(db, user)}}
    else:
        query = {"student_id": user["profile_id"]}
    return add_people_names(db, [serialize(item) for item in db.attendance.find(query).sort("_id", -1)])


@app.post("/api/attendance", status_code=201)
def create_attendance(payload: AttendanceCreate, user=Depends(get_current_user), db=Depends(get_database)):
    require_roles(user, ADMIN, TEACHER)
    if not user_can_use_course(db, user, payload.course_id):
        raise HTTPException(status_code=403, detail="Professor nao vinculado a disciplina")
    if not db.students.find_one({"_id": to_object_id(payload.student_id)}):
        raise HTTPException(status_code=404, detail="Aluno nao encontrado")
    if not db.courses.find_one({"_id": to_object_id(payload.course_id)}):
        raise HTTPException(status_code=404, detail="Disciplina nao encontrada")
    ensure_student_enrolled(db, payload.student_id, payload.course_id)
    attendance = {
        "student_id": payload.student_id,
        "course_id": payload.course_id,
        "date": payload.date.strip(),
        "present": payload.present,
        "created_at": now_iso(),
    }
    db.attendance.update_one(
        {"student_id": payload.student_id, "course_id": payload.course_id, "date": attendance["date"]},
        {"$set": attendance},
        upsert=True,
    )
    return attendance
