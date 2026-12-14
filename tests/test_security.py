
import pytest
import jwt

from app.core import security
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)


def test_hash_password():
    senha = "SenhaTeste123!"
    senha_hash = hash_password(senha)

    assert senha_hash != senha
    assert isinstance(senha_hash, str)


def test_verificar_senha_correta():
    senha = "SenhaTeste123!"
    senha_hash = hash_password(senha)

    assert verify_password(senha, senha_hash) is True


def test_verificar_senha_incorreta():
    senha_hash = hash_password("SenhaTeste123!")

    assert verify_password("SenhaErrada", senha_hash) is False


def test_criar_token():
    token = create_access_token(user_id=1)

    assert isinstance(token, str)
    assert len(token.split(".")) == 3


def test_decodificar_token_valido():
    token = create_access_token(user_id=1)
    payload = decode_access_token(token)

    assert payload["sub"] == "1"
    assert "iat" in payload
    assert "exp" in payload
    assert payload["exp"] > payload["iat"]


def test_token_invalido():
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("token.invalido.teste")


def test_token_expirado(monkeypatch):
    monkeypatch.setattr(security, "JWT_EXPIRE_MINUTES", -1)

    token = create_access_token(user_id=1)

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)
