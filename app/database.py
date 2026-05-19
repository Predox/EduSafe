from pymongo import MongoClient

from app.config import settings


client = MongoClient(settings.mongo_uri)


def get_database():
    return client[settings.mongo_db_name]


def ensure_indexes(db) -> None:
    db.users.create_index("email", unique=True)
    db.students.create_index("email", unique=True)
    db.students.create_index("registration", unique=True)
    db.teachers.create_index("email", unique=True)
    db.courses.create_index("code", unique=True)
    db.enrollments.create_index([("student_id", 1), ("course_id", 1)], unique=True)
    db.grades.create_index([("student_id", 1), ("course_id", 1), ("term", 1)])
    db.attendance.create_index([("student_id", 1), ("course_id", 1), ("date", 1)], unique=True)
