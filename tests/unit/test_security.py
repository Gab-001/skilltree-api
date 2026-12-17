import pytest
from pwdlib.hashers.argon2 import Argon2Hasher
from pydantic import ValidationError

from app.core.security import hash_password, verify_password
from app.schemas.usuario import UsuarioCreate

pytestmark = pytest.mark.unit


def test_hash_bcrypt():
    hashed = hash_password("SkillTree-Test-2026")
    assert hashed.startswith("$2b$")


def test_verificar_bcrypt():
    password = "SkillTree-Test-2026"
    assert verify_password(password, hash_password(password))


def test_compatibilidad_argon2():
    password = "SkillTree-Test-2026"
    hashed = Argon2Hasher().hash(password)
    assert verify_password(password, hashed)


def test_password_incorrecta():
    hashed = hash_password("SkillTree-Test-2026")
    assert not verify_password("incorrecta", hashed)


def test_hash_supera_limite():
    with pytest.raises(ValueError):
        hash_password("a" * 73)


def test_password_unicode_supera_limite():
    with pytest.raises(ValidationError):
        UsuarioCreate(
            email="test@example.com",
            password="\u00e1" * 37,
        )


def test_password_limite_exacto():
    datos = UsuarioCreate(
        email="test@example.com",
        password="a" * 72,
    )
    assert verify_password(datos.password, hash_password(datos.password))


def test_login_password_demasiado_larga():
    hashed = hash_password("SkillTree-Test-2026")
    assert not verify_password("a" * 73, hashed)


def test_argon2_password_anterior_larga():
    password = "a" * 100
    hashed = Argon2Hasher().hash(password)
    assert verify_password(password, hashed)
