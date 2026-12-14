from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlalchemy import select

from app.infrastructure.database import SessionLocal
from app.infrastructure.models import Usuario
from app.core.security import (
    verify_password,
    create_access_token
)

router = APIRouter(
    prefix="/auth",
    tags=["Autenticacao"]
)


class LoginRequest(BaseModel):
    email: str
    senha: str


@router.post("/login")
def login(dados: LoginRequest):
    with SessionLocal() as db:
        usuario = db.scalar(
            select(Usuario).where(
                Usuario.email == dados.email.strip().lower()
            )
        )

        if (
            not usuario
            or not usuario.status
            or not verify_password(
                dados.senha, usuario.senha_hash
            )
        ):
            raise HTTPException(
                status_code=401,
                detail="Credenciais invalidas",
                headers={"WWW-Authenticate": "Bearer"}
            )

        token = create_access_token(
            usuario.usuario_id
        )

        return {
            "access_token": token,
            "token_type": "bearer"
        }