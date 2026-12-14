import pytest

from datetime import datetime, timezone
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.main import app
from app.api.operacoes import db
from app.api.dependencies import usuario_atual
from app.infrastructure.models import Pedido


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Pedido.__table__.create(engine)

    registros = [
        (1, "APP"),
        (2, "WEB"),
        (3, "TOTEM"),
        (4, "BALCAO"),
        (5, "PICKUP"),
        (6, "APP"),
        (7, "WEB"),
    ]

    with Session(engine) as sessao:
        for identificador, canal in registros:
            sessao.add(
                Pedido(
                    pedido_id=identificador,
                    cliente_id=1,
                    unidade_id=1,
                    canal_pedido=canal,
                    status="AGUARDANDO_PAGAMENTO",
                    total=Decimal("50.00"),
                    data_cadastro=datetime.now(timezone.utc)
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


def test_listar_todos_pedidos(client):
    resposta = client.get("/pedidos")

    assert resposta.status_code == 200
    assert len(resposta.json()) == 7


@pytest.mark.parametrize(
    "canal, ids_esperados",
    [
        ("APP", [6, 1]),
        ("WEB", [7, 2]),
        ("TOTEM", [3]),
        ("BALCAO", [4]),
        ("PICKUP", [5]),
    ]
)
def test_filtrar_pedidos_por_canal(
    client,
    canal,
    ids_esperados
):
    resposta = client.get(
        "/pedidos",
        params={"canal_pedido": canal}
    )

    assert resposta.status_code == 200

    registros = resposta.json()

    assert all(
        registro["canal_pedido"] == canal
        for registro in registros
    )

    assert [
        registro["pedido_id"]
        for registro in registros
    ] == ids_esperados


def test_canal_sem_pedidos(client):
    banco_teste = app.dependency_overrides[db]

    gerador = banco_teste()

    try:
        sessao = next(gerador)

        sessao.query(Pedido).filter(
            Pedido.canal_pedido == "PICKUP"
        ).delete()

        sessao.commit()
    finally:
        gerador.close()

    resposta = client.get(
        "/pedidos",
        params={"canal_pedido": "PICKUP"}
    )

    assert resposta.status_code == 200
    assert resposta.json() == []


def test_canal_invalido(client):
    resposta = client.get(
        "/pedidos",
        params={"canal_pedido": "INVALIDO"}
    )

    assert resposta.status_code == 422


def test_consulta_sem_token(client):
    app.dependency_overrides.pop(usuario_atual, None)

    resposta = client.get("/pedidos")

    assert resposta.status_code == 401


def test_consulta_com_admin(client):
    resposta = client.get("/pedidos")

    assert resposta.status_code == 200


def test_consulta_com_operador(client):
    app.dependency_overrides[usuario_atual] = lambda: {
        "usuario_id": 2,
        "nome": "Operador Teste",
        "email": "operador@example.com",
        "perfil": "OPERADOR",
        "unidade_id": 1
    }

    resposta = client.get("/pedidos")

    assert resposta.status_code == 200


def test_ordenacao_decrescente(client):
    resposta = client.get("/pedidos")

    assert resposta.status_code == 200

    assert [
        registro["pedido_id"]
        for registro in resposta.json()
    ] == [7, 6, 5, 4, 3, 2, 1]