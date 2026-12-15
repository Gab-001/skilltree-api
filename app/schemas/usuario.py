"""Esquemas de usuarios y registro."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

RolUsuario = Literal["administrador", "estudiante"]


class UsuarioCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=128)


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
