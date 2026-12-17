"""Esquemas de usuarios y registro."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

RolUsuario = Literal["administrador", "estudiante"]


class UsuarioCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=72)

    @field_validator("password")
    @classmethod
    def validar_password(cls, password: str) -> str:
        if len(password.encode("utf-8")) > 72:
            raise ValueError("La password no puede superar los 72 bytes")
        return password


class UsuarioRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    rol: RolUsuario
    activo: bool


class UsuarioAdminUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rol: RolUsuario
    activo: bool
