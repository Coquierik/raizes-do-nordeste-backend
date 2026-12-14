import json
from sqlalchemy.orm import Session
from app.infrastructure.models import Auditoria


def registrar_auditoria(
    db: Session,
    usuario_id: int,
    acao: str,
    entidade: str,
    registro_id: int,
    detalhes: dict
):
    registro = Auditoria(
        usuario_id=usuario_id,
        acao=acao,
        entidade=entidade,
        registro_id=registro_id,
        detalhes=json.dumps(
            detalhes,
            ensure_ascii=False,
            default=str
        )
    )

    db.add(registro)
    db.flush()

    return registro