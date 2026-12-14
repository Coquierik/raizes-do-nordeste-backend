
import json
import pytest

from datetime import datetime, timezone
from types import SimpleNamespace

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.main import app
from app.api.auditoria import db
from app.api.dependencies import usuario_atual
from app.infrastructure.models import Auditoria


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Auditoria.__table__.create(engine)

    registros = [
        (1, 1, "CADASTRAR_PRODUTO", "produto"),
        (2, 1, "ENTRADA_ESTOQUE", "estoque"),
        (3, 1, "CADASTRAR_CLIENTE", "cliente"),
        (4, 2, "CRIAR_PEDIDO", "pedido"),
        (5, 2, "REGISTRAR_PAGAMENTO", "pagamento"),
    ]

    with Session(engine) as sessao:
        for identificador, usuario, acao, entidade in registros:
            sessao.add(
                Auditoria(
                    auditoria_id=identificador,
                    usuario_id=usuario,
                    acao=acao,
                    entidade=entidade,
                    registro_id=identificador,
                    data_hora=datetime.now(timezone.utc),
                    detalhes=json.dumps({"teste": True})
                )
            )

        sessao.commit()

    def banco_teste():
        with Session(engine) as sessao:
            yield sessao

    def admin_teste():
        return {
            "usuario_id": 1,
            "nome": "Administrador Teste",
            "email": "admin@example.com",
            "perfil": "ADMIN",
            "unidade_id": 1
        }

    overrides_anteriores = app.dependency_overrides.copy()

    app.dependency_overrides[db] = banco_teste
    app.dependency_overrides[usuario_atual] = admin_teste

    try:
        with TestClient(app) as cliente:
            yield cliente
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(overrides_anteriores)
        engine.dispose()


def test_listar_auditoria(client):
    resposta = client.get("/auditoria")

    assert resposta.status_code == 200

    dados = resposta.json()

    assert dados["total"] == 5
    assert len(dados["registros"]) == 5
    assert dados["registros"][0]["auditoria_id"] == 5
    assert dados["registros"][0]["detalhes"] == {"teste": True}


def test_filtrar_por_acao(client):
    resposta = client.get(
        "/auditoria",
        params={"acao": " cadastrar_produto "}
    )

    assert resposta.status_code == 200

    dados = resposta.json()

    assert dados["total"] == 1
    assert dados["registros"][0]["acao"] == "CADASTRAR_PRODUTO"


def test_filtrar_por_entidade(client):
    resposta = client.get(
        "/auditoria",
        params={"entidade": " ESTOQUE "}
    )

    assert resposta.status_code == 200

    dados = resposta.json()

    assert dados["total"] == 1
    assert dados["registros"][0]["entidade"] == "estoque"


def test_filtrar_por_usuario(client):
    resposta = client.get(
        "/auditoria",
        params={"usuario_id": 2}
    )

    assert resposta.status_code == 200

    dados = resposta.json()

    assert dados["total"] == 2

    assert all(
        registro["usuario_id"] == 2
        for registro in dados["registros"]
    )


@pytest.mark.parametrize(
    "pagina, ids_esperados",
    [
        (1, [5, 4]),
        (2, [3, 2]),
        (3, [1]),
    ]
)
def test_paginacao(client, pagina, ids_esperados):
    resposta = client.get(
        "/auditoria",
        params={"pagina": pagina, "limite": 2}
    )

    assert resposta.status_code == 200

    dados = resposta.json()

    assert dados["total"] == 5
    assert dados["pagina"] == pagina
    assert dados["limite"] == 2
    assert dados["total_paginas"] == 3

    assert [
        registro["auditoria_id"]
        for registro in dados["registros"]
    ] == ids_esperados


def test_consulta_sem_registros(client):
    resposta = client.get(
        "/auditoria",
        params={"acao": "ACAO_INEXISTENTE"}
    )

    assert resposta.status_code == 200

    dados = resposta.json()

    assert dados["total"] == 0
    assert dados["total_paginas"] == 0
    assert dados["registros"] == []


@pytest.mark.parametrize(
    "parametros",
    [
        {"pagina": 0},
        {"limite": 0},
        {"limite": 101},
        {"usuario_id": 0},
    ]
)
def test_parametros_invalidos(client, parametros):
    resposta = client.get(
        "/auditoria",
        params=parametros
    )

    assert resposta.status_code == 422


def test_operador_sem_permissao(client):
    app.dependency_overrides[usuario_atual] = lambda: {
        "usuario_id": 2,
        "perfil": "OPERADOR"
    }

    resposta = client.get("/auditoria")

    assert resposta.status_code == 403

    assert resposta.json()["detail"] == (
        "Usuario sem permissao para esta operacao"
    )
