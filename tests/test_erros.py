from fastapi.testclient import TestClient
from fastapi import FastAPI

from app.main import app


client = TestClient(app)


def test_erro_404():
    resposta = client.get("/rota-inexistente")

    assert resposta.status_code == 404
    assert resposta.json()["codigo"] == 404
    assert "detail" in resposta.json()


def test_erro_401():
    resposta = client.get("/pedidos")

    assert resposta.status_code == 401
    assert resposta.json()["codigo"] == 401
    assert "detail" in resposta.json()


def test_erro_validacao_422():
    resposta = client.post(
        "/auth/login",
        json={}
    )

    assert resposta.status_code == 422
    assert resposta.json()["codigo"] == 422
    assert isinstance(resposta.json()["detail"], list)


def test_validacao_sem_expor_entrada():
    resposta = client.post(
        "/auth/login",
        json={"email": 123}
    )

    assert resposta.status_code == 422

    for erro in resposta.json()["detail"]:
        assert "input" not in erro


def test_erro_interno_500():
    app_teste = FastAPI()

    app_teste.add_exception_handler(
        Exception,
        app.exception_handlers[Exception]
    )

    @app_teste.get("/falha")
    def falha():
        raise RuntimeError("Informacao interna sensivel")

    with TestClient(
        app_teste,
        raise_server_exceptions=False
    ) as cliente:
        resposta = cliente.get("/falha")

    assert resposta.status_code == 500
    assert resposta.json() == {
        "codigo": 500,
        "detail": "Erro interno do servidor"
    }