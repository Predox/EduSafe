import mongomock
import pytest
from fastapi.testclient import TestClient

from app.database import get_database
from app.main import app
from app.seed import seed_database


@pytest.fixture
def client():
    db = mongomock.MongoClient().edusafe_mock_test
    seed_database(db)
    app.dependency_overrides[get_database] = lambda: db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def login(client, email, password):
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_login_funciona(client):
    response = client.post("/api/auth/login", json={"email": "admin@edusafe.local", "password": "admin123"})

    assert response.status_code == 200
    assert response.json()["user"]["role"] == "administrador"
    assert response.json()["access_token"]


def test_cadastro_de_aluno_funciona_para_secretaria(client):
    headers = login(client, "secretaria@edusafe.local", "secretaria123")

    response = client.post(
        "/api/students",
        headers=headers,
        json={
            "name": "Diego Lima",
            "email": "diego.aluno@edusafe.local",
            "registration": "ALU-2001",
            "password": "teste123",
        },
    )

    assert response.status_code == 201
    assert response.json()["student"]["name"] == "Diego Lima"

    students = client.get("/api/students", headers=headers).json()
    assert any(student["email"] == "diego.aluno@edusafe.local" for student in students)


def test_permissoes_bloqueiam_acoes_indevidas(client):
    professor_headers = login(client, "marina.prof@edusafe.local", "professor123")
    aluno_headers = login(client, "ana.aluna@edusafe.local", "aluno123")

    course_response = client.post(
        "/api/courses",
        headers=professor_headers,
        json={"name": "Historia", "code": "HIS-101"},
    )
    grade_response = client.post(
        "/api/grades",
        headers=aluno_headers,
        json={
            "student_id": "000000000000000000000000",
            "course_id": "000000000000000000000000",
            "term": "Teste",
            "value": 10,
        },
    )

    assert course_response.status_code == 403
    assert grade_response.status_code == 403


def test_aluno_ve_apenas_as_proprias_notas(client):
    ana_headers = login(client, "ana.aluna@edusafe.local", "aluno123")
    bruno_headers = login(client, "bruno.aluno@edusafe.local", "aluno123")

    ana_grades = client.get("/api/grades", headers=ana_headers).json()
    bruno_grades = client.get("/api/grades", headers=bruno_headers).json()

    assert ana_grades
    assert bruno_grades
    assert {grade["student_name"] for grade in ana_grades} == {"Ana Martins"}
    assert {grade["student_name"] for grade in bruno_grades} == {"Bruno Costa"}
