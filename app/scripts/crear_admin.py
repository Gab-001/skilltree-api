from getpass import getpass

from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import Usuario
from app.schemas.usuario import UsuarioCreate
from app.services.usuario_service import obtener_por_email


def main():

    print("=== CREAR ADMINISTRADOR SKILLTREE ===")

    email = input("Email: ").strip().lower()

    password = getpass("Password: ")
    confirmacion = getpass("Confirmar password: ")

    if password != confirmacion:
        print("[ERROR] Las passwords no coinciden")
        return 1

    try:
        datos = UsuarioCreate(
            email=email,
            password=password,
        )
    except ValidationError:
        print("[ERROR] Email invalido o password fuera de longitud permitida")
        return 1

    email = str(datos.email).lower()

    with SessionLocal() as db:

        if obtener_por_email(db, email) is not None:
            print("[ERROR] El email ya esta registrado")
            return 1

        usuario = Usuario(
            email=email,
            password_hash=hash_password(datos.password),
            rol="administrador",
            activo=True,
        )

        db.add(usuario)

        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            print("[ERROR] Conflicto al crear administrador")
            return 1

        db.refresh(usuario)

        print()
        print("[OK] Administrador creado correctamente")
        print("ID:", usuario.id)
        print("Email:", usuario.email)
        print("Rol:", usuario.rol)
        print("Activo:", usuario.activo)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
