from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.api.health import router
from app.api.operacoes import router as operacoes_router
from app.api.auth import router as auth_router
from app.api.auditoria import router as auditoria_router


app = FastAPI(
    title="Raízes do Nordeste",
    version="0.1.0",
    description="API Back-End — Projeto Multidisciplinar"
)


# TRATAMENTO PADRONIZADO DE ERROS

@app.exception_handler(HTTPException)
async def tratar_erro_http(
    request: Request,
    exc: HTTPException
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "codigo": exc.status_code,
            "detail": exc.detail
        },
        headers=exc.headers
    )


@app.exception_handler(RequestValidationError)
async def tratar_erro_validacao(
    request: Request,
    exc: RequestValidationError
):
    detalhes = [
        {
            "loc": erro["loc"],
            "msg": erro["msg"],
            "type": erro["type"]
        }
        for erro in exc.errors()
    ]

    return JSONResponse(
        status_code=422,
        content={
            "codigo": 422,
            "detail": detalhes
        }
    )


@app.exception_handler(Exception)
async def tratar_erro_interno(
    request: Request,
    exc: Exception
):
    return JSONResponse(
        status_code=500,
        content={
            "codigo": 500,
            "detail": "Erro interno do servidor"
        }
    )


# ROTAS DA API

app.include_router(router)
app.include_router(operacoes_router)
app.include_router(auth_router)
app.include_router(auditoria_router)