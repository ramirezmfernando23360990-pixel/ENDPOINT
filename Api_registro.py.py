from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, field_validator
from enum import Enum
from typing import Optional
import re

# Simulación de base de datos en memoria
users_db: dict = {}

app = FastAPI(title="API de Registro de Usuarios", version="1.1.0")


class Rol(str, Enum):
    USUARIO = "usuario"
    ADMIN = "admin"


class UserCreate(BaseModel):
    """
    Modelo de datos para la creación de un nuevo usuario con 4 campos.
    
    Attributes:
        email (EmailStr): Correo electrónico válido del usuario.
        password (str): Contraseña del usuario (mínimo 8 caracteres).
        username (str): Nombre de usuario (mínimo 3 caracteres, letras, números y guiones bajos).
        rol (Rol): Rol del usuario. Por defecto 'usuario'. Solo permite 'usuario' o 'admin'.
    """
    email: EmailStr
    password: str
    username: str
    rol: Rol = Rol.USUARIO

    @field_validator("password")
    @classmethod
    def validate_password_length(cls, v: str) -> str:
        """Valida que la contraseña tenga al menos 8 caracteres."""
        if len(v) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres")
        return v

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        """Valida que el nombre de usuario cumpla con los requisitos."""
        if len(v) < 3:
            raise ValueError("El nombre de usuario debe tener al menos 3 caracteres")
        if not re.match(r"^[a-zA-Z0-9_]+$", v):
            raise ValueError("El nombre de usuario solo puede contener letras, números y guiones bajos")
        return v


class UserResponse(BaseModel):
    """
    Modelo de respuesta para la creación exitosa de un usuario.
    
    Attributes:
        message (str): Mensaje de éxito.
        user (dict): Datos del usuario creado (sin contraseña).
    """
    message: str
    user: dict


@app.post("/users", response_model=UserResponse, status_code=201)
def create_user(user_data: UserCreate):
    """
    Registra un nuevo usuario en el sistema validando sus 4 campos.
    """
    # Verificar si el correo electrónico ya existe
    if user_data.email in users_db:
        raise HTTPException(
            status_code=409,
            detail="El usuario con este correo electrónico ya existe"
        )

    # Verificar si el nombre de usuario ya está en uso
    for existing_user in users_db.values():
        if existing_user.get("username") == user_data.username:
            raise HTTPException(
                status_code=409,
                detail="El nombre de usuario ya está en uso"
            )

    # Guardar el usuario en la base de datos simulada
    users_db[user_data.email] = {
        "email": user_data.email,
        "password": user_data.password,  # En producción: hash de la contraseña
        "username": user_data.username,
        "rol": user_data.rol.value
    }

    # Retornar respuesta de éxito sin exponer la contraseña
    return UserResponse(
        message="Usuario registrado exitosamente",
        user={
            "email": user_data.email,
            "username": user_data.username,
            "rol": user_data.rol.value
        }
    )


# =============================================================================
# INSTRUCCIONES DE EJECUCIÓN Y PRUEBA
# =============================================================================
#
# 1. INSTALACIÓN DE DEPENDENCIAS:
#    pip install fastapi uvicorn pydantic[email]
#
# 2. EJECUTAR EL SERVIDOR CON UVICORN:
#    uvicorn Api_registro:app --reload --host 0.0.0.0 --port 8000
#
# 3. PROBAR EN SWAGGER UI:
#    - Ir a http://localhost:8000/docs
#    - Enviar los 4 campos: email, password, username y rol.
# =============================================================================