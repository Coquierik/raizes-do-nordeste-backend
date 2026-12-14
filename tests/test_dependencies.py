
import pytest

from types import SimpleNamespace
from unittest.mock import MagicMock

from fastapi import FastAPI, Depends
from fastapi.testclient import TestClient

from app.api import dependencies
from app.api.dependencies import exigir_perfil
from app.core import security
from app.core.security import create_access_token
from app.infrastructure.models import Usuario, Perfil


app_teste = FastAPI()


@app_teste.get("/restrito")
def rota_restrita(
    usuario=Depends(exigir_perfil("ADMIN"))
):
    return usuario


client = TestClient(app_teste)


@pytest.fixture
def simular_usuario(monkeypatch):

    def configurar(
        perfil="ADMIN",
        ativo=True,
        existe=True,
        perfil_existe=True
    ):
        usuario = SimpleNamespace(
            usuario_id=1,
            nome="Usuario Teste",
            email="teste@example.com",
            perfil_id=1,
            unidade_id=1,
            status=ativo
        )

        perfil_simulado = SimpleNamespace(
            nome=perfil
        )

        sessao = MagicMock()

        def buscar(modelo, identificador):
            if modelo is Usuario:
                return usuario if existe else None

            if modelo is Perfil:
                return perfil_simulado if perfil_existe else None

            return None

        sessao.get.side_effect = buscar

        session_local = MagicMock()
        session_local.return_value.__enter__.return_value = sessao

        monkeypatch.setattr(
            dependencies,
            "SessionLocal",
            session_local
        )

    return configurar


def cabecalho_token():
    token = create_access_token(user_id=1)

    return {
        "Authorization": f"Bearer {token}"
    }


def test_admin_autorizado(simular_usuario):
    simular_usuario(perfil="ADMIN")

    resposta = client.get(
        "/restrito",
        headers=cabecalho_token()
    )

    assert resposta.status_code == 200
    assert resposta.json()["perfil"] == "ADMIN"


def test_operador_sem_permissao(simular_usuario):
    simular_usuario(perfil="OPERADOR")

    resposta = client.get(
        "/restrito",
        headers=cabecalho_token()
    )

    assert resposta.status_code == 403


def test_sem_token():
    resposta = client.get("/restrito")

    assert resposta.status_code == 401


def test_token_invalido():
    resposta = client.get(
        "/restrito",
        headers={
            "Authorization": "Bearer token.invalido"
        }
    )

    assert resposta.status_code == 401


def test_token_expirado(monkeypatch):
    monkeypatch.setattr(
        security,
        "JWT_EXPIRE_MINUTES",
        -1
    )

    resposta = client.get(
        "/restrito",
        headers=cabecalho_token()
    )

    assert resposta.status_code == 401


def test_usuario_inativo(simular_usuario):
    simular_usuario(ativo=False)

    resposta = client.get(
        "/restrito",
        headers=cabecalho_token()
    )

    assert resposta.status_code == 401


def test_usuario_inexistente(simular_usuario):
    simular_usuario(existe=False)

    resposta = client.get(
        "/restrito",
        headers=cabecalho_token()
    )

    assert resposta.status_code == 401


def test_perfil_inexistente(simular_usuario):
    simular_usuario(perfil_existe=False)

    resposta = client.get(
        "/restrito",
        headers=cabecalho_token()
    )

    assert resposta.status_code == 401
