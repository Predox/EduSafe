from app.database import ensure_indexes, get_database
from app.main import ADMIN, SECRETARY, STUDENT, TEACHER
from app.security import hash_password


COLLECTIONS = ["users", "students", "teachers", "courses", "enrollments", "grades", "attendance"]


def seed_database(db) -> dict:
    for collection in COLLECTIONS:
        db[collection].delete_many({})

    ensure_indexes(db)

    teacher_id = db.teachers.insert_one(
        {
            "name": "Marina Lopes",
            "email": "marina.prof@edusafe.local",
            "specialty": "Matematica",
            "created_at": "2026-01-10T09:00:00",
        }
    ).inserted_id

    students = [
        {
            "name": "Ana Martins",
            "email": "ana.aluna@edusafe.local",
            "registration": "ALU-1001",
            "created_at": "2026-01-12T09:00:00",
        },
        {
            "name": "Bruno Costa",
            "email": "bruno.aluno@edusafe.local",
            "registration": "ALU-1002",
            "created_at": "2026-01-12T09:05:00",
        },
        {
            "name": "Carla Nunes",
            "email": "carla.aluna@edusafe.local",
            "registration": "ALU-1003",
            "created_at": "2026-01-12T09:10:00",
        },
    ]
    student_ids = db.students.insert_many(students).inserted_ids

    courses = [
        {
            "name": "Matematica Basica",
            "code": "MAT-101",
            "teacher_id": str(teacher_id),
            "created_at": "2026-01-15T10:00:00",
        },
        {
            "name": "Introducao a Informatica",
            "code": "INF-101",
            "teacher_id": str(teacher_id),
            "created_at": "2026-01-15T10:10:00",
        },
    ]
    course_ids = db.courses.insert_many(courses).inserted_ids

    enrollments = []
    for student_id in student_ids:
        enrollments.append(
            {
                "student_id": str(student_id),
                "course_id": str(course_ids[0]),
                "created_at": "2026-01-20T11:00:00",
            }
        )
    enrollments.append(
        {
            "student_id": str(student_ids[0]),
            "course_id": str(course_ids[1]),
            "created_at": "2026-01-20T11:15:00",
        }
    )
    db.enrollments.insert_many(enrollments)

    db.grades.insert_many(
        [
            {
                "student_id": str(student_ids[0]),
                "course_id": str(course_ids[0]),
                "term": "1o bimestre",
                "value": 8.5,
                "created_at": "2026-02-15T14:00:00",
            },
            {
                "student_id": str(student_ids[1]),
                "course_id": str(course_ids[0]),
                "term": "1o bimestre",
                "value": 7.2,
                "created_at": "2026-02-15T14:05:00",
            },
            {
                "student_id": str(student_ids[0]),
                "course_id": str(course_ids[1]),
                "term": "Atividade inicial",
                "value": 9.0,
                "created_at": "2026-02-16T10:00:00",
            },
        ]
    )

    db.attendance.insert_many(
        [
            {
                "student_id": str(student_ids[0]),
                "course_id": str(course_ids[0]),
                "date": "2026-02-10",
                "present": True,
                "created_at": "2026-02-10T08:00:00",
            },
            {
                "student_id": str(student_ids[1]),
                "course_id": str(course_ids[0]),
                "date": "2026-02-10",
                "present": False,
                "created_at": "2026-02-10T08:00:00",
            },
        ]
    )

    db.users.insert_many(
        [
            {
                "name": "Admin EduSafe",
                "email": "admin@edusafe.local",
                "role": ADMIN,
                "profile_id": None,
                "password_hash": hash_password("admin123"),
                "created_at": "2026-01-01T08:00:00",
            },
            {
                "name": "Secretaria EduSafe",
                "email": "secretaria@edusafe.local",
                "role": SECRETARY,
                "profile_id": None,
                "password_hash": hash_password("secretaria123"),
                "created_at": "2026-01-01T08:10:00",
            },
            {
                "name": "Marina Lopes",
                "email": "marina.prof@edusafe.local",
                "role": TEACHER,
                "profile_id": str(teacher_id),
                "password_hash": hash_password("professor123"),
                "created_at": "2026-01-10T09:00:00",
            },
            {
                "name": "Ana Martins",
                "email": "ana.aluna@edusafe.local",
                "role": STUDENT,
                "profile_id": str(student_ids[0]),
                "password_hash": hash_password("aluno123"),
                "created_at": "2026-01-12T09:00:00",
            },
            {
                "name": "Bruno Costa",
                "email": "bruno.aluno@edusafe.local",
                "role": STUDENT,
                "profile_id": str(student_ids[1]),
                "password_hash": hash_password("aluno123"),
                "created_at": "2026-01-12T09:05:00",
            },
            {
                "name": "Carla Nunes",
                "email": "carla.aluna@edusafe.local",
                "role": STUDENT,
                "profile_id": str(student_ids[2]),
                "password_hash": hash_password("aluno123"),
                "created_at": "2026-01-12T09:10:00",
            },
        ]
    )

    return {
        "users": db.users.count_documents({}),
        "students": db.students.count_documents({}),
        "teachers": db.teachers.count_documents({}),
        "courses": db.courses.count_documents({}),
        "grades": db.grades.count_documents({}),
    }


def main() -> None:
    db = get_database()
    summary = seed_database(db)
    print("Seed concluido com dados ficticios:")
    for key, value in summary.items():
        print(f"- {key}: {value}")
    print("\nLogin administrador: admin@edusafe.local / admin123")


if __name__ == "__main__":
    main()
