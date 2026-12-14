import json

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.infrastructure.database import SessionLocal
from app.infrastructure.models import Auditoria
from app.api.dependencies import exigir_perfil


router = APIRouter(
    prefix="/auditoria",
    tags=["Auditoria"],
    dependencies=[Depends(exigir_perfil("ADMIN"))]
)


def db():
    with SessionLocal() as s:
        yield s


@router.get("")
def listar_auditoria(
    usuario_id: int | None = Query(default=None, gt=0),
    acao: str | None = Query(default=None, max_length=255),
    entidade: str | None = Query(default=None, max_length=255),
    pagina: int = Query(default=1, ge=1),
    limite: int = Query(default=20, ge=1, le=100),
    s: Session = Depends(db)
):
    filtros = []

    if usuario_id is not None:
        filtros.append(
            Auditoria.usuario_id == usuario_id
        )

    if acao:
        filtros.append(
            Auditoria.acao == acao.strip().upper()
        )

    if entidade:
        filtros.append(
            Auditoria.entidade == entidade.strip().lower()
        )

    total = s.scalar(
        select(func.count())
        .select_from(Auditoria)
        .where(*filtros)
    )

    consulta = (
        select(Auditoria)
        .where(*filtros)
        .order_by(Auditoria.auditoria_id.desc())
        .offset((pagina - 1) * limite)
        .limit(limite)
    )

    registros = s.scalars(consulta).all()

    resultado = []

    for registro in registros:
        detalhes = registro.detalhes

        if detalhes:
            try:
                detalhes = json.loads(detalhes)
            except (json.JSONDecodeError, TypeError):
                pass

        resultado.append({
            "auditoria_id": registro.auditoria_id,
            "usuario_id": registro.usuario_id,
            "acao": registro.acao,
            "entidade": registro.entidade,
            "registro_id": registro.registro_id,
            "data_hora": registro.data_hora,
            "detalhes": detalhes
        })

    return {
        "total": total,
        "pagina": pagina,
        "limite": limite,
        "total_paginas": (total + limite - 1) // limite,
        "registros": resultado
    }