from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from app.infrastructure.database import verificar_conexao

router = APIRouter(tags=['Diagnóstico'])

@router.get('/health')
def health():
    try:
        verificar_conexao()
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail='Banco de dados indisponível') from None
    return {'status': 'ok', 'database': 'connected'}
