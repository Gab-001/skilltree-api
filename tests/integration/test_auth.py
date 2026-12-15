import pytest

pytestmark = pytest.mark.integration

BASE = "/api/v1"


def test_registro_exitoso(client):

    response = client.post(
        f"{BASE}/auth/register",
        json={
            "email": "nuevo@test.example.com",
            "password": "Nuevo-Test-2026",
        },
    )

    assert response.status_code == 201

    datos = response.json()

    assert datos["email"] == "nuevo@test.example.com"
    assert datos["rol"] == "estudiante"
    assert datos["activo"] is True
    assert "password" not in datos
    assert "password_hash" not in datos


def test_registro_duplicado(client, estudiante):

    response = client.post(
        f"{BASE}/auth/register",
        json={
            "email": estudiante.email,
            "password": "Nuevo-Test-2026",
        },
    )

    assert response.status_code == 409


@pytest.mark.parametrize(
    "email,password",
    [
        ("email-invalido", "Nuevo-Test-2026"),
        ("nuevo@test.example.com", "123"),
    ],
)
def test_registro_invalido(client, email, password):

    response = client.post(
        f"{BASE}/auth/register",
        json={
            "email": email,
            "password": password,
        },
    )

    assert response.status_code == 422


def test_registro_no_permite_rol_admin(client):

    response = client.post(
        f"{BASE}/auth/register",
        json={
            "email": "nuevo@test.example.com",
            "password": "Nuevo-Test-2026",
            "rol": "administrador",
        },
    )

    assert response.status_code == 422


def test_login_exitoso(client, estudiante):

    response = client.post(
        f"{BASE}/auth/login",
        data={
            "username": estudiante.email,
            "password": "Student-Test-2026",
        },
    )

    assert response.status_code == 200
    assert response.json()["access_token"]
    assert response.json()["token_type"] == "bearer"


def test_login_password_incorrecta(client, estudiante):

    response = client.post(
        f"{BASE}/auth/login",
        data={
            "username": estudiante.email,
            "password": "Incorrecta-2026",
        },
    )

    assert response.status_code == 401


def test_login_usuario_inexistente(client):

    response = client.post(
        f"{BASE}/auth/login",
        data={
            "username": "inexistente@test.example.com",
            "password": "Incorrecta-2026",
        },
    )

    assert response.status_code == 401


def test_login_usuario_inactivo(client, db, estudiante):

    estudiante.activo = False
    db.commit()

    response = client.post(
        f"{BASE}/auth/login",
        data={
            "username": estudiante.email,
            "password": "Student-Test-2026",
        },
    )

    assert response.status_code == 401


def test_me_autenticado(
    client,
    estudiante,
    estudiante_headers,
):

    response = client.get(
        f"{BASE}/auth/me",
        headers=estudiante_headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == estudiante.id
    assert response.json()["rol"] == "estudiante"
    assert "password_hash" not in response.json()


def test_me_sin_token(client):

    response = client.get(f"{BASE}/auth/me")

    assert response.status_code == 401


def test_me_token_invalido(client):

    response = client.get(
        f"{BASE}/auth/me",
        headers={"Authorization": "Bearer token-invalido"},
    )

    assert response.status_code == 401


def test_token_usuario_desactivado(
    client,
    db,
    estudiante,
    estudiante_headers,
):

    estudiante.activo = False
    db.commit()

    response = client.get(
        f"{BASE}/auth/me",
        headers=estudiante_headers,
    )

    assert response.status_code == 401
