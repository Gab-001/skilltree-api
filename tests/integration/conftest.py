import pytest
from dotenv import dotenv_values
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.core.rate_limit import limiter
from app.core.security import hash_password
from app.db.session import get_db
from app.main import app
from app.models import Usuario


@pytest.fixture(scope="session")
def test_engine():

    config = dotenv_values(".env.test")
    database_url = config.get("DATABASE_URL")

    if not database_url:
        raise RuntimeError("Falta DATABASE_URL en .env.test")

    url = make_url(database_url)

    if url.get_backend_name() != "postgresql" or url.database != "skilltree_test":
        raise RuntimeError("Base de testing incorrecta")

    engine = create_engine(
        database_url,
        pool_pre_ping=True,
    )

    try:
        with engine.connect() as connection:
            database = connection.scalar(text("SELECT current_database()"))

            if database != "skilltree_test":
                raise RuntimeError("Conexion insegura para testing")

        yield engine

    finally:
        engine.dispose()


@pytest.fixture
def db(test_engine):

    connection = test_engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        autoflush=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )

    try:
        yield session

    finally:
        session.close()

        if transaction.is_active:
            transaction.rollback()

        connection.close()


@pytest.fixture
def client(db):

    limiter.reset()

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(get_db, None)
        limiter.reset()


@pytest.fixture
def admin(db):

    usuario = Usuario(
        email="admin@test.example.com",
        password_hash=hash_password("Admin-Test-2026"),
        rol="administrador",
        activo=True,
    )

    db.add(usuario)
    db.commit()
    db.refresh(usuario)

    return usuario


@pytest.fixture
def estudiante(db):

    usuario = Usuario(
        email="estudiante@test.example.com",
        password_hash=hash_password("Student-Test-2026"),
        rol="estudiante",
        activo=True,
    )

    db.add(usuario)
    db.commit()
    db.refresh(usuario)

    return usuario


@pytest.fixture
def admin_headers(client, admin):

    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": admin.email,
            "password": "Admin-Test-2026",
        },
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def estudiante_headers(client, estudiante):

    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": estudiante.email,
            "password": "Student-Test-2026",
        },
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def contenido_educativo(client, admin_headers):

    def crear(endpoint, datos):
        response = client.post(
            f"/api/v1/{endpoint}",
            headers=admin_headers,
            json=datos,
        )

        assert response.status_code == 201, response.text
        return response.json()

    ruta = crear(
        "rutas",
        {
            "nombre": "Backend Testing",
            "activa": True,
        },
    )

    manual = crear(
        "habilidades",
        {
            "nombre": "Variables",
            "tipo": "manual",
            "ruta_id": ruta["id"],
        },
    )

    evaluada = crear(
        "habilidades",
        {
            "nombre": "Funciones",
            "tipo": "evaluada",
            "ruta_id": ruta["id"],
        },
    )

    evaluacion = crear(
        "evaluaciones",
        {
            "titulo": "Evaluacion Python",
            "nota_minima_aprobacion": 60,
            "habilidad_id": evaluada["id"],
        },
    )

    preguntas = []
    respuestas_correctas = []
    respuestas_incorrectas = []

    for orden in range(1, 4):
        pregunta = crear(
            "preguntas",
            {
                "enunciado": f"Pregunta {orden}",
                "orden": orden,
                "evaluacion_id": evaluacion["id"],
            },
        )

        correcta = crear(
            "opciones",
            {
                "texto": "Respuesta correcta",
                "es_correcta": True,
                "pregunta_id": pregunta["id"],
            },
        )

        incorrecta = crear(
            "opciones",
            {
                "texto": "Respuesta incorrecta",
                "es_correcta": False,
                "pregunta_id": pregunta["id"],
            },
        )

        preguntas.append(pregunta)

        respuestas_correctas.append(
            {
                "pregunta_id": pregunta["id"],
                "opcion_id": correcta["id"],
            }
        )

        respuestas_incorrectas.append(
            {
                "pregunta_id": pregunta["id"],
                "opcion_id": incorrecta["id"],
            }
        )

    return {
        "ruta": ruta,
        "manual": manual,
        "evaluada": evaluada,
        "evaluacion": evaluacion,
        "preguntas": preguntas,
        "correctas": respuestas_correctas,
        "incorrectas": respuestas_incorrectas,
    }
