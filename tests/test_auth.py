
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api import auth
from app.core.security import hash_password, decode_access_token


client = TestClient(app)

EMAIL = "teste@raizes.com.br"
SENHA = "SenhaTeste123!"


@pytest.fixture
def banco(monkeypatch):
    sessao = MagicMock()

    usuario = SimpleNamespace(
        usuario_id=1,
        email=EMAIL,
        senha_hash=hash_password(SENHA),
        status=True
    )

    sessao.scalar.return_value = usuario

    session_local = MagicMock()
    session_local.return_value.__enter__.return_value = sessao

    monkeypatch.setattr(auth, "SessionLocal", session_local)

    return sessao, usuario


def test_login_sucesso(banco):
    resposta = client.post(
        "/auth/login",
        json={"email": EMAIL, "senha": SENHA}
    )

    assert resposta.status_code == 200
    assert "access_token" in resposta.json()
    assert resposta.json()["token_type"] == "bearer"


def test_login_token_valido(banco):
    resposta = client.post(
        "/auth/login",
        json={"email": EMAIL, "senha": SENHA}
    )

    assert resposta.status_code == 200

    token = resposta.json()["access_token"]
    payload = decode_access_token(token)

    assert payload["sub"] == "1"
    assert "iat" in payload
    assert "exp" in payload


def test_login_senha_incorreta(banco):
    resposta = client.post(
        "/auth/login",
        json={"email": EMAIL, "senha": "senha_errada"}
    )

    assert resposta.status_code == 401
    assert resposta.json()["detail"] == "Credenciais invalidas"
    assert resposta.headers["WWW-Authenticate"] == "Bearer"


def test_login_usuario_inexistente(banco):
    sessao, usuario = banco
    sessao.scalar.return_value = None

    resposta = client.post(
        "/auth/login",
        json={
            "email": "inexistente@raizes.com.br",
            "senha": SENHA
        }
    )

    assert resposta.status_code == 401
    assert resposta.json()["detail"] == "Credenciais invalidas"


def test_login_usuario_inativo(banco):
    sessao, usuario = banco
    usuario.status = False

    resposta = client.post(
        "/auth/login",
        json={"email": EMAIL, "senha": SENHA}
    )

    assert resposta.status_code == 401


def test_login_normalizar_email(banco):
    sessao, usuario = banco

    resposta = client.post(
        "/auth/login",
        json={
            "email": "  TESTE@RAIZES.COM.BR  ",
            "senha": SENHA
        }
    )

    assert resposta.status_code == 200

    consulta = sessao.scalar.call_args.args[0]
    parametros = consulta.compile().params

    assert EMAIL in parametros.values()


@pytest.mark.parametrize(
    "dados",
    [
        {"email": EMAIL},
        {"senha": SENHA},
        {}
    ]
)
def test_login_campos_obrigatorios(banco, dados):
    resposta = client.post(
        "/auth/login",
        json=dados
    )

    assert resposta.status_code == 422
