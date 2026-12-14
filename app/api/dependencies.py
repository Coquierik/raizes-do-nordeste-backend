from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jwt.exceptions import InvalidTokenError

from app.core.security import decode_access_token
from app.infrastructure.database import SessionLocal
from app.infrastructure.models import Usuario, Perfil


security = HTTPBearer(auto_error=False)


def usuario_atual(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    erro = HTTPException(
        status_code=401,
        detail="Token invalido, ausente ou expirado",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise erro

    try:
        payload = decode_access_token(credentials.credentials)
        usuario_id = int(payload["sub"])

    except (InvalidTokenError, ValueError, KeyError, TypeError):
        raise erro

    with SessionLocal() as db:
        usuario = db.get(Usuario, usuario_id)

        if not usuario or not usuario.status:
            raise erro

        perfil = db.get(Perfil, usuario.perfil_id)

        if not perfil:
            raise erro

        return {
            "usuario_id": usuario.usuario_id,
            "nome": usuario.nome,
            "email": usuario.email,
            "perfil": perfil.nome,
            "unidade_id": usuario.unidade_id
        }


def exigir_perfil(*perfis):
    def verificar(usuario=Depends(usuario_atual)):
        if usuario["perfil"] not in perfis:
            raise HTTPException(
                status_code=403,
                detail="Usuario sem permissao para esta operacao"
            )

        return usuario

    return verificar